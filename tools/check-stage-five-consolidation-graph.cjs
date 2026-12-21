/* Validate the future film consolidation on a clone only; never save it to the application. */
const fs=require('fs'),{chromium}=require('playwright'),crypto=require('crypto');
(async()=>{
 const path='presentation-edits.json',bytes=fs.readFileSync(path),beforeHash=crypto.createHash('sha256').update(bytes).digest('hex'),doc=JSON.parse(bytes),proposal=JSON.parse(fs.readFileSync('outputs/stage-five-transcript-2026-12-18/future-consolidation-patch.json'));
 const clone=structuredClone(doc);clone.layout['skipped-slides']=proposal.layoutAfter['skipped-slides'];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext();
 try{
  await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));const p=await c.newPage();await p.goto('http://127.0.0.1:1342/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const valid=await p.evaluate(doc=>{PresenterEditsModel(PresenterImages).validateDoc(doc);return true},clone);
  const receipt={valid,applied:false,documentUnchanged:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex')===beforeHash,addedSkipped:clone.layout['skipped-slides'].filter(x=>!doc.layout['skipped-slides'].includes(x)),graphEdgesUnchanged:JSON.stringify(clone.layout['story-links-five'])===JSON.stringify(doc.layout['story-links-five']),targets:proposal.records.map(r=>({id:r.id,key:r.key,title:r.before.fields.title,mediaReady:r.finalMedia!==null}))};
  if(!receipt.documentUnchanged)throw Error('Document changed during clone validation; reconcile shared work');fs.writeFileSync('outputs/stage-five-transcript-2026-12-18/future-graph-validation.json',JSON.stringify(receipt,null,2));console.log(receipt);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
