const{chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const out='outputs/merged-routes-2026-12-16',a=JSON.parse(fs.readFileSync(out+'/change.json','utf8')),doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8')),live=!!process.env.ROUTES_PUBLIC,checks=[],errors=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}}),url='https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.2';
 const check=(name,ok)=>{checks.push({name,ok});console.log(name,ok);if(!ok)throw Error(name);};
 if(!live)await c.route(u=>u.origin===new URL(url).origin&&u.pathname.endsWith('/presentation-edits.json'),r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 // Exercise existing stream delivery without capturing the user's desktop or invoking a system picker.
 await c.addInitScript(()=>{window.routeCapture={calls:0,stopped:0};const track={readyState:'live',getSettings:()=>({displaySurface:'browser'}),addEventListener(){},stop(){window.routeCapture.stopped++;}};Object.defineProperty(navigator.mediaDevices,'getDisplayMedia',{value:async args=>{routeCapture.calls++;routeCapture.args=args;return{getVideoTracks:()=>[track],getTracks:()=>[track]};}});window.MediaStreamTrackProcessor=class{constructor(){this.readable=new ReadableStream({start(ctrl){const canvas=document.createElement('canvas');canvas.width=640;canvas.height=360;const g=canvas.getContext('2d');g.fillStyle='#007bfc';g.fillRect(0,0,640,360);ctrl.enqueue(new VideoFrame(canvas,{timestamp:0}));}});}};});
 await c.route('https://yandex.ru/maps/**',r=>r.fulfill({contentType:'text/html',body:'<p>Synthetic test destination</p>'}));
 const scene=async(p,id)=>{await p.waitForSelector(`#stage [data-scene="${id}"]`);await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));};
 const select=async(p,n)=>p.locator(`#authored-answers [data-answer="${n}"]`).click();
 const pressed=async(p,n)=>await p.locator(`#authored-answers [data-answer="${n}"]`).getAttribute('aria-pressed')==='true';
 let p,q;
 try{
  p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(url);await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'U05');
  await p.locator('#all-needs').click();await p.locator('#needs-purpose').selectOption('self');await p.locator('#needs-children').selectOption('yes');await p.locator('#needs-place').fill('Москва, тестовый адрес для маршрута');await p.locator('#needs-travel-modes input[value=auto]').check();await p.locator('#needs-dialog button[type=submit]').click();
  check('Known automobile need preselects the correct native slot',await pressed(p,2)&&!await pressed(p,1));
  check('Root picture survives mode selection',await p.locator('#stage .scene-frame img').getAttribute('src').then(s=>s.includes(doc.scenes[a.keys.U05].images.hero.src)));
  await p.screenshot({path:`${out}/${live?'public':'candidate'}-root.png`,fullPage:true});
  const auto=Array.from({length:6},(_,i)=>'T02.'+(i+1)),transit=Array.from({length:3},(_,i)=>'T01.'+(i+1));
  const visited=[];
  for(const[name,modes,expected]of[['auto',[2],auto],['transit',[1],transit],['mixed',[2,1],[...transit,...auto]],['walking',[3],[]]]){
   await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');await select(p,0);for(const n of modes)await select(p,n);
   check(name+' selection highlighted',await Promise.all(modes.map(n=>pressed(p,n))).then(xs=>xs.every(Boolean)));
   for(const id of [...expected,'U06']){
    await p.locator('#next').click();await scene(p,id);await scene(q,id);visited.push({name,id});
    const r=doc.scenes[a.keys[id]];
    const actualCaptions=await p.locator('#stage .frame-note>span').allTextContents(),expectedCaptions=r.captions.map(x=>x.text);
    check(name+' '+id+' exact copy and original captions',await p.locator('#cue').textContent()===r.fields['manager-cue']&&JSON.stringify(actualCaptions.sort())===JSON.stringify(expectedCaptions.sort()));
    check(name+' '+id+' client follows same slide privately',await q.locator('#stage h1').textContent()===await p.locator('#stage h1').textContent()&&!await q.locator('body').innerText().then(s=>s.includes(r.fields['manager-cue'])||s.includes('Москва, тестовый адрес для маршрута')));
    if(name==='mixed'&&['T02.1','T01.1','U06'].includes(id))await p.screenshot({path:`${out}/${live?'public':'candidate'}-${id}.png`,fullPage:true});
   }
   check(name+' merges to personal check once',visited.filter(x=>x.name===name&&x.id==='U06').length===1);
   await p.locator('#next').click();await scene(p,'U07');check(name+' exits to infrastructure',true);
  }
  // Restore mixed choices and jump through the actual stage menu to the personal check.
  await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');await select(p,0);await select(p,1);await select(p,2);
  await p.locator('#scene-menu>summary').click();await p.locator('#stage-outline [data-stage-scene="U06"]').click();await scene(p,'U06');
  await select(p,2);await select(p,1);check('School and work choices both selected',await pressed(p,2)&&await pressed(p,1));
  await p.locator('#all-needs').click();check('Main needs contains both modes and morning tasks',await p.locator('#needs-travel-modes input[value=auto]').isChecked()&&await p.locator('#needs-travel-modes input[value=mt]').isChecked()&&await p.locator('[data-choice-scene=U06] input[value="1"]').isChecked()&&await p.locator('[data-choice-scene=U06] input[value="2"]').isChecked());await p.locator('#needs-close').click();
  check('Known family and destination preserved',await p.locator('#lead-children').inputValue()==='yes'&&await p.locator('#lead-place').inputValue()==='Москва, тестовый адрес для маршрута');
  check('Planner available with user address',await p.locator('#route-planner').isVisible()&&await p.locator('#route-custom').inputValue()==='Москва, тестовый адрес для маршрута');
  await p.locator('#route-travel').selectOption('mt');const popupPromise=c.waitForEvent('page');await p.locator('#route-open').click();const popup=await popupPromise;await popup.waitForLoadState('domcontentloaded');const mapUrl=new URL(popup.url());check('Yandex URL contains selected mode and destination',mapUrl.hostname==='yandex.ru'&&mapUrl.searchParams.get('rtt')==='mt'&&mapUrl.searchParams.get('rtext').includes('тестовый адрес'));await popup.close();
  check('Exact metro map link retained',await p.locator('#metro-map').getAttribute('href')==='https://yandex.ru/metro/moscow');
  await scene(q,'U06');await p.locator('#share-catalog').click();await q.locator('#catalog-live').waitFor({state:'visible'});await q.waitForFunction(()=>document.querySelector('#catalog-frame').width===640);check('Synthetic map frame reaches both displays',await p.locator('#catalog-live').isVisible()&&await q.locator('#catalog-live h1').innerText()==='Маршрут на карте');
  await p.locator('#stop-catalog-preview').click();await q.locator('#catalog-live').waitFor({state:'hidden'});check('Stopping map restores U06 with needs intact',await p.locator('#stage [data-scene=U06]').isVisible()&&await q.locator('#stage [data-scene=U06]').isVisible()&&await pressed(p,1)&&await pressed(p,2));
  await q.screenshot({path:`${out}/${live?'public':'candidate'}-client.png`,fullPage:true});
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');check('Both transport choices survive reload',await pressed(p,1)&&await pressed(p,2));await p.locator('#scene-menu>summary').click();await p.locator('#stage-outline [data-stage-scene="U06"]').click();await scene(p,'U06');check('Morning tasks and destination survive reload',await pressed(p,1)&&await pressed(p,2)&&await p.locator('#lead-place').inputValue()==='Москва, тестовый адрес для маршрута');
  check('No runtime exceptions',!errors.length);console.log(JSON.stringify({live,passed:checks.length}));
 }catch(e){errors.push(e.message);if(p){await p.screenshot({path:`${out}/last-failed.png`,fullPage:true});fs.writeFileSync(`${out}/last-failed-state.json`,JSON.stringify(await p.evaluate(()=>({scene:document.querySelector('#stage [data-scene]')?.dataset.scene,needs:document.querySelector('#needs-card')?.innerText,preview:document.querySelector('#next-slide-preview')?.textContent,planner:document.querySelector('#route-planner')?.innerText})),null,2));}throw e;}finally{fs.writeFileSync(`${out}/${live?'public':'candidate'}-checks.json`,JSON.stringify({live,checks,errors,syntheticDisplayCapture:true,syntheticMapDestination:true},null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
