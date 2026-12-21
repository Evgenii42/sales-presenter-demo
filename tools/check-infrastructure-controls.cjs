/* Check map controls on the complete authored stage, without replaying media. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.INFRA_CONTROLS_LIVE==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/';
 const out='outputs/infrastructure-films-2026-12-18',doc=JSON.parse(fs.readFileSync('presentation-edits.json')),edges=doc.layout['story-links-five'].map(s=>s.split('|')),skip=new Set(doc.layout['skipped-slides']);
 const ids=['U07'];for(let n=1;n<=4;n++){let id=edges.find(([a,,v])=>a==='U07'&&v==='answer'+n)[1],seen=new Set();while(id!=='U07R'){if(seen.has(id))throw Error('Cycle');seen.add(id);if(!skip.has(id))ids.push(id);id=edges.find(([a])=>a===id)[1]}}ids.push('U07R');
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}}),checks=[];
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 const p=await c.newPage();try{
  if(live){const r=await c.request.get(base+'presentation-edits.json?controls='+Date.now());check('Live revision matches reviewed completion',r.ok()&&(await r.json()).revision===doc.revision)}
  await p.goto(base+'?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  for(const id of ids){await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');check(id+' exposes infrastructure controls',await p.locator('#infrastructure-controls').isVisible());
   if(!['U07','U07R'].includes(id)){const title=Object.entries(doc.scenes).find(([k])=>k.startsWith('[')&&JSON.parse(k)[1]===id&&JSON.parse(k)[2]==='brand'&&JSON.parse(k)[4]===0)?.[1]?.fields.title;check(id+' guide follows the current slide instead of a legacy segment',(await p.locator('#infrastructure-guide').textContent()).trim()===title)}
   if(id==='C-28478cb9-c68b-5efe-b2ea-617bc1c3b184'){check('Health map searches pharmacies',new URL(await p.locator('#infrastructure-map').getAttribute('href')).searchParams.get('text')==='аптеки Эко Бунино');await p.waitForFunction(()=>{const i=document.querySelector('#stage .scene-frame>img');return i?.dataset.editorMediaSrc==='media/editor/459fc0e6-0ee1-5066-a104-68fdd2b86fb9.webp'&&i.complete&&i.naturalWidth>0});await p.screenshot({path:out+'/'+(live?'live':'candidate')+'-current-guide-health.png',fullPage:true})}
  }
  for(const id of ['B06','P01']){await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');check('Leaving stage five hides infrastructure controls on '+id,await p.locator('#infrastructure-controls').isHidden())}
 }finally{await b.close();fs.writeFileSync(out+'/'+(live?'live':'candidate')+'-controls-checks.json',JSON.stringify({revision:doc.revision,explicitDocumentFixture:!live,mediaUnmocked:true,checks},null,2));console.log(JSON.stringify({passed:checks.filter(x=>x.ok).length,failed:checks.filter(x=>!x.ok).length}))}
})().catch(e=>{console.error(e);process.exit(1)});
