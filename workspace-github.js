/* Publish a resolved merge as one commit, then fast-forward main without a force update. */
(() => {
  'use strict';
  const config=window.PresenterWorkspace,root=config.apiRoot;
  const headers=token=>({Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',...(token?{Authorization:'Bearer '+token}:{})});
  async function request(path,options={}){
    const response=await fetch(root+path,{cache:'no-store',...options});
    if(!response.ok){const error=Error(response.status===401?'GitHub не принял токен. Проверьте его полное значение.':response.status===409||response.status===422?'Во время сборки появились новые изменения. Загрузите версии заново: устаревшая сборка не опубликована.':'GitHub: '+response.status+'. Операция не выполнена.');error.status=response.status;throw error;}
    return response.json();
  }
  function decode(file){if(typeof file.content!=='string')throw Error('GitHub не вернул документ');try{return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(atob(file.content.replace(/\s/g,'')),c=>c.charCodeAt(0))));}catch{throw Error('GitHub вернул поврежденный документ. Правки не опубликованы.');}}
  async function load(token=''){
    const h=headers(token),ref=await request('/git/ref/heads/main',{headers:h}),head=ref.object.sha;
    const paths=['workspaces/base.json',...config.choices.map(x=>x.path)];
    const values=await Promise.all(paths.map(path=>request('/contents/'+path+'?ref='+encodeURIComponent(head),{headers:h})));
    return{head,docs:Object.fromEntries(paths.map((path,i)=>[path,decode(values[i])]))};
  }
  async function synchronize(snapshot,doc,token){
    if(!token?.trim())throw Error('Для общей синхронизации нужен GitHub-токен с правом Contents: Read and write.');
    const h=headers(token),ref=await request('/git/ref/heads/main',{headers:h});if(ref.object.sha!==snapshot.head)throw Error('После сравнения появились новые изменения. Загрузите версии заново.');
    const commit=await request('/git/commits/'+snapshot.head,{headers:h});
    const final={...doc,schemaVersion:2,revision:crypto.randomUUID(),updatedAt:new Date().toISOString()};delete final.assets;
    const content=JSON.stringify(final,null,2)+'\n';if(new TextEncoder().encode(content).byteLength>900000)throw Error('Документ превышает 900 КБ. Сначала сократите его.');
    const paths=['presentation-edits.json','workspaces/editor-1/presentation-edits.json','workspaces/editor-2/presentation-edits.json','workspaces/base.json'];
    const tree=await request('/git/trees',{method:'POST',headers:{...h,'Content-Type':'application/json'},body:JSON.stringify({base_tree:commit.tree.sha,tree:paths.flatMap(path=>[path,'outputs/eco-bunino-hugo/static/'+path]).map(path=>({path,mode:'100644',type:'blob',content}))})});
    const next=await request('/git/commits',{method:'POST',headers:{...h,'Content-Type':'application/json'},body:JSON.stringify({message:'Merge author workspaces and synchronize all presentations',tree:tree.sha,parents:[snapshot.head]})});
    await request('/git/refs/heads/main',{method:'PATCH',headers:{...h,'Content-Type':'application/json'},body:JSON.stringify({sha:next.sha,force:false})});
    return{doc:final,commit:next.sha};
  }
  window.PresenterWorkspaceGitHub={load,synchronize,decode};
})();
