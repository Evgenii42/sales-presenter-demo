/* Main speech stays visible; former client description is a separate optional supplement. */
const fs=require('fs'),crypto=require('crypto'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/stage-five-cue-hierarchy-2026-12-18',live=process.env.CUE_HIERARCHY_LIVE==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1342/';
 const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),before=JSON.parse(fs.readFileSync(out+'/before.json')),proposal=JSON.parse(fs.readFileSync(out+'/proposal.json')),receipt=JSON.parse(fs.readFileSync(out+'/applied.json'));
 const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),checks=[],errors=[],check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)},normal=s=>s.replace(/ё/g,'е').replace(/Ё/g,'Е').replace(/[—–]/g,'-').replace(/\s+/g,' ').trim();
 check('Current revision matches correction',doc.revision===receipt.revision);
 check('Approved proposal LF hash matches',sha(Buffer.from(fs.readFileSync(out+'/proposal.json','utf8').replace(/\r\n/g,'\n')))===receipt.proposalSha256LF);
 check('All other records including the complete fourth block are exact',Object.keys(doc.scenes).length===Object.keys(before.scenes).length&&Object.entries(before.scenes).every(([k,v])=>receipt.changedKeys.includes(k)||JSON.stringify(v)===JSON.stringify(doc.scenes[k])));
 check('Navigation, all branches and skip order are exact',JSON.stringify(doc.layout)===JSON.stringify(before.layout));
 for(const row of proposal.records){const copy=structuredClone(doc.scenes[row.key]);for(const f of receipt.allowedFields){if(Object.hasOwn(row.before.fields,f))copy.fields[f]=row.before.fields[f];else delete copy.fields[f]}check(row.id+' only three manager fields changed',JSON.stringify(copy)===JSON.stringify(row.before)&&JSON.stringify(doc.scenes[row.key])===JSON.stringify(row.after))}
 const media={...JSON.parse(fs.readFileSync('outputs/infrastructure-films-2026-12-18/applied-stories.json')).media};for(const r of JSON.parse(fs.readFileSync('outputs/stage-five-transcript-2026-12-18/applied.json')).media)media[r.id]=r;
 for(const[id,r]of Object.entries(media)){check(id+' original video bytes unchanged',sha(fs.readFileSync(r.src))===r.sha256);const record=d=>Object.entries(d.scenes).find(([k])=>k.startsWith('[')&&JSON.parse(k)[1]===id&&JSON.parse(k)[2]==='brand'&&JSON.parse(k)[4]===0)?.[1];check(id+' video geometry and all overlays unchanged',JSON.stringify(record(doc).images)===JSON.stringify(record(before).images)&&JSON.stringify(record(doc).objects)===JSON.stringify(record(before).objects))}
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(15000);
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));let q;
 try{
  if(live){const r=await c.request.get(base+'presentation-edits.json?hierarchy='+Date.now());check('Pages serves the corrected revision',r.ok()&&(await r.json()).revision===doc.revision)}
  await p.goto(base+'?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');check('Actual document validator accepts correction',await p.evaluate(doc=>{PresenterEditsModel(PresenterImages).validateDoc(doc);return true},doc));
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
  for(const[id,speech]of Object.entries(proposal.activeSpeech)){
   await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');await q.waitForSelector('#stage [data-scene="'+id+'"]');
   await p.waitForFunction(text=>{const n=s=>(s||'').replace(/ё/g,'е').replace(/Ё/g,'Е').replace(/[—–]/g,'-').replace(/\s+/g,' ').trim();return n(document.getElementById('cue').textContent)===text},normal(speech));
   check(id+' main speech is visible above the supplement',await p.locator('#cue').isVisible()&&await p.locator('#cue').evaluate(n=>!n.closest('#manager-supplement')));
   const additional=proposal.clientDescription[id];
   if(additional){check(id+' additional client text starts collapsed',await p.locator('#manager-supplement').isVisible()&&!await p.locator('#manager-supplement').evaluate(n=>n.open)&&await p.locator('#cue-action').isHidden());
    await p.locator('#manager-supplement>summary').click();check(id+' opens complete additional client text',await p.locator('#cue-action').isVisible()&&normal(await p.locator('#cue-action').textContent())===normal(additional));
    if(id==='C-f9506daf-e28b-57df-9c15-0d336f3ba34a')await p.screenshot({path:out+'/'+(live?'live':'candidate')+'-sport-expanded.png',fullPage:true});
    await p.locator('#manager-supplement>summary').click();check(id+' collapses without hiding main speech',await p.locator('#cue-action').isHidden()&&await p.locator('#cue').isVisible());
   }else check(id+' empty supplement is hidden',await p.locator('#manager-supplement').isHidden());
   check(id+' manager text never appears on client',await q.locator('#cue,#cue-action,#manager-supplement').count()===0);
   if(id==='C-f9506daf-e28b-57df-9c15-0d336f3ba34a')await p.screenshot({path:out+'/'+(live?'live':'candidate')+'-sport-collapsed.png',fullPage:true});
  }
  await p.evaluate(()=>PresenterSlideController.open('T01.2'));await p.waitForSelector('#stage [data-scene="T01.2"]');check('Fourth-block main speech remains visible and supplement collapsed',await p.locator('#cue').isVisible()&&await p.locator('#cue-action').isHidden());await p.locator('#manager-supplement>summary').click();check('Fourth-block supplement still opens',await p.locator('#cue-action').isVisible());await p.locator('#manager-supplement>summary').click();
  await p.evaluate(()=>PresenterSlideController.open('E03.1'));await p.waitForSelector('#stage [data-scene="E03.1"]');await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');/* enable() can spend10s on Contents API plus10s on its raw fallback. */await p.waitForFunction(()=>document.body.classList.contains('editor-on')||document.querySelector('.editor-dialog[open] [role=status]')?.textContent.trim(),null,{timeout:35000});if(!await p.locator('body').evaluate(n=>n.classList.contains('editor-on')))throw Error('Editor entry: '+await p.locator('.editor-dialog[open] [role=status]').textContent());
  check('Editor opens supplement while keeping main speech visible',await p.locator('#cue-action').isVisible()&&await p.locator('#cue').isVisible());
  for(const id of ['cue','cue-action']){await p.locator('#'+id).dblclick();check(id+' remains independently editable',await p.locator('#'+id).evaluate(n=>n.isContentEditable));await p.keyboard.press('Escape')}
  check('No runtime exceptions',errors.length===0);
 }catch(e){if(p)await p.screenshot({path:out+'/'+(live?'live':'candidate')+'-failure.png',fullPage:true});errors.push(e.message);throw e}
 finally{await b.close();fs.writeFileSync(out+'/'+(live?'live':'candidate')+'-checks.json',JSON.stringify({revision:doc.revision,explicitDocumentFixture:!live,mediaUnmocked:true,checks,errors},null,2));console.log(JSON.stringify({passed:checks.filter(c=>c.ok).length,errors}))}
})().catch(e=>{console.error(e);process.exit(1)});
