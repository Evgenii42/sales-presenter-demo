/* Reviewed snapshots: author refs are never reset by an owner release. */
(() => {
  'use strict';
  const W=PresenterWorkspace,M=PresenterMerge,G=PresenterWorkspaceGitHub;
  const {validateDoc}=PresenterEditsModel(PresenterImages);
  const headers=token=>({Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',...(token?{Authorization:'Bearer '+token}:{})});
  async function api(path,token,method='GET',body,optional=false){
    let r;try{r=await fetch(W.apiRoot+path,{method,headers:{...headers(token),...(body?{'Content-Type':'application/json'}:{})},cache:'no-store',signal:AbortSignal.timeout(30000),...(body?{body:JSON.stringify(body)}:{})});}catch(error){throw Error(error.name==='TimeoutError'||error.name==='AbortError'?'GitHub не ответил за 30 секунд. Результат отправки пока не подтвержден. Повторите с тем же ID, чтобы проверить или завершить создание.':'Не удалось связаться с GitHub. Проверьте соединение и повторите с тем же ID.');}
    if(optional&&r.status===404)return null;
    if(!r.ok)throw Error(r.status===401?'GitHub не принял токен.':r.status===409||r.status===422?'Версия изменилась во время операции. Загрузите сравнение заново. Ничего не перезаписано.':`GitHub: ${r.status}. Проверьте права и доступность API.`);
    try{return await r.json();}catch{throw Error('GitHub не вернул полный ответ. Результат отправки пока не подтвержден. Повторите с тем же ID, чтобы проверить создание.');}
  }
  const head=(ref,token)=>api('/git/ref/heads/'+ref,token).then(x=>x.object.sha);
  const file=(path,sha,token,optional=false)=>api('/contents/'+path+'?ref='+encodeURIComponent(sha),token,'GET',undefined,optional);
  async function document(path,sha,token){const f=await file(path,sha,token);return validateDoc(G.decode(f));}
  function content(doc){const s=JSON.stringify(doc,null,2)+'\n';if(new TextEncoder().encode(s).length>900000)throw Error('Документ превышает 900 КБ.');return s;}
  const entry=(path,value)=>({path,mode:'100644',type:'blob',content:content(value)});
  async function commit(ref,sha,entries,token,message){
    const base=await api('/git/commits/'+sha,token),tree=await api('/git/trees',token,'POST',{base_tree:base.tree.sha,tree:entries}),next=await api('/git/commits',token,'POST',{message,tree:tree.sha,parents:[sha]});
    await api('/git/refs/heads/'+ref,token,'PATCH',{sha:next.sha,force:false});return next.sha;
  }
  async function load(token){
    await W.ready;const main=await head('main',token),registry=G.decode(await file('workspace-registry.json',main,token)),copies=W.validate(registry);
    const final=await document('presentation-edits.json',main,token),stateFile=await file('team-state.json',main,token,true),state=stateFile?G.decode(stateFile):{schemaVersion:1,receipts:{}};
    if(state.schemaVersion!==1||!state.receipts||typeof state.receipts!=='object')throw Error('Повреждены квитанции предыдущей сборки.');
    const authors=[];
    // Bounded requests also avoid an API burst with a growing team.
    for(const copy of copies.filter(x=>x.id!=='final')){
      const sha=await head(copy.ref,token),doc=await document(copy.path,sha,token),receipt=state.receipts[copy.id];
      const baseline=receipt?await document('team/accepted/'+copy.id+'.json',main,token):await document(copy.basePath,sha,token);
      authors.push({...copy,sha,doc,baseline,changed:!M.equal(M.payload(doc),M.payload(baseline))});
    }
    return{head:main,final,state,authors,copies};
  }
  function merge(snapshot,resolutions={}){
    let doc=snapshot.final,conflicts=[],unresolved=0;
    for(const author of snapshot.authors.filter(x=>x.changed)){
      const result=M.merge(author.baseline,[{label:'Итог',doc},{label:author.id,doc:author.doc}],resolutions[author.id]||{});
      doc=result.doc;unresolved+=result.unresolved;conflicts.push(...result.conflicts.map(c=>({...c,author:author.id,authorTitle:author.title})));
    }
    return{doc,conflicts,unresolved};
  }
  async function release(snapshot,doc,token){
    if(!token)throw Error('Нужен токен владельца выпуска.');
    if(await head('main',token)!==snapshot.head)throw Error('Итог изменился после сравнения. Загрузите версии заново.');
    const final={...validateDoc(doc),revision:crypto.randomUUID(),updatedAt:new Date().toISOString()},state=structuredClone(snapshot.state);
    const entries=[entry('presentation-edits.json',final),entry('outputs/eco-bunino-hugo/static/presentation-edits.json',final)];
    for(const author of snapshot.authors.filter(x=>x.changed)){
      state.receipts[author.id]={sourceSha:author.sha,acceptedAt:final.updatedAt};
      entries.push(entry('team/accepted/'+author.id+'.json',author.doc));
    }
    entries.push(entry('team-state.json',state));
    // Reuse immutable Git blobs. Never accept author code or overwrite a media UUID.
    const paths=[...new Set(Object.values(final.scenes).flatMap(s=>Object.values(s.images||{}).map(i=>i.src)))].filter(p=>/^media\/editor\/[a-f0-9-]{36}\.(webm|webp|png|jpg)$/i.test(p));
    for(const path of paths){
      const existing=await file(path,snapshot.head,token,true);let source;
      for(const author of snapshot.authors){if(!Object.values(author.doc.scenes).some(s=>Object.values(s.images||{}).some(i=>i.src===path)))continue;const candidate=await file(path,author.sha,token,true);if(candidate){if(source&&source.sha!==candidate.sha)throw Error('Разные медиа с одним именем: '+path);source=candidate;}}
      if(existing){if(source&&source.sha!==existing.sha)throw Error('Медиа в итоге отличается: '+path);continue;}
      if(!source)throw Error('Медиа не найдено в опубликованных копиях: '+path);
      entries.push({path,mode:'100644',type:'blob',sha:source.sha});
    }
    const sha=await commit('main',snapshot.head,entries,token,'Release reviewed presentation snapshots');return{doc:final,commit:sha};
  }
  function authorInput(id,title){
    id=String(id).trim().toLowerCase();title=String(title).trim();
    if(!title||title.length>100)throw Error('Введите имя редактора, до 100 символов.');
    if(!/^[a-z][a-z0-9-]{1,39}$/.test(id)||id==='final')throw Error('ID: от 2 до 40 символов, латинские буквы, цифры и дефис. Начните с буквы.');
    return{id,title,ref:'codex/edit/'+id,path:`workspaces/${id}/presentation-edits.json`,basePath:`workspaces/${id}/base.json`};
  }
  async function register(id,title,token,onProgress=()=>{}){
    const author=authorInput(id,title);id=author.id;title=author.title;
    if(!token)throw Error('Нужен токен владельца.');
    onProgress({step:0,text:'Проверяем доступ и свободен ли ID…'});
    const main=await head('main',token),registry=G.decode(await file('workspace-registry.json',main,token));
    const registered=registry.workspaces.find(x=>x.id===id);if(registered){const error=Error('Рабочая копия с этим ID уже существует. Откройте ее или выберите другой ID.');error.author=registered;throw error;}
    W.validate({...registry,workspaces:[...registry.workspaces,author]});
    onProgress({step:1,text:'Создаем отдельную рабочую копию от итоговой презентации…'});
    // Do not reuse or reset an existing branch: a previous interrupted registration is recoverable by the owner.
    const exists=await api('/git/ref/heads/'+author.ref,token,'GET',undefined,true);
    if(exists){
      // An interrupted registration can be retried without modifying this branch.
      const source=exists.object.sha,base=await file(author.basePath,source,token,true),doc=await file(author.path,source,token,true);
      if(!base&&!doc){const initial=await document('presentation-edits.json',source,token);await commit(author.ref,source,[entry(author.path,initial),entry(author.basePath,initial)],token,'Complete interrupted workspace '+id);}
      else if(!base||!doc)throw Error('Ветка уже существует без полной рабочей копии. Выберите другой ID или восстановите ее через GitHub.');
      else{validateDoc(G.decode(base));validateDoc(G.decode(doc));}
    }else{
      await api('/git/refs',token,'POST',{ref:'refs/heads/'+author.ref,sha:main});
      const final=await document('presentation-edits.json',main,token);
      await commit(author.ref,main,[entry(author.path,final),entry(author.basePath,final)],token,'Initialize author workspace '+id);
    }
    onProgress({step:2,text:'Добавляем редактора в общий список…'});
    const updated={...registry,workspaces:[...registry.workspaces,author]};
    await commit('main',main,[entry('workspace-registry.json',updated),entry('outputs/eco-bunino-hugo/static/workspace-registry.json',updated)],token,'Register author '+id);onProgress({step:3,text:'Копия готова.'});return author;
  }
  window.PresenterTeam={load,merge,release,register,authorInput};
})();
