const{chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const out='outputs/nikita-map-2026-12-15',change=JSON.parse(fs.readFileSync(out+'/change.json','utf8')),doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8')),live=!!process.env.MAP_PUBLIC,checks=[],errors=[];
 const target='https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.2',b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}});
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 if(!live){
  await c.route(u=>u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'),r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
  for(const asset of change.assets)await c.route(u=>u.pathname.endsWith('/'+asset.path),r=>r.fulfill({body:fs.readFileSync(asset.path),contentType:'image/webp'}));
 }
 try{
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(target);await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="2"]').click();await p.waitForSelector('#stage [data-scene=P02]');
  for(const[id,field]of[['#stage h1','title'],['#stage .company-intro','intro'],['#stage [data-scene-context]','context'],['#cue','manager-cue'],['#cue-action','manager-cue-action'],['#cue-proof','manager-cue-proof']])check('Exact Nikita '+field,await p.locator(id).textContent()===change.after.fields[field]);
  const imageCheck=async(page)=>{await page.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));return page.locator('#stage img').evaluateAll((imgs,path)=>imgs.some(i=>i.src.includes(path)),change.assets[0].path);};
  check('Nikita map image loads',await imageCheck(p));
  const captions=page=>page.locator('#stage .frame-note>span').allTextContents();
  check('Exact Nikita map captions',JSON.stringify(await captions(p))===JSON.stringify(change.after.captions.map(x=>x.text)));
  check('Map link retained',await p.locator('#open-company-map').isVisible()&&await p.locator('#open-company-map').getAttribute('href')==='https://samolet.ru/flats/?view_mode=map');
  check('Client demonstration control available',await p.locator('#share-catalog').isVisible());
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene=P02]');
  check('Same client image loads',await imageCheck(q));
  check('Same client title and captions',await q.locator('#stage h1').textContent()===change.after.fields.title&&JSON.stringify(await captions(q))===JSON.stringify(change.after.captions.map(x=>x.text)));
  check('Manager-only notes private',!await q.locator('body').innerText().then(s=>s.includes(change.after.fields['manager-cue'])||s.includes(change.after.fields['manager-cue-action'])));
  for(const[name,page]of[['manager',p],['client',q]])await page.screenshot({path:`${out}/${live?'public':'candidate'}-${name}.png`,fullPage:true});
  await p.locator('#chapters [data-story-stage="1"]').click();await p.waitForSelector('#stage [data-scene=P01]');
  const first=doc.scenes['["eko-bunino","P01","brand","",0,""]'];
  check('Latest first slide preserved',await p.locator('#stage h1').textContent()===first.fields.title);
  await p.locator('#chapters [data-story-stage="2"]').click();await p.waitForSelector('#stage [data-scene=P02]');
  check('Can return to map block',await p.locator('#stage h1').textContent()===change.after.fields.title);
  check('No runtime exceptions',!errors.length);console.log(JSON.stringify({live,checks,errors}));
 }finally{fs.writeFileSync(`${out}/${live?'public':'candidate'}-checks.json`,JSON.stringify({live,checks,errors},null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
