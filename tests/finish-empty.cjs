/* Three selected finish stories, then unchanged four-layout story and closing. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.FINISH_PUBLIC==='1',out='test-results/finish-empty'+(live?'-public':'');fs.mkdirSync(out,{recursive:true});
 const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json')),release=JSON.parse(fs.readFileSync('content/pilot-2026-12-24/finish-empty/release.json')),checks=[],errors=[];
 const ids=['C-ddaf33da-1f4d-5c89-a43b-6a3653c1e6b3','C-8b625ad7-d90d-5367-a3a1-b5c55dc96031','C-3398c474-79c1-5899-86b0-cb361f12b130','C-611a4a8c-f423-5f57-b22a-dd9e4225a110'],entry='C-1457d240-17db-4c24-9f62-4adbb125f71e';
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(45000);
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 try{
  if(!live){await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort())}
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  const p=await c.newPage();await p.goto(live?'https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final':'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene]');
  await p.evaluate(id=>PresenterSlideController.open(id),entry);for(const w of[p,q])await w.waitForSelector('#stage [data-scene="'+entry+'"]');
  const intro=await p.locator('#stage .scene-frame>img').elementHandle(),title=await p.locator('#stage h1').textContent();
  for(const n of[1,2,3])await p.locator('#authored-answers [data-answer="'+n+'"]').click();
  check('Finish choices preserve the common intro in both windows',await intro.evaluate(e=>e.isConnected)&&await p.locator('#stage h1').textContent()===title&&await q.locator('#stage [data-scene]').getAttribute('data-scene')===entry);
  const nav=await p.evaluate(()=>PresenterSlideController.navigation()),sequence=nav.slides.map(s=>s.id);check('Three selected movies precede the layout story once',ids.every(id=>sequence.filter(x=>x===id).length===1)&&ids.every((id,i)=>i===0||sequence.indexOf(ids[i-1])<sequence.indexOf(id)));
  for(let i=0;i<ids.length;i++){
   await p.locator('#next').click();for(const w of[p,q]){await w.waitForSelector('#stage [data-scene="'+ids[i]+'"]');await w.waitForFunction(()=>{const v=document.querySelector('#stage .scene-frame>video');return v?.readyState>=3&&!v.paused&&v.currentTime>0})}
   const states=await Promise.all([p,q].map(w=>w.evaluate(()=>{const v=document.querySelector('#stage .scene-frame>video');return{src:v.dataset.editorMediaSrc,duration:v.duration,width:v.videoWidth,height:v.videoHeight,loop:v.loop,muted:v.muted}})));
   check('Movie '+(i+1)+' uses the exact new media and full frame',states.every(state=>state.src===release[i].path&&Math.abs(state.duration-Number(release[i].probe.format.duration))<.1&&state.width===(i<3?1920:1280)&&state.height===(i<3?1080:720)&&!state.loop&&state.muted));
   check('Movie '+(i+1)+' exposes chapters only to manager',await p.locator('[data-media-chapter]').count()===[3,3,2,4][i]&&await q.locator('[data-media-chapter]').count()===0&&await q.locator('video[controls]').count()===0);
   const handle=await p.locator('#stage video').elementHandle();await p.locator('[data-media-play]').click();await p.waitForFunction(()=>document.querySelector('#stage video').paused);
   await p.locator('[data-media-chapter]').last().click();await p.waitForTimeout(300);
   check('Movie '+(i+1)+' chapter keeps node and manual pause',await handle.evaluate(e=>e.isConnected&&e.paused&&e.currentTime>1));
   check('Movie '+(i+1)+' has no external secondary copy',await p.locator('#stage [data-scene-intro],#stage [data-scene-context]').allTextContents().then(a=>a.every(t=>!t.trim())));
   await p.screenshot({path:out+'/movie-'+(i+1)+'.png'});
  }
  await p.locator('#next').click();for(const w of[p,q])await w.waitForSelector('#stage [data-scene="C-739c4453-fb56-4517-9e55-b37bc71ec3b9"]');check('Selected movies merge into the existing closing screen',true);
  await p.locator('#back').click();await p.waitForSelector('#stage [data-scene="'+ids[3]+'"]');check('Back returns to the layout story',true);
  check('No runtime exceptions',errors.length===0);
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({live,checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
