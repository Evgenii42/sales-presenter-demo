const{chromium}=require('playwright'),fs=require('fs');
(async()=>{const out='outputs/route-intros-2026-12-16',a=JSON.parse(fs.readFileSync(out+'/change.json','utf8')),doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8')),live=!!process.env.INTROS_PUBLIC,checks=[],errors=[],b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}}),url='https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.2';
 const check=(name,ok)=>{checks.push({name,ok});console.log(name,ok);if(!ok)throw Error(name);};
 if(!live){await c.route(u=>u.origin===new URL(url).origin&&u.pathname.endsWith('/presentation-edits.json'),r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));for(const asset of a.assets)await c.route(u=>u.pathname.endsWith('/'+asset.path),r=>r.fulfill({body:fs.readFileSync(asset.path),contentType:'image/webp'}));}
 const scene=(p,id)=>p.waitForSelector(`#stage [data-scene="${id}"]`);let p,q;
 try{p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(url);await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'U05');
  const auto=[a.ids.auto,...Array.from({length:6},(_,i)=>'T02.'+(i+1))],mt=[a.ids.mt,...Array.from({length:3},(_,i)=>'T01.'+(i+1))];
  const visited=[];
  for(const[name,slots,steps]of[['auto',[2],auto],['transit',[1],mt],['mixed',[1,2],[...mt,...auto]],['walking',[3],[]]]){
   await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');await p.locator('#authored-answers [data-answer="0"]').click();for(const n of slots)await p.locator(`#authored-answers [data-answer="${n}"]`).click();
   if(name==='auto')check('Both additional slides present in stage graph',await p.locator(`#stage-outline [data-stage-scene="${a.ids.auto}"]`).count()===1&&await p.locator(`#stage-outline [data-stage-scene="${a.ids.mt}"]`).count()===1);
   for(const id of [...steps,'U06']){
    await p.locator('#next').click();await scene(p,id);await scene(q,id);visited.push({name,id});
    if(Object.values(a.ids).includes(id)){
     const source=Object.entries(a.changes).find(([k])=>k.startsWith('[')&&JSON.parse(k)[1]===id)[1].after;
     await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));await q.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));
     check(name+' '+id+' exact intro text',await p.locator('#stage h1').textContent()===source.fields.title&&await p.locator('#stage .company-intro').textContent()===source.fields.intro&&await p.locator('#stage [data-scene-context]').textContent()===source.fields.context&&await p.locator('#cue').textContent()===source.fields['manager-cue']);
     check(name+' '+id+' original photo and private manager notes',await q.locator('#stage .scene-frame img').getAttribute('src').then(s=>s.includes(source.images.hero.src))&&!await q.locator('body').innerText().then(s=>s.includes(source.fields['manager-cue-proof'])));
     if(name!=='mixed')for(const[role,page]of[['manager',p],['client',q]])await page.screenshot({path:`${out}/${live?'public':'candidate'}-${name}-${role}.png`,fullPage:true});
    }
   }
   check(name+' exact expanded sequence and one merge',JSON.stringify(visited.filter(x=>x.name===name).map(x=>x.id))===JSON.stringify([...steps,'U06']));await p.locator('#next').click();await scene(p,'U07');check(name+' reaches infrastructure',true);
  }
  await p.locator('#back').click();await scene(p,'U06');check('Back from infrastructure returns to common route check',true);
  await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');await p.locator('#authored-answers [data-answer="0"]').click();await p.locator('#authored-answers [data-answer="1"]').click();await p.locator('#authored-answers [data-answer="2"]').click();await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');check('Mixed selection survives reload',await p.locator('#authored-answers [data-answer="1"]').getAttribute('aria-pressed')==='true'&&await p.locator('#authored-answers [data-answer="2"]').getAttribute('aria-pressed')==='true');await p.locator('#next').click();await scene(p,a.ids.mt);check('Reload keeps new intro as branch entry',true);check('No runtime exceptions',!errors.length);console.log(JSON.stringify({live,passed:checks.length}));
 }catch(e){errors.push(e.message);if(p)await p.screenshot({path:out+'/last-failed.png',fullPage:true});throw e;}finally{fs.writeFileSync(`${out}/${live?'public':'candidate'}-checks.json`,JSON.stringify({live,checks,errors},null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
