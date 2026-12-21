const {chromium}=require('playwright'),fs=require('fs');
const out='outputs/merged-infrastructure-2026-12-16',doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8')),change=JSON.parse(fs.readFileSync(out+'/change.json','utf8'));
const live=!!process.env.INFRA_PUBLIC,flowOnly=!!process.env.INFRA_FLOW_ONLY,url=live?'https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.4':'http://127.0.0.1:1315/?demo=1&workspace=final';
(async()=>{
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),checks=[],errors=[];
 const check=(name,ok)=>{checks.push({name,ok});console.log(name,ok);if(!ok)throw Error(name);};
 const c=await b.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(12000);
 if(!live){await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://raw.githubusercontent.com/**/media/**',r=>{const file=r.request().url().slice(r.request().url().indexOf('media/'));return fs.existsSync(file)?r.fulfill({body:fs.readFileSync(file),contentType:file.endsWith('.svg')?'image/svg+xml':'image/webp'}):r.continue();});}
 let p=await c.newPage(),q;p.on('pageerror',e=>errors.push(e.message));
 const scene=(page,id)=>page.waitForSelector(`#stage [data-scene="${id}"]`);
 const loaded=page=>page.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));
 const root=async()=>{await p.locator('#chapters [data-story-stage="5"]').click();await scene(p,'U07');};
 const select=n=>p.locator(`#authored-answers [data-answer="${n}"]`).click();
 const selected=async()=>p.locator('#authored-answers [data-answer]:not([data-answer="0"])[aria-pressed=true]').evaluateAll(xs=>xs.map(x=>Number(x.dataset.answer)));
 const chains=[11,8,7,8].map((count,i)=>{const ids=Array.from({length:count},(_,n)=>`E0${i+1}.${n+1}`);if(!i){ids.splice(ids.indexOf('E01.4'),0,change.mariaCustom[0]);ids.splice(ids.indexOf('E01.7'),0,change.mariaCustom[1]);}return[change.intros[i],...ids.filter(x=>!change.skipped.includes(x))];});
 async function assertFrame(id){
   await scene(p,id);await loaded(p);await scene(q,id);await loaded(q);
   const r=Object.entries(change.records).find(([k])=>k.startsWith('[')&&JSON.parse(k)[1]===id&&JSON.parse(k)[4]===0)?.[1];
   if(r){check(id+' keeps authored title',(await p.locator('#stage h1').textContent()).trim()===r.fields.title.trim());
    const actual=await p.locator('#stage .scene-frame img').getAttribute('src'),expected=r.images?.hero?.src;
    if(expected)check(id+' keeps source image',actual.endsWith(expected));
    if(r.captions?.length)check(id+' keeps all source labels',JSON.stringify((await p.locator('#stage .frame-note>span').allTextContents()).sort())===JSON.stringify(r.captions.map(x=>x.text).sort()));
    if(r.objects?.length)check(id+' keeps arrows',await p.locator('#stage .annotation-layer [data-object]').count()===r.objects.length);
   }
   const media=async page=>(await page.locator('#stage .scene-frame img').getAttribute('src')).split('media/').pop();
   check(id+' matches scaled client canvas',(await p.locator('#stage h1').textContent())===(await q.locator('#stage h1').textContent())&&await media(p)===await media(q));
   check(id+' does not expose working markers',!await p.locator('#stage').innerText().then(t=>/УДАЛИТЬ|undefined|Новый слайд/.test(t)));
 }
 try{
  await p.goto(url);await p.waitForSelector('#editor-entry:not([disabled])');await root();await loaded(p);
  check('Four authored priorities',await p.locator('#authored-answers [data-answer]:not([data-answer="0"])').count()===4);
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'U07');
  for(const i of live||flowOnly?[]:[0,1,2,3]){
   await root();await select(0);await select(i+1);await loaded(p);check('Selection retains the authored entry '+(i+1),await p.locator('#stage h1').textContent()==='Жить рядом с тем, что важно');await p.locator('#next').click();
   for(const id of chains[i]){await assertFrame(id);if(id===chains[i][0]||change.mariaCustom.includes(id)||id==='E01.1'){await p.screenshot({path:`${out}/${live?'public':'candidate'}-${id.replace(/[^a-zA-Z0-9.-]/g,'')}-manager.png`,fullPage:true});}await p.locator('#next').click();}
   await assertFrame('U07R');check('Single path '+(i+1)+' has one common conclusion',true);await p.locator('#next').click();await scene(p,'B06');
  }
  // Every nonempty subset exercises the actual multi-story queue and the summary boundary.
  for(const mask of live?[15]:flowOnly?[]:Array.from({length:15},(_,i)=>i+1)){
   await root();await select(0);const picks=[];for(let i=0;i<4;i++)if(mask&(1<<i)){picks.push(i+1);await select(i+1);}
   check('Selected subset '+mask,JSON.stringify(await selected())===JSON.stringify(picks));await p.locator('#next').click();
   for(const n of picks)for(const id of chains[n-1]){if(live)await assertFrame(id);else await scene(p,id);await p.locator('#next').click();}
   await scene(p,'U07R');await p.locator('#next').click();await scene(p,'B06');check('Subset '+mask+' runs all selected paths then one summary',true);
  }
  // Confirm needs in the real fourth-stage closing slide, then enter stage five.
  // A new meeting, not an explicit clear: an explicit [] must continue to override inference.
  await p.close();await q.close();p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(url);await p.waitForSelector('#editor-entry:not([disabled])');q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
  await p.locator('#chapters [data-story-stage="4"]').click();await scene(p,'U05');await p.locator('#scene-menu>summary').click();await p.locator('#stage-outline [data-stage-scene="C-183f44b0-a1ad-4bcd-b049-608e721403da"]').click();await scene(p,'C-183f44b0-a1ad-4bcd-b049-608e721403da');
  for(const n of[1,2,3,4])await select(n);await p.locator('#next').click();await scene(p,'U07');check('Prior confirmed topics select all four correct priorities',JSON.stringify(await selected())==='[1,2,3,4]');
  await p.locator('#all-needs').click();check('Topics remain in the main needs form',await Promise.all(['school','daycare','shops','sport','health'].map(t=>p.locator(`#needs-dialog input[name=topics][value="${t}"]`).isChecked())).then(x=>x.every(Boolean)));await p.locator('#needs-close').click();
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await root();check('Inferred priorities persist across reload',JSON.stringify(await selected())==='[1,2,3,4]');
  await select(0);check('Explicit clear suppresses inference',JSON.stringify(await selected())==='[]');await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await root();check('Explicit clear survives reload',JSON.stringify(await selected())==='[]');
  await select(1);await select(3);await p.locator('#all-needs').click();check('Selected stories are recorded in the main needs dialog',await p.locator('[data-choice-scene="U07"] input:checked').count()===2);await p.locator('#needs-close').click();await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await root();check('Manual multiple selection survives reload',JSON.stringify(await selected())==='[1,3]');
  await p.locator('#scene-menu>summary').click();check('Graph contains all introductions and completed custom slides',await Promise.all([...change.intros,...change.mariaCustom].map(id=>p.locator(`#stage-outline [data-stage-scene="${id}"]`).count())).then(xs=>xs.every(n=>n===1)));await p.locator('#scene-menu>summary').click();
  await loaded(q);check('Client has no private sales controls',await q.locator('#needs-dialog,#authored-answers,#cue-proof,#all-needs').count()===0);check('No runtime exceptions',errors.length===0);
  await p.screenshot({path:`${out}/${live?'public':'candidate'}-entry-manager.png`,fullPage:true});await q.screenshot({path:`${out}/${live?'public':'candidate'}-entry-client.png`,fullPage:true});
 }catch(e){errors.push(e.message);for(const [label,page]of[['manager',p],['client',q]])if(page){console.log(label,page.url(),await page.locator('#stage img').evaluateAll(xs=>xs.map(x=>({src:x.src,complete:x.complete,width:x.naturalWidth}))));await page.screenshot({path:`${out}/${live?'public':'candidate'}-failed-${label}.png`,fullPage:true});}throw e;}
 finally{fs.writeFileSync(`${out}/${live?'public':flowOnly?'candidate-meeting':'candidate'}-checks.json`,JSON.stringify({live,flowOnly,checks,errors},null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
