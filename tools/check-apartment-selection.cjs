/* Private selection, source preservation and reversible finishing visibility. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/apartment-selection-2026-12-21',live=process.env.APARTMENT_LIVE==='1',prefix=live?'public':'local',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/',doc=JSON.parse(fs.readFileSync(out+'/candidate.json')),checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok:!!ok});console.log(name,!!ok);if(!ok)throw Error(name)};
 const browser=await chromium.launch(require('../tests/browser-options.cjs')());let p;
 const context=async(d)=>{const c=await browser.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(15000);if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:d}));return c;};
 try{
  const c=await context(doc);p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');await q.waitForSelector('#stage [data-scene="'+id+'"]');};
  const scene=()=>p.locator('#stage [data-scene]').getAttribute('data-scene');
  check('Final has nine visible stages',await p.locator('#chapters>li:not([hidden])').count()===9);
  await open('B09');check('Selection panel is visible on stage nine',await p.locator('#apartment-story-fields').isVisible());
  await p.locator('#apartment-story-children').selectOption('');await p.locator('#apartment-story-rooms').selectOption('1');
  check('Unknown children remain unknown without guessing a branch',await p.locator('#lead-children').inputValue()===''&&await p.locator('#apartment-story-fields').getAttribute('data-variant')==='');
  const variants=new Set();for(const rooms of ['0','1','2','3'])for(const child of ['yes','no']){
   await p.locator('#apartment-story-rooms').selectOption(rooms);await p.locator('#apartment-story-children').selectOption(child);
   const expected=rooms==='0'?'studio':rooms+'-'+(child==='yes'?'family':'solo');variants.add(expected);
   check('Classification '+rooms+'/'+child,await p.locator('#apartment-story-fields').getAttribute('data-variant')===expected&&await p.locator('#room-count').inputValue()===rooms&&await p.locator('#children').inputValue()===child);
   check('Choice stays on original slide '+rooms+'/'+child,await scene()==='B09'&&await q.locator('#stage [data-scene]').getAttribute('data-scene')==='B09');
  }
  check('Exactly seven classifications',variants.size===7);
  await p.locator('#all-needs').click();check('Large needs menu shares the same answers',await p.locator('#needs-rooms').inputValue()==='3'&&await p.locator('#needs-children').inputValue()==='no');await p.locator('#needs-close').click();
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await open('B09');
  check('Reload preserves rooms and children in private meeting',await p.locator('#apartment-story-rooms').inputValue()==='3'&&await p.locator('#apartment-story-children').inputValue()==='no');
  await p.locator('#all-needs').click();await p.locator('#needs-reset').click();await p.locator('#needs-form button[type=submit]').click();
  check('Clearing all needs clears both selection fields',await p.locator('#apartment-story-rooms').inputValue()===''&&await p.locator('#apartment-story-children').inputValue()===''&&await p.locator('#apartment-story-fields').getAttribute('data-variant')==='');
  await p.locator('#apartment-story-children').selectOption('yes');await p.locator('#apartment-story-rooms').selectOption('0');
  check('Universal studio preserves the children answer',await p.locator('#lead-children').inputValue()==='yes'&&await p.locator('#apartment-story-fields').getAttribute('data-variant')==='studio');
  await p.screenshot({path:out+'/'+prefix+'-selection.jpg',type:'jpeg',quality:80});
  check('Client never sees private selection controls',await q.locator('#apartment-story-fields,#apartment-story-rooms,#apartment-story-children').count()===0);
  for(let n=1;n<=9;n++){await p.locator('#chapters button[data-story-stage="'+n+'"]').click();check('Stage '+n+' remains available',await p.locator('#chapters button[data-story-stage="'+n+'"]').getAttribute('aria-current')==='step');}
  await open('U20');check('No finishing Next at final selection',await p.locator('#next').isHidden()&&await p.locator('#next-slide-preview').innerText().then(x=>x.includes('согласуйте')));
  await p.evaluate(()=>PresenterSlideController.open('U12'));check('Direct open cannot enter hidden finishing',await scene()==='U20');
  await open('B09');await p.setViewportSize({width:900,height:900});check('Selection controls fit the manager pane',await p.locator('#apartment-story-fields').evaluate(n=>[...n.querySelectorAll('select')].every(x=>x.getBoundingClientRect().right<=n.getBoundingClientRect().right+1)));
  await c.close();
  for(const workspace of ['evgeniiz','nikitas','marial','zhanna']){
   const d=workspace==='evgeniiz'?doc:JSON.parse(fs.readFileSync('workspaces/'+workspace+'/presentation-edits.json')),cx=await context(d),page=await cx.newPage();page.on('pageerror',e=>errors.push(e.message));await page.goto(base+'?demo=1&workspace='+workspace);await page.waitForSelector('#editor-entry:not([disabled])');
   check(workspace+' correct stage visibility',await page.locator('#chapters>li:not([hidden])').count()===(workspace==='evgeniiz'?9:10));
   await page.evaluate(()=>PresenterSlideController.open('B09'));await page.waitForSelector('#stage [data-scene=B09]');check(workspace+' selection opt-in',await page.locator('#apartment-story-fields').isVisible()===(workspace==='evgeniiz'));
   if(workspace!=='evgeniiz'){await page.evaluate(()=>PresenterSlideController.open('U12'));await page.waitForSelector('#stage [data-scene=U12]');check(workspace+' finishing remains available',true);}
   await cx.close();
  }
  check('No browser exceptions',errors.length===0);
 }catch(e){errors.push(e.stack||String(e));if(p&&!p.isClosed())await p.screenshot({path:out+'/'+prefix+'-failure.jpg',type:'jpeg',quality:80});}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));await browser.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1;}
})();
