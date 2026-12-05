(async () => {
  await PresenterWorkspace.ready;
  if(!PresenterWorkspace.valid){document.getElementById('merge-status').textContent=PresenterWorkspace.error||'Неизвестная рабочая копия.';document.getElementById('load-workspaces').disabled=true;return;}
  if(PresenterWorkspace.team){PresenterTeamDashboard.start();return;}
  'use strict';
  const W=PresenterWorkspace,M=PresenterMerge,G=PresenterWorkspaceGitHub,{validateDoc}=PresenterEditsModel(PresenterImages);
  const $=id=>document.getElementById(id),node=(tag,text,className)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(className)n.className=className;return n;};
  let snapshot,versions,base,result,resolutions={},graphOverrides={},busy=false;
  function setStatus(text){$('merge-status').textContent=text;}
  const description=id=>id==='final'?'Согласованная версия для показа и основа следующего дня.':'Отдельный черновик. Публикация не меняет чужую копию и итог.';
  for(const copy of W.choices){const card=node('article',undefined,'copy');card.append(node('h2',copy.title),node('p',description(copy.id)));const state=node('p','Версия еще не загружена','version-state');state.dataset.workspaceState=copy.id;const a=node('a','Открыть презентацию ↗');a.href=W.url(copy.id);a.target='_blank';a.rel='noopener noreferrer';card.append(state,a);$('workspace-cards').append(card);}
  function title(path){
    if(path[0]==='layout'){const stage=RouteGraphModel.stageFromKey(path[1]);return stage>0?brandManagerContent.navigation[stage-1].title+' · схема переходов':'Расположение и порядок блоков';}
    let id=path[1]||'';try{id=JSON.parse(id)[1];}catch{if(id.includes(':'))id=id.slice(id.indexOf(':')+1);}
    const authored=versions?.flatMap(v=>Object.entries(v.doc.scenes)).find(([k])=>k==='$slide:'+id||k==='$node:'+id)?.[1];
    return (authored?.fields.title||brandContent.scenes[id]?.title||'Слайд')+' · '+({title:'заголовок',context:'рассказ',objects:'объекты',captions:'подписи',images:'медиа',positions:'позиции','$caption-placement':'плашка и ее положение','$order':'порядок объектов','$transitions':'переходы'}[path.at(-1)]||path.at(-1)||'изменения');
  }
  function preview(option){if(!option.exists)return'Удалено';return typeof option.value==='string'?option.value:JSON.stringify(option.value,null,2);}
  function calculate(){
    if(!snapshot)return;result=M.merge(base,versions,resolutions);
    for(const[key,label]of Object.entries(graphOverrides))if(label){const source=label==='base'?base:versions.find(v=>v.label===label).doc;if(source.layout[key])result.doc.layout[key]=structuredClone(source.layout[key]);else delete result.doc.layout[key];}
    let error='';try{validateDoc(result.doc);}catch(e){error=e.message;}
    const total=versions.reduce((n,v)=>n+M.changes(base,v.doc).length,0);
    $('merge-validation').textContent=result.unresolved?`Осталось спорных мест: ${result.unresolved}.`:error?'Нужно проверить схему или документ: '+error:total?'Сборка прошла проверку. Можно синхронизировать три версии.':'Все три версии совпадают с общей базой.';
    $('merge-validation').dataset.error=String(Boolean(error));$('sync-workspaces').disabled=busy||!total||Boolean(error)||result.unresolved>0;$('download-merge').disabled=busy||Boolean(error)||result.unresolved>0;
    return error;
  }
  function render(){
    calculate();$('merge-review').hidden=false;const changes=$('change-list'),summary=$('change-summary');changes.replaceChildren();summary.replaceChildren();
    for(const version of versions){const rows=M.changes(base,version.doc),p=node('p',version.label+': '+rows.length+' изменений');summary.append(p);const id=W.choices.find(x=>x.title===version.label)?.id;if(id)document.querySelector('[data-workspace-state="'+id+'"]').textContent=rows.length?rows.length+' опубликованных изменений':'Совпадает с общей базой';for(const row of rows.slice(0,200))changes.append(node('li',version.label+' · '+title(row.path)));}
    $('conflict-panel').hidden=!result.conflicts.length;const list=$('merge-conflicts');list.replaceChildren();
    for(const conflict of result.conflicts){const box=node('article',undefined,'conflict');box.append(node('h3',title(conflict.path)),node('p',conflict.reason));const options=node('div',undefined,'conflict-options');for(const option of conflict.options){const label=node('label',undefined,'conflict-option'),input=node('input');input.type='radio';input.name=conflict.key;input.value=option.label;input.checked=resolutions[conflict.key]===option.label;input.onchange=()=>{resolutions[conflict.key]=option.label;calculate();};label.append(input,node('b',option.title),node('pre',preview(option)));options.append(label);}box.append(options);list.append(box);}
    const overrides=$('graph-overrides');overrides.replaceChildren();const keys=[...new Set([base,...versions.map(v=>v.doc)].flatMap(d=>Object.keys(d.layout||{})))].filter(key=>key==='route-links'||key.startsWith('story-links-'));
    for(const key of keys){const label=node('label',title(['layout',key])),select=node('select');select.setAttribute('aria-label',title(['layout',key]));select.append(new Option('Объединить независимые изменения',''),new Option('Общая база','base'),...versions.map(v=>new Option(v.label,v.label)));select.value=graphOverrides[key]||'';select.onchange=()=>{graphOverrides[key]=select.value;calculate();};label.append(select);overrides.append(label);}
  }
  async function load(){if(busy)return;busy=true;$('merge-review').hidden=true;$('load-workspaces').disabled=true;setStatus('Загружаем опубликованные версии из одной ревизии…');try{snapshot=await G.load($('merge-token').value.trim());base=validateDoc(snapshot.docs['workspaces/base.json']);versions=W.choices.map(copy=>({label:copy.title,doc:validateDoc(snapshot.docs[copy.path])}));resolutions={};graphOverrides={};busy=false;render();setStatus('Версии загружены. Независимые изменения объединены; спорные места требуют выбора.');}catch(e){snapshot=undefined;$('merge-review').hidden=true;setStatus(e.message+' Итоговая версия не изменена.');}finally{busy=false;$('load-workspaces').disabled=false;}}
  $('load-workspaces').onclick=load;
  $('download-merge').onclick=()=>{if(!result||result.unresolved||calculate())return;const blob=new Blob([JSON.stringify(result.doc,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=node('a');a.href=url;a.download='merged-presentation.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
  $('sync-workspaces').onclick=async()=>{if(busy||!snapshot||result.unresolved||calculate())return;busy=true;calculate();$('load-workspaces').disabled=true;setStatus('Публикуем одну сборку во все три версии…');try{const saved=await G.synchronize(snapshot,validateDoc(result.doc),$('merge-token').value.trim());snapshot={head:saved.commit,docs:{}};base=validateDoc(saved.doc);versions=W.choices.map(copy=>({label:copy.title,doc:validateDoc(saved.doc)}));resolutions={};graphOverrides={};busy=false;render();setStatus('Готово. Итог и обе рабочие копии синхронизированы. Редакторам нужно обновить страницу.');}catch(e){busy=false;calculate();setStatus(e.message);}finally{$('merge-token').value='';$('load-workspaces').disabled=false;}};
})();
