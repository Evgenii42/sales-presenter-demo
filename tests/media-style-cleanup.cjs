/* Final native media, itinerary and private-control checks. Public mode has no document/media fixtures. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.MEDIA_STYLE_PUBLIC==='1',out='test-results/media-style-cleanup'+(live?'-public':'');fs.mkdirSync(out,{recursive:true});
 const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json')),infra=JSON.parse(fs.readFileSync('content/pilot-2026-12-24/infrastructure-clean/release.json')),warm=JSON.parse(fs.readFileSync('content/pilot-2026-12-24/warm-media/release.json')),checks=[],errors=[];
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(45000);
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 try{
  if(!live){await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort());await c.addInitScript(()=>Object.defineProperty(navigator,'connection',{value:Object.assign(new EventTarget(),{saveData:false,effectiveType:'4g'})}))}
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  const p=await c.newPage();await p.goto(live?'https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final':'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene]');
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);for(const w of[p,q])await w.waitForSelector('#stage [data-scene="'+id+'"]')};
  for(const id of['P01','P02','U01','U05','T01.1','T01.2','T02.1','T02.2','B06']){await open(id);check(id+' shows only the primary external heading',(await Promise.all([p,q].map(w=>w.locator('#stage [data-scene-intro],#stage [data-scene-context]').allTextContents().then(a=>a.every(t=>!t.trim()))))).every(Boolean))}
  await open('U07');for(const n of[1,2,3,4]){const e=p.locator('#authored-answers [data-answer="'+n+'"]');if(await e.getAttribute('aria-pressed')!=='true')await e.click()}
  const nav=await p.evaluate(()=>PresenterSlideController.navigation()),ids=nav.slides.map(s=>s.id),ordered=['E01.3','E01.1','E01.4','E02.1','E02.3','E03.1','E03.2','E04.1','E04.2','U07R'];check('All four infrastructure stories keep their order and one merge',ordered.every((id,i)=>ids.filter(x=>x===id).length===1&&(i===0||ids.indexOf(ordered[i-1])<ids.indexOf(id))));
  for(const item of [...infra,...warm]){
   await open(item.scene);await p.waitForFunction(()=>document.querySelector('#stage .scene-frame>video')?.readyState>=3);
   // The intro-copy checks already visited these films. Existing shown/manual policy
   // must not be mistaken for an autoplay failure on this second visit.
   if(['U05','T02.2','B06'].includes(item.scene)&&await p.locator('#stage video').evaluate(v=>v.paused))await p.locator('[data-media-play]').click();
   for(const w of[p,q])await w.waitForFunction(()=>{const v=document.querySelector('#stage .scene-frame>video');return v?.readyState>=3&&!v.paused&&v.currentTime>0});
   const states=await Promise.all([p,q].map(w=>w.evaluate(()=>{const v=document.querySelector('#stage .scene-frame>video');return{src:v.dataset.editorMediaSrc,duration:v.duration,w:v.videoWidth,h:v.videoHeight,loop:v.loop,muted:v.muted}}))),s=item.probe.streams[0];
   check(item.scene+' plays the new full-frame video in both windows',states.every(state=>state.src===item.path&&Math.abs(state.duration-Number(item.probe.format.duration))<.1&&state.w===s.width&&state.h===s.height&&!state.loop&&state.muted)&&await q.locator('video[controls]').count()===0);
   const frame=Object.values(doc.scenes).find(r=>r.images?.hero?.src===item.path),count=frame.fields['media-chapters-hero'].trim().split(/\r?\n/).length;
   check(item.scene+' retains every chapter without filename fallback',await p.locator('[data-media-chapter]').count()===count&&await q.locator('[data-media-chapter]').count()===0);
   const h=await p.locator('#stage video').elementHandle();await p.locator('[data-media-play]').click();await p.waitForFunction(()=>document.querySelector('#stage video').paused);await p.locator('[data-media-chapter]').last().click();await p.waitForTimeout(100);
   check(item.scene+' seek preserves paused video DOM',await h.evaluate(v=>v.isConnected&&v.paused));
   if(item.scene==='E04.1'||item.scene==='U05')await p.screenshot({path:out+'/'+item.scene+'.png'});
  }
  if(!live){
   await open('U15');await p.locator('#authored-answers [data-answer="2"]').click();const rental=warm.find(r=>r.scene==='S82.1');
   await p.waitForFunction(path=>PresenterSelectedNextMedia.snapshot().desired===path&&PresenterSelectedNextMedia.snapshot().entries>0,rental.path);await q.waitForFunction(path=>PresenterSelectedNextMedia.snapshot().desired===path&&PresenterSelectedNextMedia.snapshot().received>0,rental.path);
   check('The formerly oversized rental movie now warms in the bounded pool',await p.evaluate(()=>PresenterSelectedNextMedia.snapshot().retainedBytes<=16*1024*1024)&&await q.evaluate(()=>PresenterSelectedNextMedia.snapshot().requests===0));
   await p.locator('#next').click();for(const w of[p,q]){await w.waitForSelector('#stage [data-scene="S82.1"]');await w.waitForFunction(()=>document.querySelector('#stage video')?.getAttribute('src')?.startsWith('blob:'))}check('Explicit Next consumes the newly eligible rental Blob in both windows',true);
  }
  check('No runtime exceptions',errors.length===0);
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({live,checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
