const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const out='outputs/merged-project-overview-2026-12-15',audit=JSON.parse(fs.readFileSync(out+'/change.json','utf8')),doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8')),live=!!process.env.OVERVIEW_PUBLIC,checks=[],errors=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}}),target='https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.2';
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 if(!live)await c.route(u=>u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'),r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 const loaded=async p=>p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));
 const imageSources=p=>p.locator('#stage .scene-frame img').evaluateAll(xs=>xs.map(x=>x.src));
 const sameRequest=async p=>await p.locator('#lead-purpose').inputValue()==='self'&&await p.locator('#lead-children').inputValue()==='yes'&&await p.locator('#lead-detail').inputValue()==='Нужна кладовая';
 const firstVisuals=async p=>await p.locator('#stage .slide-meta-facts li').count()===4&&await p.locator('#stage .annotation-layer [data-object]').count()===4&&await p.locator('#stage .frame-note>span').count()===4;
 try{
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(target);await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="3"]').click();await p.waitForSelector('#stage [data-scene=U01]');
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene=U01]');
  check('Empty request retains needs launcher',await p.locator('#all-needs').isVisible()&&await p.locator('#authored-needs').isHidden());
  await p.locator('#all-needs').click();await p.locator('#needs-purpose').selectOption('self');await p.locator('#needs-children').selectOption('yes');await p.locator('#needs-detail').fill('Нужна кладовая');await p.locator('#needs-dialog button[type=submit]').click();
  check('Optional answer can be recorded in existing needs dialog',await sameRequest(p));
  for(const[id,change]of Object.entries(audit.changes)){
   await p.waitForSelector(`#stage [data-scene=${id}]`);await loaded(p);await q.waitForSelector(`#stage [data-scene=${id}]`);await loaded(q);
   for(const[selector,field]of[['#stage h1','title'],['#stage .company-intro','intro'],['#stage [data-scene-context]','context'],['#cue','manager-cue'],['#cue-action','manager-cue-action'],['#cue-proof','manager-cue-proof']])check(id+' exact '+field,await p.locator(selector).textContent()===change.after.fields[field]);
   check(id+' client matches preview',await q.locator('#stage h1').textContent()===change.after.fields.title&&await q.locator('#stage .company-intro').textContent()===change.after.fields.intro&&await q.locator('#stage [data-scene-context]').textContent()===change.after.fields.context);
   check(id+' manager guidance stays private',!await q.locator('body').innerText().then(text=>text.includes(change.after.fields['manager-cue'])||text.includes(change.after.fields['manager-cue-action'])||text.includes(change.after.fields['manager-cue-proof'])));
   check(id+' no forced questionnaire',await p.locator('#authored-needs').isHidden());
   check(id+' saved family and condition persist',await sameRequest(p)&&await p.locator('#known-needs').innerText().then(s=>s.includes('С детьми')));
   const expected=change.after.images?.hero?.src||JSON.parse(change.key)[5];
   check(id+' original photo loads in both views',(await imageSources(p)).some(s=>s.includes(expected))&&(await imageSources(q)).some(s=>s.includes(expected)));
   const captions=change.after.captions?.map(x=>x.text)||change.baseScene.captions;
   check(id+' original captions retained',JSON.stringify(await p.locator('#stage .frame-note>span').allTextContents())===JSON.stringify(captions));
   if(id==='U01')check('Four icons, arrows and positioned pills in both views',await firstVisuals(p)&&await firstVisuals(q));
   for(const[name,page]of[['manager',p],['client',q]])await page.screenshot({path:`${out}/${live?'public':'candidate'}-${name}-${id}.png`,fullPage:true});
   await p.locator('#next').click();
  }
  await p.waitForSelector('#stage [data-scene=U05]');check('Block merges into routes with request intact',await sameRequest(p));
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');check('Request survives reload',await sameRequest(p));await p.locator('#all-needs').click();check('Saved answers reappear in main needs dialog',await p.locator('#needs-purpose').inputValue()==='self'&&await p.locator('#needs-children').inputValue()==='yes'&&await p.locator('#needs-detail').inputValue()==='Нужна кладовая');await p.locator('#needs-close').click();
  check('No runtime exceptions',!errors.length);console.log(JSON.stringify({live,count:checks.length,checks,errors}));
 }catch(e){errors.push(e.message);throw e;}finally{fs.writeFileSync(`${out}/${live?'public':'candidate'}-checks.json`,JSON.stringify({live,checks,errors},null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
