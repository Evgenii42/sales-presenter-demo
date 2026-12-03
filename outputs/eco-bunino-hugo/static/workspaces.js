/* Three presentation documents share one runtime and immutable media assets. */
(() => {
  'use strict';
  const choices=[{id:'final',title:'Итоговая версия',path:'presentation-edits.json'},{id:'editor-1',title:'Редактор 1',path:'workspaces/editor-1/presentation-edits.json'},{id:'editor-2',title:'Редактор 2',path:'workspaces/editor-2/presentation-edits.json'}];
  const requested=new URL(location.href).searchParams.get('workspace')||'final',current=choices.find(x=>x.id===requested);
  const apiRoot='https://api.github.com/repos/Evgenii42/sales-presenter-demo';
  function url(id,client=false){const u=new URL(client?'client.html':'index.html',location.href);u.searchParams.set('demo','1');u.searchParams.set('workspace',id);return u.href;}
  window.PresenterWorkspace={...current||choices[0],valid:Boolean(current),choices,apiRoot,contentsRoot:apiRoot+'/contents',apiPath:apiRoot+'/contents/'+(current||choices[0]).path,key:base=>requested==='final'?base:base+'.workspace.'+requested,url};
})();
