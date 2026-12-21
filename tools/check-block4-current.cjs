const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/block4-current-release',live=process.env.ROUTES_CURRENT_LIVE==='1',prefix=live?'public':'local';
 const base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/';
 const doc=JSON.parse(fs.readFileSync(out+'/candidate.json')),plan=JSON.parse(fs.readFileSync(out+'/plan.json')),films=plan.films,checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok:!!ok});console.log(name,!!ok);if(!ok)throw Error(name)};
 const browser=await chromium.launch(require('../tests/browser-options.cjs')()),context=await browser.newContext({viewport:{width:1500,height:1000}});let manager,customer;
 if(!live){
  await context.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));
  for(const film of films)await context.route('**/'+film.src+'*',r=>{
   const bytes=fs.readFileSync(film.src),match=/bytes=(\d+)-(\d*)/.exec(r.request().headers().range||'');
   if(!match)return r.fulfill({body:bytes,contentType:'video/webm',headers:{'Accept-Ranges':'bytes'}});
   const start=+match[1],end=Math.min(match[2]?+match[2]:bytes.length-1,bytes.length-1);
   return r.fulfill({status:206,body:bytes.subarray(start,end+1),contentType:'video/webm',headers:{'Accept-Ranges':'bytes','Content-Range':`bytes ${start}-${end}/${bytes.length}`,'Content-Length':String(end-start+1)}});
  });
 }
 try{
  manager=await context.newPage();manager.on('pageerror',e=>errors.push(e.message));await manager.goto(base+'?demo=1&workspace=evgeniiz');await manager.waitForSelector('#editor-entry:not([disabled])');
  customer=await context.newPage();customer.on('pageerror',e=>errors.push(e.message));await customer.goto(new URL(await manager.locator('#client-link').getAttribute('href'),base).href);
  for(const film of films.filter(f=>f.scene!=='T02.2')){
   await manager.evaluate(id=>PresenterSlideController.open(id),film.scene);
   for(const page of[manager,customer]){
    await page.waitForSelector('#stage [data-scene="'+film.scene+'"]');
    await page.waitForFunction(seconds=>{const v=document.querySelector('#stage video');return v&&v.readyState>=2&&Math.abs(v.duration-seconds)<.06},film.seconds,{timeout:60000});
    check(film.scene+' exact source '+(page===manager?'manager':'client'),await page.locator('#stage video').evaluate((v,src)=>v.dataset.editorMediaSrc===src||v.getAttribute('src')===src,film.src));
    check(film.scene+' ordinary title '+(page===manager?'manager':'client'),!(await page.locator('#stage').innerText()).includes('Черновик ·'));
   }
   for(const page of[manager,customer])await page.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.currentTime>2.2},{},{timeout:45000});
   check(film.scene+' automatic playback in both windows',true);await manager.locator('[data-media-play]').click();await customer.waitForFunction(()=>document.querySelector('#stage video')?.paused);
   check(film.scene+' exact chapter count',await manager.locator('[data-media-chapter]').count()===film.chapters.length);
   check(film.scene+' precise defaults',await manager.evaluate(src=>PresenterVideoChapters.defaults(src).map(c=>c.time),film.src).then(a=>JSON.stringify(a)===JSON.stringify(film.chapters.map(c=>c.time))));
   check(film.scene+' no customer controls',await customer.locator('#media-controls,#block-navigation,[data-media-chapter],video[controls]').count()===0);
   for(const chapter of film.chapters){
    await manager.locator('[data-media-chapter="'+chapter.time+'"]').click();
    await customer.waitForFunction(t=>{const v=document.querySelector('#stage video');return v?.paused&&!v.seeking&&Math.abs(v.currentTime-t)<.15},chapter.time,{timeout:45000});
    check(film.scene+' synchronized chapter '+chapter.time,true);
    if(chapter===film.chapters[Math.floor(film.chapters.length/2)])await customer.screenshot({path:out+'/'+prefix+'-'+film.scene+'-client.jpg',type:'jpeg',quality:85});
   }
   await manager.locator('[data-media-speed="0.75"]').click();await customer.waitForFunction(()=>document.querySelector('#stage video')?.playbackRate===.75);check(film.scene+' speed sync',true);await manager.locator('[data-media-speed="1"]').click();
   if(['T02.3','T02.4','T02.5'].includes(film.scene)){
    const record=doc.scenes[film.keys[0]],count=(record.captions||[]).filter(c=>(c.target||'hero')==='hero').length;
    for(const page of[manager,customer])check(film.scene+' original captions '+(page===manager?'manager':'client'),await page.locator('#stage [data-caption-id]').count()===count);
    for(const page of[manager,customer])check(film.scene+' captions do not cover the film '+(page===manager?'manager':'client'),await page.locator('#stage .scene-frame').evaluate(n=>{const notes=n.querySelector('.frame-notes').getBoundingClientRect();return notes.top>=n.querySelector('video').getBoundingClientRect().bottom-1&&notes.bottom<=n.getBoundingClientRect().bottom+1}));
    if(film.scene==='T02.3')for(const page of[manager,customer])check('Existing top icons '+(page===manager?'manager':'client'),await page.locator('#stage .slide-meta-facts>li').count()===4);
   }
   await manager.screenshot({path:out+'/'+prefix+'-'+film.scene+'-manager.jpg',type:'jpeg',quality:80});
  }
  await manager.evaluate(()=>PresenterSlideController.open('U05'));await manager.waitForSelector('#stage [data-scene=U05]');await manager.locator('#authored-answers [data-answer="1"]').click();
  check('Need choice still stays on U05',await manager.locator('#stage [data-scene]').getAttribute('data-scene')==='U05');await customer.waitForSelector('#stage [data-scene=U05]');check('Client stays after need choice',true);
  const gallery=await context.newPage();gallery.on('pageerror',e=>errors.push(e.message));await gallery.goto(base+'video-review.html?workspace=evgeniiz');
  for(const film of films){
   const card=gallery.locator('#film-'+film.id);await card.waitFor();check(film.scene+' gallery no status badge',await card.locator('.tag').count()===0);check(film.scene+' review notes',await card.locator('textarea').count()===1);
   check(film.scene+' prior-film comparison',await card.getByRole('link',{name:/Сравнить с/}).count()===((!film.changed||film.previousSrc?.endsWith('.webm'))?1:0));check(film.scene+' gallery exact source',await card.locator('video').getAttribute('src')===film.src);
  }
  check('All earlier latest deliveries preserved',await gallery.locator('[data-group=latest]').count()===plan.oldLatestCount+8);check('Original inventory preserved',await gallery.locator('[data-group=current]').count()===plan.originalCurrentCount);
  check('Children and coffee retained',await gallery.locator('#film-school-v5-draft,#film-garden-v4-draft,#film-coffee-for-two-r08').count()===3);
  const preview=await context.newPage();preview.on('pageerror',e=>errors.push(e.message));await preview.goto(base+'content/meeting-2026-12-20/block4-current/index.html');
  check('Preview has ten films and old reference',await preview.locator('video').count()===11);
  for(const film of films){const src=await preview.locator('article[id="'+film.scene+'"] video').getAttribute('src');check(film.scene+' correct repository-relative preview',new URL(src,'https://example.test/sales-presenter-demo/content/meeting-2026-12-20/block4-current/index.html').pathname==='/sales-presenter-demo/'+film.src);}
  // T02.2 was explicitly skipped before this release. Keep the route, but test its new film in the full viewing page.
  const hidden=films.find(f=>f.scene==='T02.2'),article=preview.locator('article[id="T02.2"]'),video=article.locator('video');await video.evaluate(v=>v.load());await preview.waitForFunction(()=>document.querySelector('article[id="T02.2"] video').readyState>=2);
  await article.locator('details').first().locator('summary').click();
  for(const chapter of hidden.chapters){await article.locator('[data-t="'+chapter.time+'"]').click();await video.evaluate(v=>v.pause());await preview.waitForFunction(t=>{const v=document.querySelector('article[id="T02.2"] video');return !v.seeking&&Math.abs(v.currentTime-t)<.15},chapter.time);check('T02.2 full-preview chapter '+chapter.time,true);}
  check('Existing T02.2 skip preserved',doc.layout['skipped-slides'].includes('T02.2'));check('Park source is clickable',await preview.locator('a[href="https://um.mos.ru/places/park-na-pravom-beregu-reki-desny/"]').count()===1);
  await preview.locator('a[href="photo-credits.html"]').click();check('Attribution page reachable',(await preview.locator('h1').innerText()).includes('источники'));check('Park authorship and license explicit',(await preview.locator('#park-credits').innerText()).includes('Мой район')&&await preview.locator('#park-credits a[href="https://creativecommons.org/licenses/by/4.0/"]').count()===1);check('No browser errors',errors.length===0);
 }catch(e){errors.push(e.stack||String(e));const state=[];for(const page of[manager,customer])if(page)state.push(await page.locator('#stage video').evaluateAll(vs=>vs.map(v=>({time:v.currentTime,paused:v.paused,seeking:v.seeking,ready:v.readyState,src:v.currentSrc,error:v.error?.message}))));fs.writeFileSync(out+'/'+prefix+'-failure-state.json',JSON.stringify(state,null,2));}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({base,checks,errors},null,2));await browser.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1;}
})();
