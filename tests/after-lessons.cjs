/* Content/navigation acceptance with real VP9 media; public mode uses actual published JSON. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.AFTER_LESSONS_PUBLIC==='1',out='test-results/after-lessons'+(live?'-public':'');fs.mkdirSync(out,{recursive:true});
 const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json')),checks=[],errors=[];
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(45000);
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 try{
  if(!live){await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort())}
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  const p=await c.newPage();await p.goto(live?'https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final':'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const client=await c.newPage();await client.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await client.waitForSelector('#stage [data-scene]');
  await p.evaluate(()=>PresenterSlideController.open('U01'));for(const w of[p,client])await w.waitForSelector('#stage [data-scene="U01"]');await p.locator('#authored-answers [data-answer="2"]').click();await p.evaluate(()=>PresenterSlideController.open('U07'));for(const w of[p,client])await w.waitForSelector('#stage [data-scene="U07"]');
  await p.locator('#authored-answers [data-answer="3"]').click();
  const nav=await p.evaluate(()=>PresenterSlideController.navigation()),ids=nav.slides.map(s=>s.id),at=ids.indexOf('E01.4');
  check('School/daycare precede one consolidated leisure video',ids.indexOf('E01.3')<ids.indexOf('E01.1')&&ids.indexOf('E01.1')<at);
  check('All five repeated leisure screens are absent',!ids.some(id=>['E01.5','E01.6','C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d','C-37b672ba-1e3c-4c7f-a868-d5c5ad8afdfb','C-8db79db0-270e-424c-beaf-d1e64ae5c145'].includes(id)));
  check('Second selected story remains after the child story',ids.indexOf('E03.1')>at&&ids.indexOf('E03.2')>at&&ids.filter(x=>x==='U07R').length===1);
  await p.evaluate(()=>PresenterSlideController.open('E01.1'));await p.waitForSelector('#stage [data-scene="E01.1"]');await p.locator('#next').click();
  for(const w of[p,client]){await w.waitForSelector('#stage [data-scene="E01.4"]');await w.waitForFunction(()=>{const v=document.querySelector('#stage .scene-frame>video');return v?.readyState>=3&&!v.paused&&v.currentTime>0})}
  const media=await p.evaluate(()=>{const v=document.querySelector('#stage .scene-frame>video');window.afterLessonsVideo=v;return{source:v.dataset.editorMediaSrc,duration:v.duration,width:v.videoWidth,height:v.videoHeight,loop:v.loop,muted:v.muted}});
  check('Both windows decode and autoplay the supplied full-frame movie',Math.abs(media.duration-39.16)<.1&&media.width===1920&&media.height===964&&!media.loop&&media.muted);
  check('New immutable movie is selected',media.source?.includes('3b9255d9-c366-4ad7-a87e-45d3e739bfef.webm'));
  check('Seven private chapter buttons are present',await p.locator('[data-media-chapter]').count()===7&&await client.locator('[data-media-chapter]').count()===0);
  await p.locator('[data-media-play]').click();
  await p.locator('[data-media-chapter="20"]').click();await p.waitForFunction(()=>document.querySelector('#stage video')?.currentTime>=19.8);
  check('Chapter seek preserves current video DOM',await p.evaluate(()=>window.afterLessonsVideo===document.querySelector('#stage .scene-frame>video')));
  check('No leftover HTML captions or secondary header',await p.locator('#stage .scene-caption').count()===0);
  await p.locator('#next').click();await p.waitForSelector('#stage [data-scene="C-714bba27-6e70-51c0-9ee5-5127d06ad08a"]');
  check('Next continues into the other selected story',true);
  await p.locator('#back').click();await p.waitForSelector('#stage [data-scene="E01.4"]');check('Back returns directly to the consolidated movie',true);
  check('No runtime exceptions',errors.length===0);
  await p.screenshot({path:out+'/manager.png'});await client.screenshot({path:out+'/client.png'});
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({live,checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
