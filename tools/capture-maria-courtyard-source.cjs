/* Freeze the real authored composition before the native film rebuild. */
const fs=require('fs'), {chromium}=require('playwright');
(async()=>{
 const out='outputs/maria-courtyard-film-rebuild-2026-12-19',source=JSON.parse(fs.readFileSync(out+'/maria-source.json'));
 const browser=await chromium.launch(require('../tests/browser-options.cjs')()),ctx=await browser.newContext({viewport:{width:2400,height:1500},deviceScaleFactor:1});
 await ctx.route('**/presentation-edits.json*',r=>r.fulfill({json:source,headers:{'X-Presenter-Test-Fixture':'1'}}));
 const p=await ctx.newPage();await p.goto('http://127.0.0.1:1315/?demo=1&workspace=marial');await p.waitForSelector('#editor-entry:not([disabled])');
 const rows=[];fs.mkdirSync(out+'/source-frames',{recursive:true});
 for(const id of ['B06-0','B06-1','B06-2','B06-3','B06-4','S61.1','S61.2','S61.3','S61.4','S61.5','S61.6','S62.1','S63.1','S63.2','S64.1','S64.2','S64.3']){
  const scene=id.split('-')[0];await p.evaluate(id=>PresenterSlideController.open(id),scene);await p.waitForSelector('#stage [data-scene="'+scene+'"]');
  if(id.startsWith('B06-')){await p.locator('#authored-answers [data-answer="0"]').click();if(id!=='B06-0')await p.locator('#authored-answers [data-answer="'+id.split('-')[1]+'"]').click();}
  await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(x=>x.complete&&x.naturalWidth));
  const frame=p.locator('#stage .scene-frame').first();await frame.screenshot({path:out+'/source-frames/'+id+'.png'});
  rows.push(await frame.evaluate((e,id)=>({id,frame:e.getBoundingClientRect().toJSON(),photo:e.querySelector('img')?.getAttribute('src'),fit:getComputedStyle(e.querySelector('img')).objectFit,labels:[...e.querySelectorAll('.frame-note')].map(x=>({text:x.innerText,bounds:x.getBoundingClientRect().toJSON()})),arrows:[...document.querySelectorAll('#stage [data-object]')].map(x=>({svgBounds:x.closest('svg').getBoundingClientRect().toJSON(),markup:x.outerHTML}))}),id));
 }
 fs.writeFileSync(out+'/source-geometry.json',JSON.stringify(rows,null,2));await browser.close();console.log('Captured '+rows.length+' original Maria compositions');
})().catch(e=>{console.error(e);process.exit(1)});
