/* Authored welcome entry, persistent private needs and exactly one matching movie. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/selection-welcome-2026-12-21',live=process.env.WELCOME_LIVE==='1',workspace=process.env.WELCOME_WORKSPACE||'',prefix=(workspace?'author-':'')+(live?'public':'local'),base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/',doc=JSON.parse(fs.readFileSync(process.env.WELCOME_CANDIDATE||out+'/candidate.json')),plan=JSON.parse(fs.readFileSync(out+'/plan.json')),checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok:!!ok});console.log(name,!!ok);if(!ok)throw Error(name)};
 const b=await chromium.launch(require('../tests/browser-options.cjs')());let p;
 const context=async(d,fixture=!live)=>{const c=await b.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(25000);if(fixture){await c.route('**/presentation-edits.json*',r=>r.fulfill({json:d}));await c.route('https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/**/media/**',r=>{
  const name='media/'+decodeURIComponent(new URL(r.request().url()).pathname.split('/media/')[1]);if(!fs.existsSync(name))return r.continue();const data=fs.readFileSync(name),range=/bytes=(\d+)-(\d*)/.exec(r.request().headers().range||''),start=range?+range[1]:0,end=range?.[2]?Math.min(+range[2],data.length-1):data.length-1;
  return r.fulfill({status:range?206:200,body:data.subarray(start,end+1),headers:{'Content-Type':name.endsWith('webm')?'video/webm':'image/webp','Access-Control-Allow-Origin':'*','Accept-Ranges':'bytes','Content-Length':String(end-start+1),...(range?{'Content-Range':`bytes ${start}-${end}/${data.length}`}:{})}});
 })}return c;};
 try{
  const c=await context(doc);p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1'+(workspace?'&workspace='+workspace:''));await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);
  const scene=()=>p.locator('#stage [data-scene]').getAttribute('data-scene');
  const wait=async id=>{for(const page of[p,q])await page.waitForSelector('#stage [data-scene="'+id+'"]');};
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);await wait(id);};
  const choose=async(rooms,kids)=>{await p.locator('#apartment-story-children').selectOption(kids);await p.locator('#apartment-story-rooms').selectOption(rooms);};
  await p.locator('#chapters button[data-story-stage="9"]').click();await wait(plan.welcome);
  check('Stage nine starts with new independent welcome',await p.locator('#stage h1').innerText()==='Планировки под ваш образ жизни');
  check('Original genplan remains in stage nine',await p.evaluate(()=>PresenterSlideController.navigation().slides.some(s=>s.id==='B09')));
  check('Client does not expose private apartment selectors',await q.locator('#apartment-story-rooms,#apartment-story-children').count()===0);
  check('Only nine visible stages in final',await p.locator('#chapters>li:not([hidden])').count()===9);
  await choose('','');await p.locator('#next').click();check('Missing room count stays on welcome and focuses selector',await scene()===plan.welcome&&await p.locator('#apartment-story-rooms').evaluate(n=>n===document.activeElement));
  const variants=new Set();for(const rooms of['0','1','2','3'])for(const kids of['yes','no']){
   await choose(rooms,kids);const expected=rooms==='0'?'studio':rooms==='1'?'1':rooms+'-'+(kids==='yes'?'family':'solo');variants.add(expected);
   check('Variant '+rooms+'/'+kids,await p.locator('#apartment-story-fields').getAttribute('data-variant')===expected&&await p.locator('#children').inputValue()===kids&&await p.locator('#room-count').inputValue()===rooms);
   check('Changing '+rooms+'/'+kids+' does not navigate',await scene()===plan.welcome&&await q.locator('#stage [data-scene]').getAttribute('data-scene')===plan.welcome);
  }
  check('Exactly six variants',variants.size===6);
  for(const rooms of['2','3']){await choose(rooms,'');await p.locator('#next').click();check('Unknown children for '+rooms+' do not guess a movie',await scene()===plan.welcome&&await p.locator('#apartment-story-fields').getAttribute('data-variant')===''&&await p.locator('#apartment-story-children').evaluate(n=>n===document.activeElement));}
  await choose('1','yes');await p.locator('#all-needs').click();check('Large needs menu shares the same answers',await p.locator('#needs-rooms').inputValue()==='1'&&await p.locator('#needs-children').inputValue()==='yes');await p.locator('#needs-close').click();
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await open(plan.welcome);check('Private answers survive reload',await p.locator('#apartment-story-rooms').inputValue()==='1'&&await p.locator('#apartment-story-children').inputValue()==='yes');
  for(const kids of['','yes','no']){
   await choose('1',kids);await p.locator('#next').click();await wait(plan.film);
   check('Universal one-room film plays for children '+(kids||'unknown'),await p.locator('#stage video').getAttribute('data-editor-media-src')===plan.video);
   check('Film next leads to existing plan B09',await p.evaluate(()=>PresenterSlideController.navigation().next.id)==='B09');
   await p.locator('#back').click();await wait(plan.welcome);check('Back returns to welcome and retains children '+(kids||'unknown'),await p.locator('#apartment-story-children').inputValue()===kids);
  }
  await choose('1','yes');await p.locator('#next').click();await wait(plan.film);
  for(const page of[p,q])await page.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&v.readyState>=3&&v.duration===36&&!v.paused&&v.currentTime>.1});
  check('Autostart and duration are correct in both windows',true);
  await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video')?.paused);
  check('Nine exact source chapters present',await p.locator('[data-media-chapter]').count()===9);
  await p.locator('[data-media-chapter="15.64"]').click();await q.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&v.paused&&!v.seeking&&Math.abs(v.currentTime-15.64)<.2});
  check('Fractional chapter seek synchronizes both windows',true);
  check('Client video is clean of native controls and private timeline',await q.locator('#media-controls,[data-media-chapter]').count()===0&&await q.locator('#stage video').evaluate(v=>!v.controls));
  await p.screenshot({path:out+'/'+prefix+'-film.jpg',type:'jpeg',quality:85});
  await p.locator('#next').click();await wait('B09');check('Film returns to original genplan',true);await p.locator('#back').click();await wait(plan.film);check('Back from genplan returns to selected movie',true);
  for(const [rooms,kids]of[['0','yes'],['2','yes'],['2','no'],['3','yes'],['3','no']]){
   await open(plan.welcome);await choose(rooms,kids);check('Unpublished '+rooms+'/'+kids+' does not add one-room to its sequence',!await p.evaluate(film=>PresenterSlideController.navigation().slides.some(s=>s.id===film),plan.film));
   await p.locator('#next').click();await wait('B09');check('No placeholder film for '+rooms+'/'+kids,true);
  }
  await open(plan.welcome);await choose('0','yes');check('Universal studio preserves saved children',await p.locator('#lead-children').inputValue()==='yes');
  await p.screenshot({path:out+'/'+prefix+'-welcome.jpg',type:'jpeg',quality:85});
  const last8=await p.evaluate(()=>brandManagerContent.navigation.find(s=>s.number===8).scenes.at(-1));await open(last8);await p.locator('#next').click();await wait(plan.welcome);check('End of stage eight enters new welcome',true);
  await p.locator('#all-needs').click();await p.locator('#needs-reset').click();await p.locator('#needs-form button[type=submit]').click();check('Clear needs clears both room and child answers',await p.locator('#apartment-story-rooms').inputValue()===''&&await p.locator('#apartment-story-children').inputValue()==='');
  await p.setViewportSize({width:900,height:900});check('Private controls fit narrow manager column',await p.locator('#apartment-story-fields').evaluate(n=>[...n.querySelectorAll('select')].every(x=>x.getBoundingClientRect().right<=n.getBoundingClientRect().right+1)));
  await c.close();
  if(!live){
   for(const action of['hidden','deleted']){const d=structuredClone(doc);if(action==='hidden')d.layout['hidden-slides']=[...(d.layout['hidden-slides']||[]),plan.welcome];else{delete d.scenes['$slide:'+plan.welcome];delete d.scenes[plan.frame]}
    const cx=await context(d),a=await cx.newPage();a.on('pageerror',e=>errors.push(e.message));await a.goto(base+'?demo=1');await a.waitForSelector('#editor-entry:not([disabled])');await a.locator('#chapters button[data-story-stage="9"]').click();await a.waitForSelector('#stage [data-scene=B09]');check(action+' welcome falls back to original B09',true);await cx.close();
   }
   for(const workspace of['evgeniiz','nikitas','marial','zhanna']){const d=JSON.parse(fs.readFileSync('workspaces/'+workspace+'/presentation-edits.json')),cx=await context(d),a=await cx.newPage();a.on('pageerror',e=>errors.push(e.message));await a.goto(base+'?demo=1&workspace='+workspace);await a.waitForSelector('#editor-entry:not([disabled])');await a.locator('#chapters button[data-story-stage="9"]').click();const expected=d.scenes['$slide:'+plan.welcome]?plan.welcome:'B09';await a.waitForSelector('#stage [data-scene="'+expected+'"]');check(workspace+' keeps its authored stage-nine entry',true);await cx.close()}
  }
  check('No browser exceptions',errors.length===0);
 }catch(e){errors.push(e.stack||String(e));if(p&&!p.isClosed())await p.screenshot({path:out+'/'+prefix+'-failure.jpg',type:'jpeg',quality:80});}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1;}
})();
