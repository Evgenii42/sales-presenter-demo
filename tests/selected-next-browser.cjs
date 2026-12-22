/* Controlled latency, actual committed documents/media. No publication writes. */
const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const read=p=>cp.execFileSync('git',['show','HEAD:'+p],{maxBuffer:32*1024*1024}),cache=new Map(),sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const browser=await chromium.launch(require('./browser-options.cjs')()),rows=[],errors=[];
 try{for(const scenario of [{name:'cold-before',before:true,latency:400},{name:'warm-after',latency:400},{name:'slow-before',before:true,latency:1500},{name:'slow-after',latency:1500},{name:'cached-after',latency:0},{name:'saver-after',saver:true,latency:400}]){
  if(process.env.PREFETCH_SCENARIO&&scenario.name!==process.env.PREFETCH_SCENARIO)continue;
  const c=await browser.newContext({viewport:{width:1500,height:1000}}),requests=[];
  await c.addInitScript(()=>{window.prefetchFrameTimes={};const seen=new WeakSet();new MutationObserver(()=>{for(const v of document.querySelectorAll('#stage video'))if(!seen.has(v)){seen.add(v);v.requestVideoFrameCallback(()=>{const id=v.closest('[data-scene]')?.dataset.scene;if(id&&v.isConnected)window.prefetchFrameTimes[id]=performance.timeOrigin+performance.now();});}}).observe(document,{subtree:true,childList:true});});
  if(scenario.saver)await c.addInitScript(()=>Object.defineProperty(navigator,'connection',{value:Object.assign(new EventTarget(),{saveData:true,effectiveType:'4g'})}));
  await c.route('**/workspace-registry.json',r=>r.fulfill({body:read('workspace-registry.json'),contentType:'application/json',headers:{'X-Presenter-Test-Fixture':'1'}}));
  await c.route('**/presentation-edits.json*',r=>r.fulfill({body:read('presentation-edits.json'),contentType:'application/json',headers:{'X-Presenter-Test-Fixture':'1'}}));
  await c.route('https://api.github.com/**',r=>r.abort());
  await c.route('**/media/**',async r=>{const path='media/'+new URL(r.request().url()).pathname.split('/media/').at(-1);try{let data=cache.get(path);if(!data){data=read(path);cache.set(path,data);}const range=/bytes=(\d+)-(\d*)/.exec(r.request().headers().range||''),start=range?+range[1]:0,end=range?.[2]?Math.min(+range[2],data.length-1):data.length-1;requests.push({path,kind:r.request().resourceType(),bytes:end-start+1});if(/\.webm$/.test(path))await sleep(scenario.latency);await r.fulfill({status:range?206:200,body:data.subarray(start,end+1),headers:{'Content-Type':path.endsWith('.webm')?'video/webm':path.endsWith('.svg')?'image/svg+xml':'image/webp','Content-Length':String(end-start+1),'Access-Control-Allow-Origin':'*','Accept-Ranges':'bytes',...(range?{'Content-Range':`bytes ${start}-${end}/${data.length}`}:{})}});}catch{await r.abort();}});
  if(scenario.before)for(const file of ['editor.js','editor-images.js','manager.js','media-controls.js'])await c.route('**/'+file+'*',r=>r.fulfill({body:cp.execFileSync('git',['show','67e939601919fa967fcf92f16f64d363031d5354:outputs/eco-bunino-hugo/static/'+file]),contentType:'text/javascript'}));
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:1419/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene]');
  await p.evaluate(()=>PresenterSlideController.open('U05'));await p.waitForFunction(()=>document.querySelector('#stage video')?.dataset.autoReadyAt);
  const original=await p.locator('#stage video').elementHandle(),title=await p.locator('#stage h1').textContent();
  await p.locator('#authored-answers [data-answer="0"]').click();await p.locator('#authored-answers [data-answer="1"]').click();
  assert(await original.evaluate(v=>v.isConnected));assert.equal(await p.locator('#stage h1').textContent(),title);
  if(scenario.name==='warm-after'){
   if(await original.evaluate(v=>v.paused))await p.locator('[data-media-play]').click();await p.waitForTimeout(300);
   const clock=await original.evaluate(v=>v.currentTime);
   await p.locator('#authored-answers [data-answer="2"]').click();
   await p.waitForTimeout(300);
   assert(await original.evaluate((v,t)=>v.isConnected&&!v.paused&&v.currentTime>=t,clock));
   assert.equal(await p.locator('#stage h1').textContent(),title);
   await p.locator('#authored-answers [data-answer="0"]').click();await p.locator('#authored-answers [data-answer="1"]').click();
  }
  await p.waitForTimeout(3000+scenario.latency);
  for(const id of ['T01.1','T01.2']){
   const before=requests.length,start=Date.now();await p.locator('#next').click();
   for(const page of [p,q]){await page.waitForSelector('#stage [data-scene="'+id+'"]');await page.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);}
   const readyMs=Date.now()-start,src=await p.locator('#stage video').getAttribute('src'),pool=await p.evaluate(()=>window.PresenterSelectedNextMedia?.snapshot());
   assert(await q.locator('#stage video').evaluate(v=>!v.controls&&!v.loop));assert((pool?.retainedBytes||0)<=16*1024*1024);
   rows.push({scenario:scenario.name,id,readyBothMs:readyMs,src,pool,transitionRequests:requests.length-before});
   await p.waitForTimeout(3000+scenario.latency);
   rows.at(-1).firstPresentedBothMs=Math.max(...await Promise.all([p,q].map(page=>page.evaluate(id=>window.prefetchFrameTimes[id]||0,id))))-start;
   if(!scenario.before&&!scenario.saver)assert(src.startsWith('blob:'),'completed selected file should be consumed');
  }
  if(!scenario.before){
   if(scenario.saver)assert.equal(await p.evaluate(()=>PresenterSelectedNextMedia.snapshot().requests),0);
   if(scenario.name==='warm-after'){
    const late=await c.newPage();await late.goto(q.url());await late.waitForSelector('#stage [data-scene="T01.2"]');await late.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);assert(await late.locator('#stage video').evaluate(v=>!v.controls));await late.close();
    await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');await p.waitForSelector('body.editor-on');assert.equal(await p.evaluate(()=>PresenterSelectedNextMedia.snapshot().desired),undefined);
    await p.getByRole('button',{name:'Готово',exact:true}).click();
   }
   await p.locator('#back').click();await p.waitForSelector('#stage [data-scene="T01.1"]');
   await p.evaluate(()=>PresenterSelectedNextMedia.dispose());assert.equal(await p.evaluate(()=>PresenterSelectedNextMedia.snapshot().retainedBytes),0);
  }
  rows.push({scenario:scenario.name,totalRequests:requests.length,totalBytes:requests.reduce((n,r)=>n+r.bytes,0)});console.log(scenario.name,'passed');await c.close();
 }}finally{await browser.close();fs.mkdirSync('work',{recursive:true});fs.writeFileSync('work/selected-next-browser'+(process.env.PREFETCH_SCENARIO?'-'+process.env.PREFETCH_SCENARIO:'')+'.json',JSON.stringify({rows,errors},null,2));}
 assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exitCode=1});
