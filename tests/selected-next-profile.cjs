const fs=require('node:fs'),cp=require('node:child_process'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch(require('./browser-options.cjs')()),rows=[];
 try{for(const workspace of ['final','nikitas','evgeniiz','evgeniiz-archive-2026-12-21']){
  const c=await browser.newContext(),p=await c.newPage(),requests=[];let phase='startup';
  await c.route('http://127.0.0.1:1419/media/**',async r=>r.fulfill({response:await r.fetch({url:r.request().url().replace('http://127.0.0.1:1419','https://evgenii42.github.io/sales-presenter-demo')})}));
  if((process.env.PROFILE_TAG||'before').startsWith('before'))for(const file of ['editor.js','editor-images.js','manager.js','media-controls.js'])await c.route('**/'+file+'*',r=>r.fulfill({body:cp.execFileSync('git',['show','67e939601919fa967fcf92f16f64d363031d5354:outputs/eco-bunino-hugo/static/'+file]),contentType:'text/javascript'}));
  c.on('requestfinished',async r=>{if(/\/media\//.test(r.url()))try{requests.push({window:r.frame().page()===p?'manager':'client',phase,url:r.url(),type:r.resourceType(),bytes:(await r.sizes()).responseBodySize});}catch{}});
  await p.goto((process.env.PROTOTYPE_URL||'http://127.0.0.1:1419/')+'?demo=1&workspace='+workspace);
  await p.waitForSelector('#editor-entry:not([disabled])',{timeout:60000});
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
  await q.waitForSelector('#stage [data-scene]',{timeout:60000});
  for(const id of ['U05','T01.1','T01.2']){
   phase=id;const start=Date.now();if(id==='U05')await p.evaluate(id=>PresenterSlideController.open(id),id);else await p.locator('#next').click();
   await p.waitForSelector('#stage [data-scene="'+id+'"]');
   await p.waitForFunction(()=>{const v=document.querySelector('#stage .scene-frame>video'),i=document.querySelector('#stage .scene-frame>img');return v?v.readyState>=2:i?.complete&&i.naturalWidth>0},{},{timeout:90000});
   rows.push({workspace,id,waitingToReady:Date.now()-start,src:await p.locator('#stage .scene-frame>video,#stage .scene-frame>img').getAttribute('src'),pool:await p.evaluate(()=>window.PresenterSelectedNextMedia?.snapshot())});
   console.log(workspace,id,rows.at(-1));
   if(id==='U05'){await p.locator('#authored-answers [data-answer="0"]').click();await p.locator('#authored-answers [data-answer="1"]').click();}
   await p.waitForTimeout(5000);
  }
  rows.push({workspace,requests});await c.close();
 }}finally{await browser.close();fs.mkdirSync('work',{recursive:true});fs.writeFileSync('work/profile-'+(process.env.PROFILE_TAG||'before')+'.json',JSON.stringify(rows,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1});
