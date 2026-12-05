/* One static runtime, isolated author branches, and a reviewed final. */
(() => {
  'use strict';
  const legacy=[{id:'final',title:'Итоговая версия',ref:'main',path:'presentation-edits.json'},...['editor-1','editor-2'].map((id,i)=>({id,title:'Редактор '+(i+1),ref:'main',path:`workspaces/${id}/presentation-edits.json`}))];
  const requested=new URL(location.href).searchParams.get('workspace')||'final';
  const apiRoot='https://api.github.com/repos/Evgenii42/sales-presenter-demo';
  const release=new URL(document.currentScript.src).searchParams.get('v');
  function url(id,client=false){const u=new URL(client?'client.html':'index.html',location.href);u.searchParams.set('demo','1');u.searchParams.set('workspace',id);if(release)u.searchParams.set('v',release);return u.href;}
  function validate(raw){
    if(raw?.schemaVersion!==1||!Array.isArray(raw.workspaces)||!raw.workspaces.length||raw.workspaces.length>100)throw Error('Поврежден реестр рабочих копий.');
    const ids=new Set(),refs=new Set();
    const list=raw.workspaces.map(x=>{
      if(!/^(final|[a-z][a-z0-9-]{1,39})$/.test(x.id)||ids.has(x.id)||typeof x.title!=='string'||!x.title.trim()||x.title.length>100)throw Error('Неверная рабочая копия.');ids.add(x.id);
      const final=x.id==='final',ref=final?'main':'codex/edit/'+x.id,path=final?'presentation-edits.json':`workspaces/${x.id}/presentation-edits.json`;
      if(x.ref!==ref||x.path!==path||refs.has(ref))throw Error('Неверная ветка рабочей копии.');refs.add(ref);
      return{id:x.id,title:x.title,ref,path,...(!final?{basePath:x.basePath==='workspaces/base.json'?x.basePath:`workspaces/${x.id}/base.json`}:{})};
    });
    if(!ids.has('final'))throw Error('В реестре нет итоговой версии.');return list;
  }
  const W=window.PresenterWorkspace={choices:legacy,apiRoot,contentsRoot:apiRoot+'/contents',key:base=>requested==='final'?base:base+'.workspace.'+requested,url,validate};
  function select(list){W.choices=list;const current=list.find(x=>x.id===requested);Object.assign(W,current||list[0],{valid:Boolean(current),apiPath:apiRoot+'/contents/'+(current||list[0]).path,team:list.some(x=>x.ref!=='main')});}
  select(legacy);
  W.ready=(async()=>{
    const local=await fetch('workspace-registry.json',{cache:'no-store'});
    if(!local.ok)throw Error('Не удалось загрузить реестр рабочих копий. Общая сборка недоступна до восстановления реестра.');
    let registry=await local.json();
    if(local.headers.get('X-Presenter-Test-Fixture')){if(registry.legacy)return;}
    else {try{const remote=await fetch(W.contentsRoot+'/workspace-registry.json?ref=main',{cache:'no-store',signal:AbortSignal.timeout(10000),headers:{Accept:'application/vnd.github+json'}});if(remote.ok){const file=await remote.json();registry=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(file.content.replace(/\s/g,'')),c=>c.charCodeAt(0))));}}catch{/* The deployed registry still opens existing copies during a transient API failure. */}}
    select(validate(registry));
  })().catch(error=>{W.valid=false;W.error=error.message;console.error(error.message);});
})();
