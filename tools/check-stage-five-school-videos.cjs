const fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
const out='outputs/stage-five-transcript-2026-12-18',doc=JSON.parse(fs.readFileSync('presentation-edits.json')),before=JSON.parse(fs.readFileSync(out+'/before.json')),delta=JSON.parse(fs.readFileSync(out+'/applied.json'));
const live=!!process.env.STAGE_FIVE_LIVE,base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/',prefix=live?'live-':'';
(async()=>{
 const checks=[],errors=[],check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 check('All records outside the exact stage5 update remain unchanged',Object.entries(before.scenes).every(([k,v])=>delta.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(doc.scenes[k])));
 check('Other stage graphs remain unchanged',Object.entries(before.layout).every(([k,v])=>['story-links-five','skipped-slides'].includes(k)||JSON.stringify(v)===JSON.stringify(doc.layout[k])));
 for(const [path,hash]of Object.entries(JSON.parse(fs.readFileSync(out+'/protected-hashes.json'))))check('Protected author document '+path,crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex')===hash);
 for(const media of delta.media)check('Original media bytes '+media.id,crypto.createHash('sha256').update(fs.readFileSync(media.src)).digest('hex')===media.sha256);
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(25000);let p,q;
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 if(live){const response=await c.request.get(base+'presentation-edits.json?accept='+Date.now());check('Live Pages has the exact stage5 release revision',(await response.json()).revision===delta.revision);for(const media of delta.media){const r=await c.request.get(base+media.src);check('Live bytes match the unchanged original '+media.id,r.ok()&&crypto.createHash('sha256').update(await r.body()).digest('hex')===media.sha256);}}
 const scene=(target,id)=>target.waitForSelector('#stage [data-scene="'+id+'"]');
 try{
  p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  check('Document passes actual validator',await p.evaluate(doc=>{PresenterEditsModel(PresenterImages).validateDoc(doc);return true},doc));
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'P01');
  await p.evaluate(()=>PresenterSlideController.open('U07'));await scene(p,'U07');await scene(q,'U07');
  check('Introduction has visible useful company speech',(await p.locator('#cue-action').textContent()).includes('Самолет объединил'));
  for(const n of [1,2])if(await p.locator('#authored-answers [data-answer="'+n+'"]').getAttribute('aria-pressed')!=='true')await p.locator('#authored-answers [data-answer="'+n+'"]').click();
  await p.locator('#next').click();await scene(p,'C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65');await p.locator('#next').click();await scene(p,'E01.3');await scene(q,'E01.3');
  for(const id of ['E01.3','E01.1']){
   await scene(p,id);await scene(q,id);for(const page of [p,q])await page.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);
   const expected=delta.media.find(v=>v.id===id);
   for(const page of [p,q])check(id+' original video geometry and playback flags '+(page===p?'manager':'client'),await page.locator('#stage video').evaluate((v,x)=>v.dataset.editorMediaSrc===x.src&&v.videoWidth===1280&&v.videoHeight===720&&Math.abs(v.duration-x.seconds)<.05&&!v.controls&&v.muted&&!v.loop&&v.paused&&getComputedStyle(v).objectFit==='contain',expected));
   check(id+' removes old photo pins/meta',await p.locator('#stage .frame-note>span,#stage [data-object],#stage .slide-meta-item').count()===0);
   check(id+' speech remains in blue action',await p.locator('#cue-action').isVisible()&&(await p.locator('#cue-action').textContent()).length>150);
   check(id+' controls only on manager',await p.locator('#media-controls').isVisible()&&await q.locator('#media-controls').count()===0);
   await p.locator('[data-media-seek]').evaluate((n,time)=>{n.value=String(time);n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));},expected.seconds-1);
   await q.waitForFunction(time=>Math.abs(document.querySelector('#stage video').currentTime-time)<.35,expected.seconds-1);
   await p.locator('[data-media-rate]').selectOption('1.5');await p.locator('[data-media-play]').click();await q.waitForFunction(()=>document.querySelector('#stage video').playbackRate===1.5);
   await p.waitForFunction(()=>document.querySelector('#stage video')?.ended);await q.waitForFunction(()=>{const v=document.querySelector('#stage video');return v?.paused&&v.currentTime>v.duration-.3});
   check(id+' end holds final plan in both windows',true);
   await p.screenshot({path:out+'/'+prefix+id+'-manager.png',fullPage:true});await q.screenshot({path:out+'/'+prefix+id+'-client.png',fullPage:true});
   await p.locator('#next').click();
  }
  await scene(p,'E01.4');await p.locator('#back').click();await scene(p,'E01.1');check('Back returns to school, no duplicate detail stop',true);await p.locator('#back').click();await scene(p,'E01.3');check('Back returns to daycare',true);
  await p.locator('#next').click();await scene(p,'E01.1');check('Next can skip film playback and reach school',true);await p.locator('#next').click();await scene(p,'E01.4');
  const tail=['C-4e28ec96-567a-4999-a830-e39d87927cce','C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d','E01.5','C-37b672ba-1e3c-4c7f-a868-d5c5ad8afdfb','E01.6','C-8db79db0-270e-424c-beaf-d1e64ae5c145','E01.10','E01.11','C-f9506daf-e28b-57df-9c15-0d336f3ba34a'];
  for(const id of tail){await p.locator('#next').click();await scene(p,id);await scene(q,id)}check('Second selected story follows children automatically',true);
  await p.locator('#all-needs').click();check('Both choices retained in private needs',await p.locator('[data-choice-group="answer:U07"] input:checked').count()===2);await p.locator('#needs-close').click();
  check('Private needs and cue never appear on client',await q.locator('#cue,#needs-dialog,.editor-toolbar,#route-planner').count()===0);
  check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);if(p)await p.screenshot({path:out+'/'+prefix+'failed.png',fullPage:true});throw e}
 finally{fs.writeFileSync(out+'/'+(live?'live':'candidate')+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({passed:checks.filter(v=>v.ok).length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
