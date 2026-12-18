/* Candidate uses an explicit document fixture; live never intercepts requests. All video is real. */
const fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
const out='outputs/infrastructure-films-2026-12-18',sha=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const live=!!process.env.INFRA_STORIES_LIVE,base=process.env.INFRA_STORIES_URL||(live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/'),prefix=live?'stories-live':'stories-candidate';
function normalized(value){return Array.isArray(value)?value:Object.entries(value||{}).map(([id,row])=>({id,...row}))}
const lfBytes=path=>Buffer.from(fs.readFileSync(path,'utf8').replace(/\r\n/g,'\n'));
async function mediaEvidence(page){return page?.evaluate(()=>{
 const v=document.querySelector('#stage video'),range=document.querySelector('[data-media-seek]');
 const spans=x=>x?Array.from({length:x.length},(_,i)=>[x.start(i),x.end(i)]):[];
 return {scene:document.querySelector('#stage [data-scene]')?.dataset.scene,visibility:document.visibilityState,focused:document.hasFocus(),video:v?{src:v.dataset.editorMediaSrc,currentSrc:v.currentSrc,time:v.currentTime,duration:v.duration,paused:v.paused,ended:v.ended,seeking:v.seeking,readyState:v.readyState,networkState:v.networkState,rate:v.playbackRate,error:v.error?{code:v.error.code,message:v.error.message}:null,buffered:spans(v.buffered),seekable:spans(v.seekable)}:null,controls:range?{value:range.value,max:range.max,disabled:range.disabled,time:document.querySelector('[data-media-time]')?.textContent,status:document.querySelector('[data-media-status]')?.textContent,play:document.querySelector('[data-media-play]')?.textContent}:null,events:(window.__infraMediaEvents||[]).slice(-35)};
 }).catch(e=>({evidenceError:e.message}));}
(async()=>{
 if(!fs.existsSync(out+'/applied-stories.json'))throw Error('Release not ready: root must create applied-stories.json with revision,media and changedKeys');
 fs.mkdirSync(out,{recursive:true});const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),delta=JSON.parse(fs.readFileSync(out+'/applied-stories.json')),before=JSON.parse(fs.readFileSync(out+'/before-story-apply.json'));
 const completion=fs.existsSync(out+'/applied-completion.json')?JSON.parse(fs.readFileSync(out+'/applied-completion.json')):null;
 const releaseDoc=completion?JSON.parse(fs.readFileSync(out+'/before-completion-apply.json')):doc;
 const completionProposalBytes=completion?lfBytes(out+'/stage-five-completion-proposal.json'):null;
 const completionProposal=completion?JSON.parse(completionProposalBytes):null;
 const hierarchyOut='outputs/stage-five-cue-hierarchy-2026-12-18';
 const hierarchy=fs.existsSync(hierarchyOut+'/applied.json')?JSON.parse(fs.readFileSync(hierarchyOut+'/applied.json')):null;
 const hierarchyProposal=hierarchy?JSON.parse(fs.readFileSync(hierarchyOut+'/proposal.json')):null;
 const completionDoc=hierarchy?JSON.parse(fs.readFileSync(hierarchyOut+'/before.json')):doc;
 const expectedRevision=hierarchy?hierarchy.revision:completion?completion.revision:delta.revision;
 const children=JSON.parse(fs.readFileSync('outputs/stage-five-transcript-2026-12-18/applied.json')).media;
 const own=normalized(delta.media).map(row=>({...row,seconds:row.seconds??row.duration,width:row.width??1536,height:row.height??746}));
 for(const [id,seconds]of [['E02.1',18],['E02.3',20],['E03.1',18],['E03.2',18],['E04.1',20],['E04.2',20]])if(!own.some(r=>r.id===id&&r.src&&r.sha256&&r.seconds===seconds))throw Error('Incomplete media contract for '+id);
 const targetIds=['E02.1','E02.3','E03.1','E03.2','E04.1','E04.2'];
 const all=[...own.filter(r=>targetIds.includes(r.id)),...children.map(r=>({...r,width:1280,height:720}))];
 const checks=[],errors=[],network=[],seeks=[],check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 check('Document revision equals the applied release or approved completion',doc.revision===expectedRevision);
 check('Original six-film release revision remains exact',releaseDoc.revision===delta.revision);
 check('Six film before snapshot is exact a19 route baseline',before.revision==='a19a39b9-53d5-43bb-97de-4e1e6d22c40e');
 check('Changed scene keys limited to six new film targets',Array.isArray(delta.changedKeys)&&delta.changedKeys.length===6&&delta.changedKeys.every(k=>k.startsWith('[')&&targetIds.includes(JSON.parse(k)[1]))&&new Set(delta.changedKeys.map(k=>JSON.parse(k)[1])).size===6);
 check('All other original release records remain exact',Object.keys(before.scenes).length===Object.keys(releaseDoc.scenes).length&&Object.entries(before.scenes).every(([k,v])=>delta.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(releaseDoc.scenes[k])));
 check('All graph edges and other original release layout values preserved',Object.entries(before.layout).every(([k,v])=>k==='skipped-slides'||JSON.stringify(v)===JSON.stringify(releaseDoc.layout[k])));
 const expectedSkipped=[...new Set([...before.layout['skipped-slides'],...(delta.skippedAdded||[])])];
 check('Only the original declared17skip markers added',Array.isArray(delta.skippedAdded)&&delta.skippedAdded.length===17&&JSON.stringify(releaseDoc.layout['skipped-slides'])===JSON.stringify(expectedSkipped));
 if(completion){
  check('Completion receipt binds the approved proposal UTF8 LF bytes',completion.approvedProposalSha256===sha(completionProposalBytes));
  check('Completion before revision and full document LF hash match approved base',completion.baseRevision===delta.revision&&completionProposal.baseRevision===releaseDoc.revision&&completionProposal.beforeDocumentSha256===sha(lfBytes(out+'/before-completion-apply.json')));
  check('Completion changes only its explicitly approved record keys',JSON.stringify(completion.changedKeys)===JSON.stringify(completionProposal.changedKeys)&&new Set(completion.changedKeys).size===completion.changedKeys.length);
  check('Every approved completion before and after is exact',completionProposal.records.every(row=>JSON.stringify(releaseDoc.scenes[row.key])===JSON.stringify(row.before)&&JSON.stringify(completionDoc.scenes[row.key])===JSON.stringify(row.after)));
  check('All non-approved records including other stages remain exact',Object.keys(completionDoc.scenes).length===Object.keys(releaseDoc.scenes).length&&Object.entries(releaseDoc.scenes).every(([k,v])=>completion.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(completionDoc.scenes[k])));
  check('Completion only adds the approved three repetition markers',JSON.stringify(completion.skippedAdded)===JSON.stringify(completionProposal.skippedAdded)&&completion.skippedAdded.length===3&&JSON.stringify(completionDoc.layout['skipped-slides'])===JSON.stringify(completionProposal.layoutAfter['skipped-slides']));
  check('All graph edges and other layout values stay exact through completion',Object.keys(completionDoc.layout).length===Object.keys(releaseDoc.layout).length&&Object.entries(releaseDoc.layout).every(([k,v])=>k==='skipped-slides'||JSON.stringify(v)===JSON.stringify(completionDoc.layout[k])));
  for(const row of all){const record=source=>Object.entries(source.scenes).find(([key])=>key.startsWith('[')&&JSON.parse(key)[1]===row.id&&JSON.parse(key)[2]==='brand'&&JSON.parse(key)[4]===0)?.[1];check('Completion preserves original accepted video record '+row.id,JSON.stringify(record(releaseDoc))===JSON.stringify(record(completionDoc)))}
 }
 if(hierarchy){
  check('Hierarchy correction binds its exact LF proposal',hierarchy.proposalSha256LF===sha(lfBytes(hierarchyOut+'/proposal.json'))&&hierarchy.baseRevision===completionDoc.revision);
  check('Hierarchy leaves every other record and all layout exact',JSON.stringify(doc.layout)===JSON.stringify(completionDoc.layout)&&Object.keys(doc.scenes).length===Object.keys(completionDoc.scenes).length&&Object.entries(completionDoc.scenes).every(([k,v])=>hierarchy.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(doc.scenes[k])));
  for(const row of hierarchyProposal.records){const copy=structuredClone(doc.scenes[row.key]);for(const f of hierarchy.allowedFields){if(Object.hasOwn(row.before.fields,f))copy.fields[f]=row.before.fields[f];else delete copy.fields[f]}check('Hierarchy changes only manager text/display '+row.id,JSON.stringify(row.before)===JSON.stringify(completionDoc.scenes[row.key])&&JSON.stringify(doc.scenes[row.key])===JSON.stringify(row.after)&&JSON.stringify(copy)===JSON.stringify(row.before))}
 }
 for(const row of all)check('Local media bytes match recorded accepted source '+row.id,sha(fs.readFileSync(row.src))===row.sha256);
 if(completion)for(const asset of completionProposal.assetsCopied||[])check('Approved completion image bytes match original source '+asset.src,sha(fs.readFileSync(asset.src))===asset.sha256&&sha(fs.readFileSync(asset.original))===asset.sha256);
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(30000);let p,q;
 await c.addInitScript(()=>{window.__infraMediaEvents=[];for(const event of ['loadedmetadata','loadeddata','emptied','seeking','seeked','play','pause','ratechange','ended','error'])document.addEventListener(event,e=>{const v=e.target;if(!(v instanceof HTMLVideoElement)||!v.closest('#stage'))return;window.__infraMediaEvents.push({at:Date.now(),type:e.type,src:v.dataset.editorMediaSrc,currentSrc:v.currentSrc,time:v.currentTime,duration:v.duration,seeking:v.seeking,readyState:v.readyState,error:v.error?{code:v.error.code,message:v.error.message}:null,connected:v.isConnected});if(window.__infraMediaEvents.length>160)window.__infraMediaEvents.shift();},true)});
 c.on('requestfailed',r=>{if(/\.webm/.test(r.url()))network.push({type:'requestfailed',url:r.url(),error:r.failure()?.errorText,at:Date.now()})});
 c.on('response',r=>{if(/\.webm/.test(r.url()))network.push({type:'response',url:r.url(),status:r.status(),range:r.headers()['content-range'],at:Date.now()})});
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 const scene=(target,id)=>target.waitForSelector('#stage [data-scene="'+id+'"]');
 try{
  if(live){const r=await c.request.get(base+'presentation-edits.json?life='+Date.now());check('Live Pages serves the exact released revision',r.ok()&&(await r.json()).revision===expectedRevision);for(const row of all){const v=await c.request.get(base+row.src);check('Live media bytes match accepted source '+row.id,v.ok()&&sha(await v.body())===row.sha256)}if(completion)for(const asset of completionProposal.assetsCopied||[]){const v=await c.request.get(base+asset.src);check('Live approved health image bytes match source '+asset.src,v.ok()&&sha(await v.body())===asset.sha256)}}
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
   check(row.id+' manager speech is visible in the correct primary field',await p.locator(hierarchy?'#cue':'#cue-action').isVisible()&&(await p.locator(hierarchy?'#cue':'#cue-action').textContent()).trim().length>60);
   await p.waitForFunction(src=>{const v=document.querySelector('#stage video'),range=document.querySelector('[data-media-seek]');return v?.dataset.editorMediaSrc===src&&!v.seeking&&v.readyState>=2&&range&&!range.disabled&&Math.abs(Number(range.max)-v.duration)<.08&&Math.abs(Number(range.value)-v.currentTime)<.2},row.src);
   const seek=row.seconds-1;const seekRecord={id:row.id,target:seek,at:Date.now(),before:{manager:await mediaEvidence(p),client:await mediaEvidence(q)}};seeks.push(seekRecord);
   await p.locator('[data-media-seek]').evaluate((n,time)=>{n.value=String(time);n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));},seek);
   seekRecord.afterDispatch={manager:await mediaEvidence(p),client:await mediaEvidence(q)};
   await p.waitForFunction(x=>{const error=(window.__infraMediaEvents||[]).find(e=>e.type==='error'&&e.src===x.src&&e.at>=x.after);if(error)throw Error('Manager video failed during seek: '+JSON.stringify(error.error));const v=document.querySelector('#stage video');return v?.dataset.editorMediaSrc===x.src&&!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-x.time)<.35},{src:row.src,time:seek,after:seekRecord.at});
   await q.waitForFunction(x=>{const error=(window.__infraMediaEvents||[]).find(e=>e.type==='error'&&e.src===x.src&&e.at>=x.after);if(error)throw Error('Client video failed during seek: '+JSON.stringify(error.error));const v=document.querySelector('#stage video');return v?.dataset.editorMediaSrc===x.src&&!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-x.time)<.35},{src:row.src,time:seek,after:seekRecord.at});check(row.id+' manager seek synchronizes client frame',true);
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
  if(completion){
   const normalize=value=>value.replace(/ё/g,'е').replace(/Ё/g,'Е').replace(/[—–]/g,'-').replace(/\s+/g,' ').trim();
   const active=[...new Set(['U07',...branch(1),...branch(2),...branch(3),...branch(4),'U07R'])];
   for(const id of active){
    await p.evaluate(id=>PresenterSlideController.open(id),id);await scene(p,id);await scene(q,id);
    const record=Object.entries(doc.scenes).find(([key])=>key.startsWith('[')&&JSON.parse(key)[1]===id&&JSON.parse(key)[2]==='brand'&&JSON.parse(key)[4]===0)?.[1];
    const expected=normalize(record?.fields[hierarchy?'manager-cue':'manager-cue-action']||'');if(!expected)throw Error('Missing active primary speech for '+id);
    if(hierarchy){
     await p.waitForFunction(expected=>{const n=x=>(x||'').replace(/ё/g,'е').replace(/Ё/g,'Е').replace(/[—–]/g,'-').replace(/\s+/g,' ').trim();return n(document.getElementById('cue').textContent)===expected},expected);
     check('Active '+id+' main speech stays visible above collapsed supplement',await p.locator('#cue').isVisible()&&await p.locator('#cue-action').isHidden());
    }else{
    await p.waitForFunction(expected=>{const action=document.querySelector('#cue-action'),cue=document.querySelector('#cue');const n=x=>(x||'').replace(/ё/g,'е').replace(/Ё/g,'Е').replace(/[—–]/g,'-').replace(/\s+/g,' ').trim();return n(action?.textContent)===expected&&!n(cue?.textContent)},expected);
    check('Active '+id+' approved speech is fully visible in blue action',await p.locator('#cue-action').isVisible());
    }
    if(['E01.4','E01.6'].includes(id))check('Active '+id+' knowledge proof excludes implementation/debug text',!/images\.hero|1672|C-4e28ec96/.test(await p.locator('#cue-proof').textContent()));
    if(id==='U07')check('Neutral opening question addresses any client',expected.includes('Что из этого особенно важно вам?'));
    if(id==='C-28478cb9-c68b-5efe-b2ea-617bc1c3b184'){
     check('Authored health intro exposes its infrastructure map controls',await p.locator('#infrastructure-controls').isVisible());
     check('Health intro map matches pharmacy topic',new URL(await p.locator('#infrastructure-map').getAttribute('href')).searchParams.get('text')===record.fields['manager-map-query']);
     for(const page of [p,q])await page.waitForFunction(src=>{const img=document.querySelector('#stage .scene-frame>img');return img?.dataset.editorMediaSrc===src&&img.complete&&img.naturalWidth>0},record.images.hero.src);
     check('Health intro pharmacy illustration replaces bedroom in both windows',true);
     await p.screenshot({path:out+'/'+prefix+'-completion-health-manager.png',fullPage:true});await q.screenshot({path:out+'/'+prefix+'-completion-health-client.png',fullPage:true});
    }
   }
   await p.locator('#next').click();await scene(p,'B06');await scene(q,'B06');check('Common stage-five end leads to existing stage six',true);
   await p.locator('#back').click();await scene(p,'U07R');await scene(q,'U07R');check('Back from stage six returns to stage-five common end',true);
  }
  check('Private cue/needs/editor never appear on client',await q.locator('#cue,#needs-dialog,.editor-toolbar,#route-planner').count()===0);check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);fs.writeFileSync(out+'/'+prefix+'-failure-media.json',JSON.stringify({message:e.message,lastSeek:seeks.at(-1),manager:await mediaEvidence(p),client:await mediaEvidence(q),network},null,2));if(p)await p.screenshot({path:out+'/'+prefix+'-failed.png',fullPage:true});if(q)await q.screenshot({path:out+'/'+prefix+'-failed-client.png',fullPage:true});throw e}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors,seeks,network},null,2));await b.close();console.log(JSON.stringify({passed:checks.filter(v=>v.ok).length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
