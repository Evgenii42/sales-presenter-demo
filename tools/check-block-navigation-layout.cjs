const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/private-branch-navigation-2026-12-19',checks=[],errors=[],b=await chromium.launch(require('../tests/browser-options.cjs')());
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 try{for(const workspace of ['final','evgeniiz','nikitas','marial','zhanna']){
  const doc=JSON.parse(fs.readFileSync(workspace==='final'?'presentation-edits.json':'workspaces/'+workspace+'/presentation-edits.json')),c=await b.newContext({viewport:{width:1711,height:1252}});await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:1315/?demo=1&workspace='+workspace);await p.waitForSelector('#editor-entry:not([disabled])');
  await p.evaluate(()=>{PresenterSlideController.open('B06');PresenterSlideController.selectChoice(0);for(const n of [1,2,3,4])PresenterSlideController.selectChoice(n);PresenterSlideController.open('S62.1')});
  await p.waitForFunction(()=>document.querySelector('#block-navigation [aria-current=step]')?.dataset.blockSlide==='S62.1');
  const box=await p.evaluate(()=>{const nav=document.getElementById('block-navigation').getBoundingClientRect(),stage=document.getElementById('stage').getBoundingClientRect();return {nav:nav.toJSON(),stage:stage.toJSON(),overflow:document.documentElement.scrollWidth>innerWidth}});
  check(workspace+' navigation is directly above the shared stage',box.nav.bottom<=box.stage.top+1&&box.stage.top-box.nav.bottom<20&&!box.overflow);
  check(workspace+' list shows the current slide and no next-stage item',await p.locator('#block-navigation [aria-current=step]').count()===1&&await p.locator('#block-navigation [data-block-slide="B07"]').count()===0);
  if(workspace==='evgeniiz'){
   const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene="S62.1"]');await q.waitForFunction(()=>document.querySelector('#stage video')?.currentTime>1);
   await p.screenshot({path:out+'/top-manager.png',fullPage:true});await q.screenshot({path:out+'/top-client.png',fullPage:true});check('Top strip does not enter client composition',await q.locator('#block-navigation,.block-navigation').count()===0);
   await p.setViewportSize({width:1280,height:800});await p.waitForTimeout(150);check('Compact desktop keeps image and navigation in pane',await p.evaluate(()=>{const n=document.getElementById('block-navigation').getBoundingClientRect(),s=document.getElementById('stage').getBoundingClientRect();return n.width>0&&s.height>180&&n.bottom<=s.top+1&&document.documentElement.scrollWidth<=innerWidth}));
   for(let n=1;n<=10;n++){await p.locator('#chapters [data-story-stage="'+n+'"]').evaluate(e=>e.click());await p.waitForFunction(n=>PresenterSlideController.stage()===n,n);check('Stage '+n+' exposes its own private itinerary',await p.locator('#block-navigation').isVisible()&&await p.evaluate(n=>PresenterSlideController.navigation()?.stage===n,n));}
  }
  await c.close();
 }check('No runtime exceptions',!errors.length)}finally{await b.close();fs.writeFileSync(out+'/layout-checks.json',JSON.stringify({checks,errors},null,2));console.log(JSON.stringify({passed:checks.length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
