/* Two real presentation windows, current main payload and native movies. No publication writes. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.IMMEDIATE_LIVE==='1',out='test-results/immediate-ready-integration'+(live?'-public':'');fs.mkdirSync(out,{recursive:true});
 const checks=[],errors=[],timings=[],doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json'));
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(30000);
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 let passed=false;try{
  if(!live){
   await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));
   await c.route('https://api.github.com/**',r=>r.abort());await c.route('https://raw.githubusercontent.com/**/presentation-edits.json*',r=>r.fulfill({json:doc}));
   await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
  }else await c.route('https://api.github.com/**',r=>r.request().method()==='GET'?r.continue():r.abort());
  await c.addInitScript(()=>{
   window.movieEvents=[];const seen=new WeakSet();new MutationObserver(()=>{for(const v of document.querySelectorAll('#stage video'))if(!seen.has(v)){seen.add(v);for(const n of ['loadeddata','canplay','play'])v.addEventListener(n,()=>movieEvents.push({scene:v.closest('[data-scene]')?.dataset.scene,event:n,time:performance.now()}));}}).observe(document,{subtree:true,childList:true});
  });
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  const p=await c.newPage();await p.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene]');
  check('New autoplay module actually loaded',await p.locator('script[src*="media-controls.js"]').getAttribute('src')==='media-controls.js?v=0.50-immediate1');
  if(live){const response=await c.request.get(new URL('media-controls.js?v=0.50-immediate1&verify='+Date.now(),p.url()).href);check('Actual Pages module matches reviewed source bytes',response.ok()&&Buffer.compare(await response.body(),fs.readFileSync('media-controls.js'))===0)}
  for(const id of ['U05','E01.1','S71.1']){
   await p.evaluate(id=>PresenterSlideController.open(id),id);
   for(const a of[p,q]){await a.waitForSelector('#stage [data-scene="'+id+'"]');await a.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.currentTime>.1})}
   const events=await p.evaluate(id=>movieEvents.filter(e=>e.scene===id),id),ready=events.find(e=>e.event==='loadeddata'),play=events.find(e=>e.event==='play');
   timings.push({scene:id,events,readyToPlayMs:ready&&play?play.time-ready.time:null});
   check(id+' starts in both windows without a two-second hold',!!ready&&!!play&&play.time-ready.time<1500);
   check(id+' client keeps private controls and no loop',await q.locator('#stage video').evaluate(v=>!v.controls&&!v.loop));
  }
  await p.evaluate(()=>PresenterSlideController.open('U05'));for(const a of[p,q])await a.waitForFunction(()=>document.querySelector('#stage [data-scene="U05"] video')?.currentTime>.1);
  const handle=await p.locator('#stage video').elementHandle(),client=await q.locator('#stage video').elementHandle(),title=await q.locator('#stage h1').textContent(),clock=await client.evaluate(v=>v.currentTime);
  await p.locator('#authored-answers [data-answer="1"]').click();await p.waitForTimeout(300);
  check('Need choice keeps both video nodes and current playback',await handle.evaluate(v=>v.isConnected&&!v.paused)&&await client.evaluate((v,t)=>v.isConnected&&!v.paused&&v.currentTime>t,clock)&&await q.locator('#stage h1').textContent()===title);
  await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.paused);await p.waitForTimeout(700);
  check('Manager manual pause is retained in both windows',await handle.evaluate(v=>v.paused)&&await client.evaluate(v=>v.paused));
  check('No runtime exceptions',errors.length===0);passed=true;
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({live,passed,checks,errors,timings},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
