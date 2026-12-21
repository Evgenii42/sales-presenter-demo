/* One writable tab per workspace/profile. Different author workspaces remain independent. */
(() => {
  let release,held=false;
  async function acquire(){
    if(held)return true;
    if(!navigator.locks)throw Error('Для безопасного редактирования откройте эту страницу в актуальном Chrome или Edge.');
    return new Promise((resolve,reject)=>{
      navigator.locks.request('presenter-write:'+PresenterWorkspace.id,{ifAvailable:true},async lock=>{
        if(!lock){resolve(false);return;}
        held=true;resolve(true);await new Promise(r=>release=r);held=false;
      }).catch(reject);
    });
  }
  function close(){held=false;release?.();release=undefined;}
  window.PresenterEditorSession={acquire,close,get held(){return held}};
})();
