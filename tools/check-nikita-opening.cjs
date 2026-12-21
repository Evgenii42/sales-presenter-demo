const {chromium}=require('playwright');
const fs=require('fs');
(async()=>{
  const out='outputs/nikita-opening-2026-12-15';
  const change=JSON.parse(fs.readFileSync(out+'/change.json','utf8'));
  const doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8'));
  const live=!!process.env.START_PUBLIC, checks=[], errors=[];
  const target='https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.2';
  const b=await chromium.launch(require('../tests/browser-options.cjs')());
  const c=await b.newContext({viewport:{width:1600,height:1100}});
  const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
  if(!live){
    await c.route(u=>u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'),r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
    for(const asset of change.assets)await c.route(u=>u.pathname.endsWith('/'+asset.path),r=>r.fulfill({body:fs.readFileSync(asset.path),contentType:'image/webp'}));
  }
  try{
    const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));
    await p.goto(target);await p.waitForSelector('#editor-entry:not([disabled])');
    await p.waitForFunction(()=>document.querySelectorAll('#stage .company-evidence img').length===4&&[...document.querySelectorAll('#stage .company-evidence img')].every(i=>i.complete&&i.naturalWidth>0));
    for(const[id,field]of[['#stage h1','title'],['#cue','manager-cue'],['#cue-action','manager-cue-action'],['#cue-proof','manager-cue-proof']])check('Exact Nikita text '+field,await p.locator(id).textContent()===change.after.fields[field]);
    const imageSources=page=>page.locator('#stage .company-evidence img').evaluateAll(imgs=>imgs.map(i=>i.src));
    const exactPhotos=srcs=>srcs.length===4&&change.assets.every((a,i)=>srcs[i].includes(a.path));
    check('Four exact Nikita photos',exactPhotos(await imageSources(p)));
    check('No old photo pills',await p.locator('#stage .company-evidence figcaption').allTextContents().then(xs=>xs.every(x=>!x.trim())));
    const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));
    await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
    await q.waitForSelector('#stage [data-scene=P01]');
    await q.waitForFunction(()=>document.querySelectorAll('#stage .company-evidence img').length===4&&[...document.querySelectorAll('#stage .company-evidence img')].every(i=>i.complete&&i.naturalWidth>0));
    check('Same client and manager opening title',await q.locator('#stage h1').innerText()===await p.locator('#stage h1').innerText());
    check('Client loads exact four photos',exactPhotos(await imageSources(q)));
    check('Manager speech stays private',!await q.locator('body').innerText().then(x=>x.includes('Очень приятно познакомиться')));
    check('No runtime exceptions',!errors.length);
    for(const[name,page]of[['manager',p],['client',q]])await page.screenshot({path:`${out}/${live?'public':'candidate'}-${name}.png`,fullPage:true});
    console.log(JSON.stringify({live,checks,errors}));
  }finally{
    fs.writeFileSync(`${out}/${live?'public':'candidate'}-checks.json`,JSON.stringify({live,checks,errors},null,2));
    await b.close();
  }
})().catch(e=>{console.error(e);process.exit(1)});
