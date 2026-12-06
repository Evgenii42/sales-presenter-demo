/* Data history only: every restore appends a commit; no ref is ever rewound. */
(() => {
  'use strict';
  const W=PresenterWorkspace,G=PresenterWorkspaceGitHub,M=PresenterMerge;
  const {validateDoc}=PresenterEditsModel(PresenterImages);
  const shaPattern=/^[a-f0-9]{40}$/i;
  const mediaPaths=doc=>[...new Set(Object.values(doc.scenes).flatMap(s=>Object.values(s.images||{}).map(i=>i.src)))].filter(p=>/^media\/editor\/[a-f0-9-]{36}\.(webm|webp|png|jpg)$/i.test(p));
  async function api(path,token,method='GET',body,optional=false){
    let response;
    try{response=await fetch(W.apiRoot+path,{method,headers:{Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',...(token?{Authorization:'Bearer '+token}:{}),...(body?{'Content-Type':'application/json'}:{})},cache:'no-store',signal:AbortSignal.timeout(45000),...(body?{body:JSON.stringify(body)}:{})});}
    catch(error){throw Error(error.name==='TimeoutError'||error.name==='AbortError'?'GitHub не ответил за 45 секунд. Результат записи пока не подтвержден. Повторите проверку с той же версией и ID.':'Нет связи с GitHub. Результат записи пока не подтвержден. Повторите проверку с той же версией и ID.');}
    if(optional&&response.status===404)return null;
    if(!response.ok)throw Error(response.status===401?'GitHub не принял токен.':response.status===409||response.status===422?'Ветка изменилась во время операции. Обновите историю и проверьте выбранную версию. Чужие изменения не перезаписаны.':`GitHub: ${response.status}. Проверьте доступ и лимит запросов.`);
    try{return await response.json();}catch{throw Error('GitHub не вернул полное подтверждение. Повторите проверку с той же версией и ID.');}
  }
  const head=(ref,token)=>api('/git/ref/heads/'+ref,token).then(r=>r.object.sha);
  const file=(path,sha,token,optional=false)=>api('/contents/'+path+'?ref='+encodeURIComponent(sha),token,'GET',undefined,optional);
  const document=async(path,sha,token)=>validateDoc(G.decode(await file(path,sha,token)));
  function entry(path,value){const content=JSON.stringify(value,null,2)+'\n';if(new TextEncoder().encode(content).length>900000)throw Error('Снимок превышает 900 КБ.');return{path,mode:'100644',type:'blob',content};}
  function checkWorkspace(){if(!W.valid||!W.team)throw Error('Откройте зарегистрированную рабочую копию со страницы рабочих версий.');}
  function requireToken(token){if(!token||token==='8378')throw Error('Для записи нужен полный GitHub-токен. 8378 только открывает редактор.');}
  async function list(token,page=1,frozenHead){
    checkWorkspace();if(!Number.isInteger(page)||page<1||page>500)throw Error('Некорректная страница истории.');
    const tip=frozenHead||await head(W.ref,token);if(!shaPattern.test(tip))throw Error('GitHub вернул некорректную версию.');
    const rows=await api('/commits?sha='+tip+'&path='+encodeURIComponent(W.path)+'&per_page=20&page='+page,token);
    if(!Array.isArray(rows))throw Error('GitHub не вернул историю.');
    return{head:tip,page,more:rows.length===20,rows:rows.map(r=>{if(!shaPattern.test(r.sha))throw Error('Некорректный коммит.');return{sha:r.sha,message:String(r.commit?.message||'Сохранение').split('\n')[0],at:r.commit?.author?.date||'',author:r.commit?.author?.name||''};})};
  }
  async function snapshot(sha,tip,token){
    checkWorkspace();if(!shaPattern.test(sha)||!shaPattern.test(tip))throw Error('Некорректный коммит.');
    if(sha!==tip){const comparison=await api('/compare/'+sha+'...'+tip,token);if(!['ahead','identical'].includes(comparison.status))throw Error('Этот коммит не принадлежит выбранной истории.');}
    const doc=await document(W.path,sha,token);return{sha,tip,doc};
  }
  async function mediaEntries(doc,source,destination,token){
    const entries=[];
    for(const path of mediaPaths(doc)){
      const original=await file(path,source,token);if(!shaPattern.test(original.sha))throw Error('Медиа снимка недоступно: '+path);
      const existing=await file(path,destination,token,true);
      if(existing&&existing.sha!==original.sha)throw Error('Разное медиа с одним именем. Восстановление остановлено: '+path);
      if(!existing)entries.push({path,mode:'100644',type:'blob',sha:original.sha});
    }
    return entries;
  }
  async function makeCommit(parent,entries,token,message){
    const base=await api('/git/commits/'+parent,token),tree=await api('/git/trees',token,'POST',{base_tree:base.tree.sha,tree:entries}),commit=await api('/git/commits',token,'POST',{message,tree:tree.sha,parents:[parent]});
    if(!shaPattern.test(commit.sha))throw Error('Нет подтверждения созданного коммита.');return commit.sha;
  }
  async function restore(selected,token,progress=()=>{}){
    checkWorkspace();requireToken(token);progress('Проверяем выбранную версию и текущую ветку…');
    const source=await snapshot(selected.sha,selected.tip,token),current=await head(W.ref,token),remote=await document(W.path,current,token);
    if(M.equal(M.payload(source.doc),M.payload(remote)))return{doc:remote,commit:current,unchanged:true};
    if(current!==selected.tip)throw Error('После загрузки истории появились новые коммиты. Обновите историю перед восстановлением.');
    const doc={...source.doc,revision:crypto.randomUUID(),updatedAt:new Date().toISOString()};
    progress('Проверяем картинки и видео выбранного снимка…');
    const entries=[entry(W.path,doc),...await mediaEntries(doc,source.sha,current,token)];
    if(W.id==='final')entries.push(entry('outputs/eco-bunino-hugo/static/presentation-edits.json',doc));
    progress('Создаем новое сохранение, сохраняя всю историю…');
    const commit=await makeCommit(current,entries,token,'Restore presentation from '+source.sha.slice(0,7));
    await api('/git/refs/heads/'+W.ref,token,'PATCH',{sha:commit,force:false});
    return{doc,commit};
  }
  async function fork(selected,id,title,token,progress=()=>{}){
    checkWorkspace();requireToken(token);
    id=String(id).trim().toLowerCase();title=String(title).trim();
    if(!/^[a-z][a-z0-9-]{1,39}$/.test(id)||id==='final'||!title||title.length>100)throw Error('Введите имя до 100 символов и ID из 2–40 латинских букв, цифр или дефисов, начиная с буквы.');
    const author={id,title,ref:'codex/edit/'+id,path:`workspaces/${id}/presentation-edits.json`,basePath:`workspaces/${id}/base.json`};
    progress('Проверяем снимок и свободен ли ID…');
    const source=await snapshot(selected.sha,selected.tip,token),main=await head('main',token),registry=G.decode(await file('workspace-registry.json',main,token)),markerPath=`workspaces/${id}/history-source.json`,marker={workspace:W.id,sha:source.sha};
    const registered=W.validate(registry).find(w=>w.id===id);
    const exists=await api('/git/ref/heads/'+author.ref,token,'GET',undefined,true);
    if(exists){
      const receipt=await file(markerPath,exists.object.sha,token,true);
      if(!receipt||!M.equal(G.decode(receipt),marker))throw Error('ID уже занят другой рабочей копией. Выберите новый ID.');
      await document(author.path,exists.object.sha,token);await document(author.basePath,exists.object.sha,token);
      // An acknowledged or interrupted retry never rewrites an existing author branch.
      if(registered)return registered;
    }else{
      if(registered)throw Error('ID уже есть в реестре. Откройте существующую копию.');
      W.validate({...registry,workspaces:[...registry.workspaces,author]});
      progress('Создаем копию выбранного снимка, включая его медиа…');
      const baseline=await document('presentation-edits.json',main,token),entries=[entry(author.path,source.doc),entry(author.basePath,baseline),entry(markerPath,marker),...await mediaEntries(source.doc,source.sha,main,token)];
      const commit=await makeCommit(main,entries,token,'Start workspace '+id+' from '+source.sha.slice(0,7));
      await api('/git/refs',token,'POST',{ref:'refs/heads/'+author.ref,sha:commit});
    }
    progress('Добавляем ссылку на копию в общий список…');
    const updated={...registry,workspaces:[...registry.workspaces,author]};W.validate(updated);
    const commit=await makeCommit(main,[entry('workspace-registry.json',updated),entry('outputs/eco-bunino-hugo/static/workspace-registry.json',updated)],token,'Register history workspace '+id);
    await api('/git/refs/heads/main',token,'PATCH',{sha:commit,force:false});return author;
  }
  window.PresenterHistory={list,snapshot,restore,fork};
})();
