/* Scope preservation and real WebM playback in manager/client windows. */
const fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
const out='outputs/route-film-v3-2026-12-18',doc=JSON.parse(fs.readFileSync('presentation-edits.json')),before=JSON.parse(fs.readFileSync(out+'/before.json')),delta=JSON.parse(fs.readFileSync(out+'/film-delta.json')),merge=JSON.parse(fs.readFileSync(out+'/merge-delta.json')); delta.changedKeys.push(...merge.changedKeys); delta.media['T01.3']={src:'media/editor/8879f5c1-4955-5fa5-9c87-3e007af9d094.webm',duration:16};
const live=!!process.env.ROUTE_ADDITIONS_LIVE,base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/',prefix=live?'live':'candidate';
(async()=>{
 const checks=[],errors=[],check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 for(const [path,hash]of Object.entries(JSON.parse(fs.readFileSync(out+'/protected-hashes.json'))))check('Protected bytes: '+path,crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex')===hash);
 check('All other scene records remain exact',Object.entries(before.scenes).every(([k,v])=>delta.changedKeys.includes(k)||JSON.stringify(doc.scenes[k])===JSON.stringify(v)));
 check('Only the agreed duplicate skip changes layout; graph edges stay exact',Object.entries(before.layout).every(([k,v])=>k==='skipped-slides'?JSON.stringify(doc.layout[k])===JSON.stringify([...v,'T02.2']):JSON.stringify(doc.layout[k])===JSON.stringify(v)));
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(25000);let p,q;
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 if(live){const response=await c.request.get(base+'presentation-edits.json?accept='+Date.now());check('Live Pages serves the exact accepted revision',(await response.json()).revision===doc.revision);const video=await c.request.get(base+delta.media['T01.2'].src);check('Live immutable WebM bytes match the decoded release',crypto.createHash('sha256').update(await video.body()).digest('hex')===delta.sha256);}
 const scene=async(target,id)=>target.waitForSelector('#stage [data-scene="'+id+'"]');
 try{
  p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  check('Document passes the real validator',await p.evaluate(doc=>{PresenterEditsModel(PresenterImages).validateDoc(doc);return true},doc));
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'P01');
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);await scene(p,id);await scene(q,id)};
  await open('U05');await p.locator('#route-panel>summary').click();await p.locator('#route-origin').fill('Москва, проспект Куприна, 36к1');
  await p.evaluate(()=>{window.originalRouteOpen=window.open;window.testRouteCalls=[];window.open=url=>{testRouteCalls.push(url);return null}});
  for(const [id,address]of [['stadium-luzhniki','улица Лужники, 24, строение 1'],['stadium-spartak','Волоколамское шоссе, 69'],['stadium-dynamo','Ленинградский проспект, 36'],['stadium-cska','3-я Песчаная улица, 2А'],['stadium-lokomotiv','Большая Черкизовская улица, 125'],['stadium-torpedo','Восточная улица, 4А'],['kremlin','Московский Кремль'],['vdnh','проспект Мира, 119'],['tretyakov','Лаврушинский переулок, 10'],['sheremetyevo','аэропорт Шереметьево, терминал C'],['sheremetyevo-d','аэропорт Шереметьево, терминал D'],['domodedovo','аэропорт Домодедово'],['zhukovsky','Наркомвод, 3'],['station-leningradsky','Комсомольская площадь, 3'],['station-yaroslavsky','Комсомольская площадь, 5'],['station-kazansky','Комсомольская площадь, 2'],['station-kievsky','площадь Киевского Вокзала, 1'],['station-belorussky','площадь Тверская Застава, 7'],['station-paveletsky','Павелецкая площадь, 1А'],['station-kursky','улица Земляной Вал, 29'],['station-rizhsky','Рижская площадь, 1'],['station-savyolovsky','площадь Савеловского Вокзала, 2'],['station-vostochny','Амурская улица, 1с30']]){
   await p.locator('#route-destination').selectOption(id);await p.locator('#route-travel').selectOption('mt');await p.locator('#route-open').click();const u=new URL(await p.evaluate(()=>testRouteCalls.at(-1)));
   check(id+' routes to the selected stadium address',u.origin==='https://yandex.ru'&&u.searchParams.get('rtt')==='mt'&&u.searchParams.get('rtext').startsWith('Москва, проспект Куприна, 36к1~')&&u.searchParams.get('rtext').endsWith(address));
  }
  await p.locator('#route-destination').selectOption('custom');await p.locator('#route-custom').fill('ЛИЧНЫЙ ТЕСТОВЫЙ АДРЕС');await p.locator('#route-open').click();check('Personal route addresses still work',new URL(await p.evaluate(()=>testRouteCalls.at(-1))).searchParams.get('rtext').endsWith('ЛИЧНЫЙ ТЕСТОВЫЙ АДРЕС'));await p.evaluate(()=>{window.open=originalRouteOpen});
  for(const id of ['T01.2','T01.3','T02.6']){
   await open(id);
   for(const page of [p,q])await page.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);
   const state=async page=>page.locator('#stage video').evaluate(v=>({src:v.dataset.editorMediaSrc,time:v.currentTime,duration:v.duration,width:v.videoWidth,height:v.videoHeight,paused:v.paused,controls:v.controls,muted:v.muted,loop:v.loop,fit:getComputedStyle(v).objectFit}));
   const a=await state(p),d=await state(q),expected=delta.media[id];
   check(id+' actual new WebM and geometry match in both windows',[a,d].every(v=>v.src===expected.src&&v.width===1536&&v.height===746&&Math.abs(v.duration-expected.duration)<.1));
   check(id+' starts paused, contained, silent, without loops or client controls',[a,d].every(v=>v.paused&&!v.controls&&v.muted&&!v.loop&&v.fit==='contain')&&await q.locator('#media-controls').count()===0&&await p.locator('#media-controls').isVisible());
   check(id+' removes old photo pins and unverified metadata',await p.locator('#stage .frame-note>span,#stage [data-object],#stage .slide-meta-item').count()===0);
   check(id+' actual media uses same-origin delivery',await p.locator('#stage video').evaluate((v,url)=>v.src===url,new URL(expected.src,base).href));
   const time=id==='T01.3'?15:38;
   await p.locator('[data-media-seek]').evaluate((n,time)=>{n.value=String(time);n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));},time);
   await p.waitForFunction(time=>{const v=document.querySelector('#stage video');return v&&!v.seeking&&Math.abs(v.currentTime-time)<.2},time);
   await q.waitForFunction(time=>{const v=document.querySelector('#stage video');return v?.paused&&Math.abs(v.currentTime-time)<.4},time);
   check(id+' manager seek reaches the same client frame',true);
   await p.locator('[data-media-rate]').selectOption('1.5');await p.locator('[data-media-play]').click();await q.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.playbackRate===1.5});
   await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.paused);
   check(id+' private play, speed and pause synchronize',true);
   await p.screenshot({path:out+'/'+prefix+'-'+id+'-manager.png',fullPage:true});await q.screenshot({path:out+'/'+prefix+'-'+id+'-client.png',fullPage:true});
  }
  await open('T02.6');check('Repeat is explicitly optional in the manager speech',(await p.locator('#cue-action').textContent()).includes('не запуская общую часть заново'));
  await open('T01.2');check('Manager can ask for the personal destination',(await p.locator('#cue').textContent()).includes('Куда вы ездите чаще всего'));
  await open('U05');for(const n of [1,2])if(await p.locator('#authored-answers [data-answer="'+n+'"]').getAttribute('aria-pressed')!=='true')await p.locator('#authored-answers [data-answer="'+n+'"]').click();
  const chain=['T01.1','T01.2','T01.3','T02.1','T02.3','T02.4','T02.5','T02.6','C-22011da3-ab2e-403f-b854-d548a013ab38','C-183f44b0-a1ad-4bcd-b049-608e721403da','U07'];
  for(const id of chain){await p.locator('#next').click();await scene(p,id);await scene(q,id)}check('Both transport stories still merge once and reach infrastructure',true);
  await p.locator('#all-needs').click();check('Both selected stories remain in meeting needs',await p.locator('[data-choice-group="answer:U05"] input:checked').count()===2);await p.locator('#needs-close').click();
  check('No private manager panels on the client',await q.locator('#cue,#needs-dialog,.editor-toolbar,#route-planner').count()===0);
  await q.setViewportSize({width:390,height:844});check('Client has no narrow-screen overflow',await q.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);if(p)await p.screenshot({path:out+'/'+prefix+'-failed.png',fullPage:true});throw e}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({passed:checks.filter(v=>v.ok).length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
