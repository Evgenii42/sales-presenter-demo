const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/first-seven-sales-review-2026-12-19',live=process.env.SALES_LIVE==='1',deskOnly=process.env.SALES_DESK_ONLY==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/';
 const doc=JSON.parse(fs.readFileSync(out+'/candidate.json')),films=JSON.parse(fs.readFileSync('content/meeting-2026-12-19/sales-story-review/media.json')),checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok});console.log(name,ok);if(!ok)throw Error(name)};
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1711,height:1100}});
 if(!live){
  await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));
  for(const f of films)await c.route('**/'+f.path+'*',r=>{const bytes=fs.readFileSync(f.path),range=r.request().headers().range,match=/bytes=(\d+)-(\d*)/.exec(range||'');if(!match)return r.fulfill({body:bytes,contentType:'video/webm',headers:{'Accept-Ranges':'bytes'}});const start=+match[1],end=Math.min(match[2]?+match[2]:bytes.length-1,bytes.length-1);return r.fulfill({status:206,body:bytes.subarray(start,end+1),contentType:'video/webm',headers:{'Accept-Ranges':'bytes','Content-Range':`bytes ${start}-${end}/${bytes.length}`,'Content-Length':String(end-start+1)}})});
 }
 try{
  if(!deskOnly){
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1&workspace=evgeniiz');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);
  for(const f of films){
   await p.evaluate(id=>PresenterSlideController.open(id),f.scene);
   for(const page of[p,q]){await page.waitForSelector('#stage [data-scene="'+f.scene+'"]');await page.waitForFunction(seconds=>{const v=document.querySelector('#stage video');return v&&Math.abs(v.duration-seconds)<.1&&v.readyState>=2},f.seconds,{timeout:60000})}
   check(f.id+' exact new duration in both windows',true);
   check(f.id+' exact chapter count',await p.locator('[data-media-chapter]').count()===f.chapters.length);
   await p.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.currentTime>.1},{},{timeout:45000});
   check(f.id+' automatic playback uses normal policy',true);
   await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.paused);
   const seek=f.chapters[1][0];await p.locator('[data-media-chapter="'+seek+'"]').click();
   await q.waitForFunction(at=>{const v=document.querySelector('#stage video');return v?.paused&&!v.seeking&&Math.abs(v.currentTime-at)<.25},seek,{timeout:45000});
   check(f.id+' chapter seeks customer without resuming',true);
   check(f.id+' customer has no controls, chapters or navigation',await q.locator('#media-controls,#block-navigation,[data-media-chapter],video[controls]').count()===0);
   check(f.id+' movie has no competing external captions',await q.locator('#stage .frame-note').count()===0);
   await p.locator('[data-media-speed="0.75"]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.playbackRate===.75);check(f.id+' slow rate reaches customer',true);
   await p.locator('[data-media-speed="1"]').click();
   await p.screenshot({path:out+'/'+(live?'public':'local')+'-'+f.id+'-manager.jpg',type:'jpeg',quality:80,fullPage:true});
   await q.screenshot({path:out+'/'+(live?'public':'local')+'-'+f.id+'-client.jpg',type:'jpeg',quality:85,fullPage:true});
  }
  for(const mask of[1,5,15]){
   const choices=[1,2,3,4].filter(n=>mask&(1<<(n-1)));await p.evaluate(a=>{PresenterSlideController.open('B06');PresenterSlideController.selectChoice(0);for(const n of a)PresenterSlideController.selectChoice(n)},choices);
   for(const id of[...choices.map(n=>'S6'+n+'.1'),'B06R','B07']){await p.locator('#next').click();await p.waitForSelector('#stage [data-scene="'+id+'"]')}
   check('Selected courtyard sequence '+mask+' converges exactly before architecture',true);
  }
  const order=['B07','B07C','S76.2','S73.1','S74.1','S71.1','S72.1','S75.1','U08'];
  check('All nine architecture screens remain in order',JSON.stringify(await p.locator('[data-block-slide]').evaluateAll(a=>a.map(x=>x.dataset.blockSlide)))===JSON.stringify(order));
  for(const id of[...order.slice(1),'U15']){await p.locator('#next').click();await p.waitForSelector('#stage [data-scene="'+id+'"]')}
  check('New movies preserve the linear stage-seven exit',true);
  }
  const desk=await c.newPage();desk.on('pageerror',e=>errors.push(e.message));await desk.goto(base+'story-review.html');await desk.waitForSelector('[data-stage="7"]');
  check('Comparison desk has seven blocks',await desk.locator('[data-stage]').count()===7);
  for(let n=1;n<=7;n++){await desk.locator('[data-stage="'+n+'"]').click();await desk.locator('[data-mode="current"]').click();const current=await desk.locator('#copy').innerText();await desk.locator('[data-mode="proposal"]').click();check('Block '+n+' has distinct current and proposed scripts',current!==await desk.locator('#copy').innerText())}
  check('Four film comparisons include an honest static acoustic baseline',await desk.locator('#films article').count()===4&&await desk.locator('#films video').count()===7&&await desk.locator('#films img').count()===1);
  for(const n of[4,5,6]){await desk.locator('[data-stage="'+n+'"]').click();const count=await desk.locator('#path-choice option').count();await desk.locator('#path-choice').selectOption(String(count-1));check('Block '+n+' shows an actual multiple-choice path',await desk.locator('#path-choice option:checked').innerText().then(x=>x.includes('+'))&&await desk.locator('#path-time').innerText().then(x=>x.includes('экранов'))&&await desk.locator('#path-slides span').count()>3)}
  await desk.screenshot({path:out+'/'+(live?'public':'local')+'-comparison.jpg',type:'jpeg',quality:80,fullPage:true});
  await desk.setViewportSize({width:390,height:844});check('Comparison desk fits narrow viewport',await desk.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);throw e}finally{await b.close();fs.writeFileSync(out+'/'+(deskOnly?'local-desk':live?'public':'local')+'-checks.json',JSON.stringify({checks,errors},null,2));}
})().catch(e=>{console.error(e);process.exit(1)});
