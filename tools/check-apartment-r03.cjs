/* Evgenii publication checks: media, private selection, chapters and clean client view. */
const fs=require('fs'),path=require('path'),crypto=require('crypto'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/apartment-r03-release-2026-12-21',plan=JSON.parse(fs.readFileSync(out+'/plan.json')),live=process.env.APARTMENT_LIVE==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/',checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok:!!ok});console.log(name,!!ok);if(!ok)throw Error(name)};
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(45000);
 let p,q;
 try{
  if(!live){const candidate=JSON.parse(fs.readFileSync(out+'/candidate.private.json'));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:candidate}));await c.route('https://raw.githubusercontent.com/**/media/**',r=>{const relative='media/'+decodeURIComponent(new URL(r.request().url()).pathname.split('/media/')[1]);if(!fs.existsSync(relative))return r.continue();const data=fs.readFileSync(relative),range=/bytes=(\d+)-(\d*)/.exec(r.request().headers().range||''),start=range?+range[1]:0,end=range?.[2]?Math.min(+range[2],data.length-1):data.length-1;return r.fulfill({status:range?206:200,body:data.subarray(start,end+1),headers:{'Content-Type':'video/webm','Access-Control-Allow-Origin':'*','Accept-Ranges':'bytes','Content-Length':String(end-start+1),...(range?{'Content-Range':`bytes ${start}-${end}/${data.length}`}:{})}})})}
  p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1&workspace=evgeniiz&v='+plan.candidateRevision);await p.waitForSelector('#editor-entry:not([disabled])');
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);
  const welcome='C-50d5b9e8-55e7-48d3-9146-2a091dee94ca',wait=async id=>{for(const a of[p,q])await a.waitForSelector('#stage [data-scene="'+id+'"]')};
  await p.locator('#chapters button[data-story-stage="9"]').click();await wait(welcome);check('Stage nine enters apartment selection welcome',true);
  for(const [rooms,kids,key]of[['0','yes','studio'],['1','','1'],['2','no','2-solo'],['2','yes','2-family'],['3','no','3-solo'],['3','yes','3-family']]){
   await p.evaluate(id=>PresenterSlideController.open(id),welcome);await wait(welcome);await p.locator('#apartment-story-children').selectOption(kids);await p.locator('#apartment-story-rooms').selectOption(rooms);
   check(key+' needs selection stays on welcome in both windows',await p.locator('#stage [data-scene]').getAttribute('data-scene')===welcome&&await q.locator('#stage [data-scene]').getAttribute('data-scene')===welcome);
   await p.locator('#next').click();await wait(plan.targets[key]);check(key+' correct movie in both windows',true);
   for(const a of[p,q])await a.waitForFunction(seconds=>{const v=document.querySelector('#stage video');return v?.duration===seconds&&!v.error&&!v.paused&&v.currentTime>.05},plan.seconds[key]);
   check(key+' real video duration and autostart in both windows',true);
   check(key+' only matching apartment movie in current sequence',await p.evaluate(targets=>PresenterSlideController.navigation().slides.filter(s=>Object.values(targets).includes(s.id)).length===1,plan.targets));
   const src=await p.locator('#stage video').getAttribute('data-editor-media-src'),chapters=plan.chapters[src]||[[0],[3.4],[6.08],[8.8],[11.4],[15.64],[19.76],[24.24],[29.36]];
   check(key+' exact chapter count',await p.locator('[data-media-chapter]').count()===chapters.length);
   await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.paused);
   const time=chapters[2][0];await p.locator('[data-media-chapter="'+time+'"]').click();await q.waitForFunction(t=>{const v=document.querySelector('#stage video');return v?.paused&&!v.seeking&&Math.abs(v.currentTime-t)<.2},time);
   check(key+' fractional chapter seeks synchronized client',true);
   check(key+' client has no video controls or private selection',await q.locator('#media-controls,[data-media-chapter],#apartment-story-fields').count()===0&&await q.locator('#stage video').evaluate(v=>!v.controls));
   await p.locator('#back').click();await wait(welcome);check(key+' back retains private room and child answers',await p.locator('#apartment-story-rooms').inputValue()===rooms&&await p.locator('#apartment-story-children').inputValue()===kids);
   await p.locator('#next').click();await wait(plan.targets[key]);await p.locator('#next').click();await wait('B09');check(key+' next resumes original plan story',true);
  }
  for(const rooms of['2','3']){await p.evaluate(id=>PresenterSlideController.open(id),welcome);await wait(welcome);await p.locator('#apartment-story-children').selectOption('');await p.locator('#apartment-story-rooms').selectOption(rooms);await p.locator('#next').click();check(rooms+' rooms never guess unknown child answer',await p.locator('#stage [data-scene]').getAttribute('data-scene')===welcome)}
  const gallery=await c.newPage();gallery.on('pageerror',e=>errors.push(e.message));await gallery.goto(base+plan.package+'index.html?v='+plan.candidateRevision);check('Public review gallery has all six variants',await gallery.locator('article').count()===6);
  check('Gallery no longer calls films unpublished',!await gallery.locator('body').innerText().then(s=>/пять сохранены|pending user|остальные пять сохранены/i.test(s)));
  for(const key of plan.variants){const video=gallery.locator('article[id="'+key+'"] video');await video.evaluate(v=>{v.src=v.querySelector('source[type="video/webm"]').src;v.muted=true;v.load()});await video.evaluate(v=>v.play());await gallery.waitForFunction(({key,seconds})=>{const v=document.querySelector('article[id="'+key+'"] video');return v?.duration===seconds&&v.currentTime>.1&&!v.error},{key,seconds:plan.seconds[key]});check(key+' gallery real WebM plays',true);await video.evaluate(v=>v.pause())}
  if(live){for(const item of plan.media){const r=await fetch(base+item.path+'?v='+item.sha256);check(item.path+' exact deployed SHA',r.ok&&crypto.createHash('sha256').update(Buffer.from(await r.arrayBuffer())).digest('hex')===item.sha256)}}
  check('No browser exceptions',errors.length===0);await gallery.screenshot({path:out+'/'+(live?'public':'local')+'-gallery.jpg',type:'jpeg',quality:85,fullPage:false});
 }catch(e){errors.push(e.stack||String(e));if(p&&!p.isClosed())await p.screenshot({path:out+'/'+(live?'public':'local')+'-failure.jpg',type:'jpeg',quality:80})}
 finally{fs.writeFileSync(out+'/'+(live?'public':'local')+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1}
})();
