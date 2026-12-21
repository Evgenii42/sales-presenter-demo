/* Candidate uses an explicit document fixture; live never intercepts requests. All video is real. */
const fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
const out='outputs/infrastructure-films-2026-12-18',sha=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const live=!!process.env.INFRA_LIFE_LIVE,base=process.env.INFRA_LIFE_URL||(live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/'),prefix=live?'live':'candidate';
function normalized(value){return Array.isArray(value)?value:Object.entries(value||{}).map(([id,row])=>({id,...row}))}
(async()=>{
 if(!fs.existsSync(out+'/applied-life.json'))throw Error('Release not ready: root must create applied-life.json with revision,media and changedKeys');
 fs.mkdirSync(out,{recursive:true});const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),delta=JSON.parse(fs.readFileSync(out+'/applied-life.json')),before=JSON.parse(fs.readFileSync(out+'/before-life-apply.json'));
 const children=JSON.parse(fs.readFileSync('outputs/stage-five-transcript-2026-12-18/applied.json')).media;
 const own=normalized(delta.media).map(row=>({...row,seconds:row.seconds??row.duration,width:row.width??1536,height:row.height??746}));
 for(const [id,seconds]of [['E02.1',23],['E03.1',25]])if(!own.some(r=>r.id===id&&r.src&&r.sha256&&r.seconds===seconds))throw Error('Incomplete media contract for '+id);
 const all=[...own.filter(r=>['E02.1','E03.1'].includes(r.id)),...children.map(r=>({...r,width:1280,height:720}))];
 const checks=[],errors=[],check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 check('Document revision equals the applied release',doc.revision===delta.revision);
 check('Changed scene keys limited to the two new life-film targets',Array.isArray(delta.changedKeys)&&delta.changedKeys.length===2&&delta.changedKeys.every(k=>k.startsWith('[')&&['E02.1','E03.1'].includes(JSON.parse(k)[1])));
 check('All other presentation records remain exact',Object.keys(before.scenes).length===Object.keys(doc.scenes).length&&Object.entries(before.scenes).every(([k,v])=>delta.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(doc.scenes[k])));
 check('All graph edges and other layout values preserved',Object.entries(before.layout).every(([k,v])=>k==='skipped-slides'||JSON.stringify(v)===JSON.stringify(doc.layout[k])));
 const expectedSkipped=[...new Set([...before.layout['skipped-slides'],...(delta.skippedAdded||[])])];
 check('Only the declared13skip markers added',Array.isArray(delta.skippedAdded)&&delta.skippedAdded.length===13&&JSON.stringify(doc.layout['skipped-slides'])===JSON.stringify(expectedSkipped));
 for(const row of all)check('Local media bytes match recorded accepted source '+row.id,sha(fs.readFileSync(row.src))===row.sha256);
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(30000);let p,q;
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 const scene=(target,id)=>target.waitForSelector('#stage [data-scene="'+id+'"]');
 try{
  if(live){const r=await c.request.get(base+'presentation-edits.json?life='+Date.now());check('Live Pages serves the exact released revision',r.ok()&&(await r.json()).revision===delta.revision);for(const row of all){const v=await c.request.get(base+row.src);check('Live media bytes match accepted source '+row.id,v.ok()&&sha(await v.body())===row.sha256)}}
  p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  check('Actual document validator accepts final connected graph',await p.evaluate(doc=>{PresenterEditsModel(PresenterImages).validateDoc(doc);return true},doc));
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'P01');
  for(const row of all){
   await p.evaluate(id=>PresenterSlideController.open(id),row.id);await scene(p,row.id);await scene(q,row.id);
   for(const page of [p,q]){await page.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);check(row.id+' actual video and flags '+(page===p?'manager':'client'),await page.locator('#stage video').evaluate((v,x)=>v.dataset.editorMediaSrc===x.src&&v.videoWidth===x.width&&v.videoHeight===x.height&&Math.abs(v.duration-x.seconds)<.08&&!v.controls&&v.muted&&!v.loop&&v.paused&&getComputedStyle(v).objectFit==='contain',row))}
   check(row.id+' controls remain private',await p.locator('#media-controls').isVisible()&&await q.locator('#media-controls').count()===0);
   check(row.id+' stale photo arrows/captions/header absent',await p.locator('#stage .frame-note>span,#stage [data-object],#stage .slide-meta-item').count()===0);
   check(row.id+' manager speech visible in blue action',await p.locator('#cue-action').isVisible()&&(await p.locator('#cue-action').textContent()).trim().length>80);
   const seek=row.seconds-1;await p.locator('[data-media-seek]').evaluate((n,time)=>{n.value=String(time);n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));},seek);
   await q.waitForFunction(time=>Math.abs(document.querySelector('#stage video').currentTime-time)<.35,seek);check(row.id+' manager seek synchronizes client frame',true);
   await p.locator('[data-media-rate]').selectOption('1.5');await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video').playbackRate===1.5);await p.waitForFunction(()=>document.querySelector('#stage video')?.ended);await q.waitForFunction(()=>{const v=document.querySelector('#stage video');return v?.paused&&v.currentTime>v.duration-.3});
   check(row.id+' final frame held in both windows after end',true);
   await p.screenshot({path:out+'/'+prefix+'-'+row.id+'-manager.png',fullPage:true});await q.screenshot({path:out+'/'+prefix+'-'+row.id+'-client.png',fullPage:true});
  }
  await p.evaluate(()=>PresenterSlideController.open('U07'));await scene(p,'U07');
  for(const n of [1,2,3,4]){const button=p.locator('#authored-answers [data-answer="'+n+'"]'),selected=await button.getAttribute('aria-pressed')==='true';if(selected!==(n!==4))await button.click()}
  const entrance=doc.scenes['$screen:U07'].fields;
  const chain=[entrance['next-1'],'E01.3','E01.1','E01.4','C-4e28ec96-567a-4999-a830-e39d87927cce','C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d','E01.5','C-37b672ba-1e3c-4c7f-a868-d5c5ad8afdfb','E01.6','C-8db79db0-270e-424c-beaf-d1e64ae5c145','E01.10','E01.11',entrance['next-2'],'E02.1',entrance['next-3'],'E03.1','U07R'];
  for(const id of chain){await p.locator('#next').click();await scene(p,id);await scene(q,id)}check('Three selected stories run children then sports then work and merge once',true);
  await p.locator('#back').click();await scene(p,'E03.1');check('Back from merge returns to work film',true);await p.locator('#back').click();await scene(p,chain[14]);await p.locator('#back').click();await scene(p,'E02.1');check('Back crosses selected branches without losing sports',true);
  await p.locator('#next').click();await scene(p,chain[14]);await p.locator('#next').click();await scene(p,'E03.1');check('Next can skip film playback and follow the same selected order',true);
  await p.locator('#all-needs').click();check('All three choices retained in private needs',await p.locator('[data-choice-group="answer:U07"] input:checked').count()===3);await p.locator('#needs-close').click();
  check('Private cue/needs/editor never appear on client',await q.locator('#cue,#needs-dialog,.editor-toolbar,#route-planner').count()===0);check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);if(p)await p.screenshot({path:out+'/'+prefix+'-failed.png',fullPage:true});throw e}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({passed:checks.filter(v=>v.ok).length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
