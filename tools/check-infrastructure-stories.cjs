/* Candidate uses an explicit document fixture; live never intercepts requests. All video is real. */
const fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
const out='outputs/infrastructure-films-2026-12-18',sha=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const live=!!process.env.INFRA_STORIES_LIVE,base=process.env.INFRA_STORIES_URL||(live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/'),prefix=live?'stories-live':'stories-candidate';
function normalized(value){return Array.isArray(value)?value:Object.entries(value||{}).map(([id,row])=>({id,...row}))}
(async()=>{
 if(!fs.existsSync(out+'/applied-stories.json'))throw Error('Release not ready: root must create applied-stories.json with revision,media and changedKeys');
 fs.mkdirSync(out,{recursive:true});const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),delta=JSON.parse(fs.readFileSync(out+'/applied-stories.json')),before=JSON.parse(fs.readFileSync(out+'/before-story-apply.json'));
 const children=JSON.parse(fs.readFileSync('outputs/stage-five-transcript-2026-12-18/applied.json')).media;
 const own=normalized(delta.media).map(row=>({...row,seconds:row.seconds??row.duration,width:row.width??1536,height:row.height??746}));
 for(const [id,seconds]of [['E02.1',18],['E02.3',20],['E03.1',18],['E03.2',18],['E04.1',20],['E04.2',20]])if(!own.some(r=>r.id===id&&r.src&&r.sha256&&r.seconds===seconds))throw Error('Incomplete media contract for '+id);
 const targetIds=['E02.1','E02.3','E03.1','E03.2','E04.1','E04.2'];
 const all=[...own.filter(r=>targetIds.includes(r.id)),...children.map(r=>({...r,width:1280,height:720}))];
 const checks=[],errors=[],check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 check('Document revision equals the applied release',doc.revision===delta.revision);
 check('Six film before snapshot is exact a19 route baseline',before.revision==='a19a39b9-53d5-43bb-97de-4e1e6d22c40e');
 check('Changed scene keys limited to six new film targets',Array.isArray(delta.changedKeys)&&delta.changedKeys.length===6&&delta.changedKeys.every(k=>k.startsWith('[')&&targetIds.includes(JSON.parse(k)[1]))&&new Set(delta.changedKeys.map(k=>JSON.parse(k)[1])).size===6);
 check('All other presentation records remain exact',Object.keys(before.scenes).length===Object.keys(doc.scenes).length&&Object.entries(before.scenes).every(([k,v])=>delta.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(doc.scenes[k])));
 check('All graph edges and other layout values preserved',Object.entries(before.layout).every(([k,v])=>k==='skipped-slides'||JSON.stringify(v)===JSON.stringify(doc.layout[k])));
 const expectedSkipped=[...new Set([...before.layout['skipped-slides'],...(delta.skippedAdded||[])])];
 check('Only the declared17skip markers added',Array.isArray(delta.skippedAdded)&&delta.skippedAdded.length===17&&JSON.stringify(doc.layout['skipped-slides'])===JSON.stringify(expectedSkipped));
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
   const targetRecord=Object.entries(doc.scenes).find(([key])=>{if(!key.startsWith('['))return false;const a=JSON.parse(key);return a[1]===row.id&&a[2]==='brand'&&a[4]===0;})?.[1];
   if(targetRecord?.fields['manager-map-query'])check(row.id+' map opens the facility matching the actual story',new URL(await p.locator('#infrastructure-map').getAttribute('href')).searchParams.get('text')===targetRecord.fields['manager-map-query']);
   check(row.id+' stale photo arrows/captions/header absent',await p.locator('#stage .frame-note>span,#stage [data-object],#stage .slide-meta-item').count()===0);
   check(row.id+' manager speech visible in blue action',await p.locator('#cue-action').isVisible()&&(await p.locator('#cue-action').textContent()).trim().length>80);
   const seek=row.seconds-1;await p.locator('[data-media-seek]').evaluate((n,time)=>{n.value=String(time);n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));},seek);
   await q.waitForFunction(time=>Math.abs(document.querySelector('#stage video').currentTime-time)<.35,seek);check(row.id+' manager seek synchronizes client frame',true);
   await p.locator('[data-media-rate]').selectOption('1.5');await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video').playbackRate===1.5);await p.waitForFunction(()=>document.querySelector('#stage video')?.ended);await q.waitForFunction(()=>{const v=document.querySelector('#stage video');return v?.paused&&v.currentTime>v.duration-.3});
   check(row.id+' final frame held in both windows after end',true);
   await p.screenshot({path:out+'/'+prefix+'-'+row.id+'-manager.png',fullPage:true});await q.screenshot({path:out+'/'+prefix+'-'+row.id+'-client.png',fullPage:true});
  }
  await p.evaluate(()=>PresenterSlideController.open('U07'));await scene(p,'U07');
  for(const n of [1,2,3,4]){const button=p.locator('#authored-answers [data-answer="'+n+'"]'),selected=await button.getAttribute('aria-pressed')==='true';if(!selected)await button.click()}
  await p.locator('#all-needs').click();await p.locator('#needs-budget').fill('17000000');await p.locator('#needs-place').fill('Тестовый адрес для проверки маршрута');await p.locator('#needs-text').fill('Проверка сохранения: прогулки, магазины и поликлиника рядом с выбранным корпусом.');await p.locator('#needs-form button[type="submit"]').click();
  const edges=doc.layout['story-links-five'].map(x=>x.split('|')),skipped=new Set(doc.layout['skipped-slides']);
  function branch(n){let cur=edges.find(([a,,cond])=>a==='U07'&&cond==='answer'+n)?.[1];const result=[],seen=new Set();if(!cur)throw Error('Missing selected branch '+n);while(cur!=='U07R'){if(seen.has(cur))throw Error('Cycle at '+cur);seen.add(cur);if(!skipped.has(cur))result.push(cur);const nexts=edges.filter(([a])=>a===cur);if(nexts.length!==1)throw Error('Unexpected non-linear selected branch at '+cur);cur=nexts[0][1]}return result}
  const chain=[...branch(1),...branch(2),...branch(3),...branch(4),'U07R'];
  const expectedOwn=chain.filter(id=>targetIds.includes(id));check('Expected selected order contains all six films once',JSON.stringify(expectedOwn)===JSON.stringify(targetIds));check('Child originals remain daycare then school',chain.indexOf('E01.3')<chain.indexOf('E01.1'));
  for(const id of chain){await p.locator('#next').click();await scene(p,id);await scene(q,id)}check('All four selected histories run in order and merge once',true);
  for(const id of ['E04.2','E04.1',branch(4)[0],'E03.2']){await p.locator('#back').click();await scene(p,id);await scene(q,id)}check('Back crosses medical and shopping boundary without losing selection',true);
  for(const id of [branch(4)[0],'E04.1','E04.2','U07R']){await p.locator('#next').click();await scene(p,id);await scene(q,id)}check('Next follows the same chosen order and can skip playback',true);
  await p.locator('#all-needs').click();check('All four choices retained in private needs',await p.locator('[data-choice-group="answer:U07"] input:checked').count()===4);check('Budget retained end to end',await p.locator('#needs-budget').inputValue()==='17000000');check('Route address retained end to end',await p.locator('#needs-place').inputValue()==='Тестовый адрес для проверки маршрута');check('Free-text need retained end to end',(await p.locator('#needs-text').inputValue()).startsWith('Проверка сохранения:'));await p.locator('#needs-close').click();
  await p.screenshot({path:out+'/'+prefix+'-merged-manager.png',fullPage:true});await q.screenshot({path:out+'/'+prefix+'-merged-client.png',fullPage:true});
  check('Private cue/needs/editor never appear on client',await q.locator('#cue,#needs-dialog,.editor-toolbar,#route-planner').count()===0);check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);if(p)await p.screenshot({path:out+'/'+prefix+'-failed.png',fullPage:true});throw e}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({passed:checks.filter(v=>v.ok).length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
