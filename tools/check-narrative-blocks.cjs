/* Real authored data, synchronized windows and preserved paths of each narrative release. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const slug=process.argv[2];if(!/^block[567]-[a-z0-9-]+$/.test(slug||''))throw Error('Provide release slug');
 const out='outputs/blocks-five-seven-2026-12-20/'+slug,live=process.env.NARRATIVE_LIVE==='1',prefix=live?'public':'local';
 const base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/';
 const doc=JSON.parse(fs.readFileSync(out+'/candidate.json')),plan=JSON.parse(fs.readFileSync(out+'/plan.json')),checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok:!!ok});console.log(name,!!ok);if(!ok)throw Error(name)};
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(20000);
 let p,q;
 if(!live){
  await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));
  for(const film of plan.films)await c.route('**/'+film.src+'*',r=>{
   const bytes=fs.readFileSync(film.src),range=/bytes=(\d+)-(\d*)/.exec(r.request().headers().range||'');
   if(!range)return r.fulfill({body:bytes,contentType:'video/webm',headers:{'Accept-Ranges':'bytes'}});
   const start=+range[1],end=Math.min(range[2]?+range[2]:bytes.length-1,bytes.length-1);
   return r.fulfill({status:206,body:bytes.subarray(start,end+1),contentType:'video/webm',headers:{'Accept-Ranges':'bytes','Content-Range':`bytes ${start}-${end}/${bytes.length}`,'Content-Length':String(end-start+1)}});
  });
 }
 try{
  p=await c.newPage();p.on('pageerror',e=>errors.push('manager '+e.message));await p.goto(base+'?demo=1&workspace=evgeniiz');await p.waitForSelector('#editor-entry:not([disabled])');
  q=await c.newPage();q.on('pageerror',e=>errors.push('customer '+e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);
  const scene=()=>p.locator('#stage [data-scene]').getAttribute('data-scene');
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');await q.waitForSelector('#stage [data-scene="'+id+'"]')};
  for(const film of plan.films){
   check(film.scene+' is available in working story',!doc.layout['skipped-slides'].includes(film.scene));await open(film.scene);
   for(const page of[p,q]){
    await page.waitForFunction(seconds=>{const v=document.querySelector('#stage video');return v&&v.readyState>=2&&Math.abs(v.duration-seconds)<.06},film.seconds,{timeout:60000});
    check(film.scene+' exact source '+(page===p?'manager':'client'),await page.locator('#stage video').evaluate((v,src)=>v.dataset.editorMediaSrc===src||v.getAttribute('src')===src,film.src));
    check(film.scene+' ordinary title '+(page===p?'manager':'client'),!/(?:Черновик|Draft)\s*[·:]/i.test(await page.locator('#stage').innerText()));
   }
   for(const page of[p,q])await page.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.currentTime>2.1},{},{timeout:45000});
   check(film.scene+' delayed automatic play in both windows',true);await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.paused);
   check(film.scene+' all frame-based chapters',await p.evaluate(src=>PresenterVideoChapters.defaults(src).map(c=>c.time),film.src).then(a=>JSON.stringify(a)===JSON.stringify(film.chapters.map(c=>c.time))));
   check(film.scene+' chapter controls count',await p.locator('[data-media-chapter]').count()===film.chapters.length);
   check(film.scene+' no customer controls',await q.locator('#media-controls,#block-navigation,[data-media-chapter],video[controls]').count()===0);
   // Chapter timing is validated for every boundary in the source audit; test first/middle/last end to end.
   for(const chapter of [film.chapters[0],film.chapters[Math.floor(film.chapters.length/2)],film.chapters.at(-1)]){
    await p.locator('[data-media-chapter="'+chapter.time+'"]').click();
    await q.waitForFunction(t=>{const v=document.querySelector('#stage video');return v?.paused&&!v.seeking&&Math.abs(v.currentTime-t)<.15},chapter.time,{timeout:45000});
    check(film.scene+' synchronized chapter '+chapter.time,true);
   }
   for(const rate of[.5,.75,1,1.5]){await p.locator('[data-media-speed="'+rate+'"]').click();await q.waitForFunction(rate=>document.querySelector('#stage video')?.playbackRate===rate,rate);}
   check(film.scene+' four speed controls synchronized',true);
   const record=doc.scenes[film.keys[0]],captions=(record.captions||[]).filter(c=>(c.target||'hero')==='hero');
   if(film.contextUrl){check(film.scene+' context accessible at working scene',await p.locator('#manager-context-link').getAttribute('href')===film.contextUrl);check(film.scene+' context link is manager only',await q.locator('#manager-context-link').count()===0);}
   if(captions.length){
    for(const page of[p,q]){
     check(film.scene+' saved captions '+(page===p?'manager':'client'),await page.locator('#stage [data-caption-id]').count()===captions.length);
     check(film.scene+' caption placement '+(page===p?'manager':'client'),await page.locator('#stage .scene-frame').evaluate(n=>{const v=n.querySelector('video').getBoundingClientRect(),notes=n.querySelector('.frame-notes').getBoundingClientRect();return notes.top>=v.bottom-1&&notes.bottom<=n.getBoundingClientRect().bottom+1}));
    }
   }
   await p.screenshot({path:out+'/'+prefix+'-'+film.scene+'-manager.jpg',type:'jpeg',quality:80});await q.screenshot({path:out+'/'+prefix+'-'+film.scene+'-client.jpg',type:'jpeg',quality:80});
  }
  // Exercise actual authored choices, not a synthetic replacement graph.
  if(slug.startsWith('block5-')){
   await open('U07');
   for(const n of[1,2,3,4]){
    const option=p.locator('#authored-answers [data-answer="'+n+'"]');await option.click();check('Infrastructure choice '+n+' stays',await scene()==='U07');await q.waitForSelector('#stage [data-scene=U07]');
   }
   check('All four infrastructure choices selected',await p.locator('#authored-answers [aria-pressed=true]:not([data-answer="0"])').count()===4);
   const route=[];
   for(let i=0;i<35;i++){
    await p.locator('#next').click();const id=await scene();route.push(id);await q.waitForSelector('#stage [data-scene="'+id+'"]');if(id==='B06')break;
   }
   fs.writeFileSync(out+'/'+prefix+'-infrastructure-path.json',JSON.stringify(route,null,2));
   check('Three child stories in order',route.indexOf('E01.3')>=0&&route.indexOf('E01.3')<route.indexOf('E01.1')&&route.indexOf('E01.1')<route.indexOf('E01.4'));
   check('All nine selected E stories visited once',plan.films.filter(f=>f.scene.startsWith('E')).every(f=>route.filter(id=>id===f.scene).length===1));
   check('Infrastructure merges once before environment',route.filter(id=>id==='U07R').length===1&&route.at(-2)==='U07R'&&route.at(-1)==='B06');
   await p.locator('#all-needs').click();check('Infrastructure choices retained in private needs',await p.locator('#needs-dialog').isVisible());await p.locator('#needs-close').click();
  }
  const gallery=await c.newPage();gallery.on('pageerror',e=>errors.push(e.message));await gallery.goto(base+'video-review.html?workspace=evgeniiz');
  for(const film of plan.films){const card=gallery.locator('#film-'+film.id);await card.waitFor();check(film.scene+' gallery exact source',await card.locator('video').getAttribute('src')===film.src);check(film.scene+' no status badge',await card.locator('.tag').count()===0);check(film.scene+' previous-film comparison',await card.getByRole('link',{name:/Сравнить с/}).count()===(film.previousSrc?.endsWith('.webm')?1:0));}
  check('All earlier gallery deliveries retained',live?await gallery.locator('[data-group=latest]').count()>=plan.oldLatestCount+plan.films.length:await gallery.locator('[data-group=latest]').count()===plan.oldLatestCount+plan.films.length);
  check('Original inventory retained',await gallery.locator('[data-group=current]').count()===plan.originalCurrentCount);
  const preview=await c.newPage();preview.on('pageerror',e=>errors.push(e.message));await preview.goto(base+'content/meeting-2026-12-20/'+slug+'/index.html');check('Full preview has each film',await preview.locator('video').count()===plan.films.length);
  for(const film of plan.films){const src=await preview.locator('article[id="'+film.scene+'"] video').getAttribute('src');check(film.scene+' correct preview URL',new URL(src,'https://example.test/sales-presenter-demo/content/meeting-2026-12-20/'+slug+'/index.html').pathname==='/sales-presenter-demo/'+film.src);}
  if(plan.films[0].contextUrl){
   await open(plan.films[0].scene);const popupPromise=p.waitForEvent('popup');await p.locator('#manager-context-link').click();const popup=await popupPromise;await popup.waitForLoadState('domcontentloaded');
   check('Working context page actually opens',await popup.locator('h1').innerText()==='Материалы к разговору');check('Context opens at correct scene',new URL(popup.url()).hash==='#'+plan.films[0].scene);await popup.close();
   await open('P01');check('Context link cleared outside the edited block',await p.locator('#manager-context-link').count()===0);
  }
  check('No browser exceptions',errors.length===0);
 }catch(e){errors.push(e.stack||String(e));for(const page of[p,q])if(page)await page.screenshot({path:out+'/'+prefix+'-failure-'+(page===p?'manager':'client')+'.jpg',type:'jpeg',quality:80}).catch(()=>{});}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({base,checks,errors},null,2));await b.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1;}
})();
