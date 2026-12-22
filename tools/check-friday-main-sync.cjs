/* Data/merge and actual manager/client acceptance for the owner-authorized sync. */
const fs=require('fs'),{chromium}=require('playwright'),M=require('../workspace-merge.js');
(async()=>{
 const out='outputs/friday-main-sync-2026-12-21',read=x=>JSON.parse(fs.readFileSync(out+'/'+x));
 const plan=read('plan.json'),prepared=read('prepared.json'),source=read('source.private.json'),archive=read('archive.private.json'),registry=read('registry.json');
 const live=process.env.FRIDAY_SYNC_LIVE==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/';
 const checks=[],errors=[],check=(name,ok)=>{checks.push({name,ok:!!ok});if(!ok)throw Error(name)};
 const browser=await chromium.launch(require('../tests/browser-options.cjs')());let passed=false;
 try{
  for(const ident of plan.targets){
   const baseline=JSON.parse(fs.readFileSync('team/accepted/'+ident+'.json'));
   check(ident+' no previous edits pending',M.changes(baseline,source).length===0);
   const edited=structuredClone(source),key=Object.keys(edited.scenes).find(k=>edited.scenes[k].fields?.title);
   edited.scenes[key].fields.title+=' [new edit check]';
   const merge=M.merge(baseline,[{label:'Итог',doc:source},{label:ident,doc:edited}]);
   check(ident+' next author edit merges cleanly',M.changes(baseline,edited).length===1&&merge.unresolved===0&&M.equal(M.payload(merge.doc),M.payload(edited)));
  }
  check('archive has no old differences pending',M.changes(JSON.parse(fs.readFileSync('team/accepted/'+plan.archiveId+'.json')),archive).length===0);
  const states=['final',...plan.active,plan.archiveId];
  const normalScenes=['P01','P02','U01','U05','U07','B06','B07','U15','C-739c4453-fb56-4517-9e55-b37bc71ec3b9'];
  const archiveScenes=['P01','U01','U05','U07','B06','B07',...Object.entries(archive.scenes).filter(([key,value])=>key.startsWith('$slide:')&&value.fields?.stage==='9').map(([key])=>key.slice(7))];
  for(const ident of states){
   const context=await browser.newContext({viewport:{width:1366,height:900}}),doc=ident===plan.archiveId?archive:source;
   context.on('page',p=>p.on('pageerror',e=>errors.push(ident+': '+e.message)));
   if(!live){
    await context.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));
    await context.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
    await context.route('https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/**/media/**',r=>{
     const path='media/'+new URL(r.request().url()).pathname.split('/media/').at(-1);
     if(path.includes('..')||!fs.existsSync(path))return r.abort();
     return r.fulfill({path,headers:{'X-Presenter-Test-Fixture':'1','Access-Control-Allow-Origin':'*'}});
    });
   }
   const manager=await context.newPage(),observed=[],reads=[];
   if(live)manager.on('response',response=>{
    if(!response.ok()||!response.url().includes('presentation-edits.json'))return;
    reads.push((async()=>{try{let data=await response.json();if(data.content)data=JSON.parse(Buffer.from(data.content.replace(/\s/g,''),'base64').toString('utf8'));if(data.schemaVersion===2)observed.push(data);}catch{}})());
   });
   await manager.goto(base+'?demo=1&workspace='+ident+'&v=0.47-friday-main1');
   await manager.waitForSelector('#editor-entry:not([disabled])');
   if(live){await Promise.all(reads);check(ident+' browser received exact published document',observed.some(d=>M.equal(d,doc)));}
   check(ident+' correct isolated workspace',await manager.evaluate(id=>PresenterWorkspace.valid&&PresenterWorkspace.id===id&&PresenterWorkspace.ref===(id==='final'?'main':'codex/edit/'+id),ident));
   check(ident+' graph/document validates in actual app',await manager.evaluate(d=>{PresenterEditsModel(PresenterImages).validateDoc(d);return true},doc));
   const client=await context.newPage();await client.goto(new URL(await manager.locator('#client-link').getAttribute('href'),base).href);
   check(ident+' client URL stays isolated',new URL(client.url()).searchParams.get('workspace')===ident);
   const scenes=(ident===plan.archiveId?archiveScenes:normalScenes).filter(id=>!id.startsWith('C-')||doc.scenes['$slide:'+id]);
   for(const scene of scenes){
    await manager.evaluate(id=>PresenterSlideController.open(id),scene);
    for(const page of[manager,client])await page.waitForSelector('#stage [data-scene="'+scene+'"]');
    const text=async page=>page.locator('#stage').evaluate(n=>({title:n.querySelector('h1')?.textContent||'',labels:[...n.querySelectorAll('.frame-note>span')].map(x=>x.textContent),media:[...n.querySelectorAll('img,video')].map(x=>x.dataset.editorMediaSrc||x.getAttribute('src')?.split('/media/').at(-1))}));
    check(ident+' '+scene+' two-window content matches',M.equal(await text(manager),await text(client)));
    check(ident+' '+scene+' manager controls private',await client.locator('#cue,#cue-action,#cue-proof,.manager-media-controls').count()===0);
    if(ident===plan.archiveId&&scene.startsWith('C-')){
     const original=Object.entries(doc.scenes).find(([key,value])=>key.startsWith('[')&&JSON.parse(key)[1]===scene&&value.images?.hero?.kind==='video');
     if(original){
      await manager.waitForFunction(src=>{let v=document.querySelector('#stage video');return v?.dataset.editorMediaSrc===src&&v.readyState>=2&&!v.error},original[1].images.hero.src,{timeout:60000});
      check(ident+' '+scene+' preserved apartment movie loads',true);
     }
    }
   }
   await manager.evaluate(()=>PresenterSlideController.open('B07'));
   check(ident+' compact linear architecture retained',await manager.evaluate(()=>{const n=PresenterSlideController.navigation();return n.stage===7&&n.slides.some(x=>x.id==='B07C')}));
   await manager.evaluate(()=>PresenterSlideController.open('T01.1'));
   await manager.bringToFront();
   await manager.waitForFunction(()=>{const v=document.querySelector('#stage video');return v?.dataset.autoReadyAt&&!v.paused&&v.currentTime>.1},{},{timeout:90000});
   await client.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.controls&&!v.paused&&v.currentTime>.1},{},{timeout:30000});
   check(ident+' actual automatic playback in both windows',true);
   if(ident==='final'||ident===plan.archiveId)await client.screenshot({path:out+'/'+(live?'public':'local')+'-'+ident+'.jpg'});
   if(live){
    const path=ident==='final'?'presentation-edits.json':'workspaces/'+ident+'/presentation-edits.json';
    const ref=ident==='final'?prepared.main:ident===plan.archiveId?prepared.archive:prepared.authors.find(x=>x.id===ident).after;
    const response=await context.request.get('https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/'+ref+'/'+path);
    check(ident+' actual immutable published snapshot',response.ok()&&M.equal(await response.json(),doc));
   }
   await context.close();console.log(ident+' passed');
  }
  check('No runtime exceptions',errors.length===0);passed=true;
 }catch(error){errors.push(error.stack||String(error));process.exitCode=1;}
 finally{await browser.close();fs.writeFileSync(out+'/'+(live?'public-browser':'local-browser')+'.json',JSON.stringify({passed,checks,errors},null,2));console.log({passed,checks:checks.length,errors});}
})();
