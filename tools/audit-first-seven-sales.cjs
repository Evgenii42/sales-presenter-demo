/* Read-only snapshot of effective, authored Evgenii content. No editor writes. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/first-seven-sales-review-2026-12-19',doc=JSON.parse(fs.readFileSync(out+'/before.json'));
 const b=await chromium.launch(require('../tests/browser-options.cjs')());
 const c=await b.newContext({viewport:{width:1711,height:1100}}),errors=[];
 await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));
 const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));
 const result={workspace:'evgeniiz',source:'Frozen author ref in refs-before.json',stages:[],frames:[],errors};
 try{
  await p.goto('http://127.0.0.1:1315/?demo=1&workspace=evgeniiz');await p.waitForSelector('#editor-entry:not([disabled])');
  for(let n=1;n<=7;n++){
   const def=await p.evaluate(({doc,n})=>({def:RouteGraphModel.definition(doc,n),key:RouteGraphModel.key(n)}),{doc,n});
   const edges=(doc.layout[def.key]||def.def.links).map(x=>typeof x==='string'?x.split('|'):[x.from,x.to,x.mode]);
   const ids=[],seen=new Set(),walk=id=>{if(!id||seen.has(id)||id===def.def.exit)return;seen.add(id);ids.push(id);edges.filter(e=>e[0]===id).forEach(e=>walk(e[1]));};walk(def.def.root);
   const skip=new Set(doc.layout['skipped-slides']||[]);
   result.stages.push({stage:n,definition:def.def,edges,active:ids.filter(x=>!skip.has(x)),skipped:ids.filter(x=>skip.has(x))});
   for(const id of ids.filter(x=>!skip.has(x))){
    await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');
    await p.evaluate(()=>{document.querySelectorAll('video').forEach(v=>v.pause());});
    await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    result.frames.push(await p.evaluate(({n,id})=>{const t=s=>document.querySelector(s)?.innerText?.trim()||'';return {stage:n,id,title:t('#stage h1'),intro:t('#stage .company-intro'),context:t('#stage [data-scene-context]'),cue:t('#cue'),extra:t('#cue-action'),proof:t('#cue-proof'),answers:t('#authored-needs'),labels:[...document.querySelectorAll('#stage .frame-note>span')].map(x=>x.innerText.trim()),cards:[...document.querySelectorAll('#stage .company-evidence-copy')].map(x=>x.innerText.trim()),media:[...document.querySelectorAll('#stage video,#stage img')].map(x=>({tag:x.tagName,src:x.getAttribute('src'),alt:x.getAttribute('alt')})),chapters:[...document.querySelectorAll('[data-media-chapter]')].map(x=>({seconds:Number(x.dataset.mediaChapter),title:x.innerText})),header:t('#stage .slide-meta'),next:t('#next-slide-preview')};},{n,id}));
    if(id===def.def.root)await p.screenshot({path:out+'/stage-'+n+'-manager.jpg',type:'jpeg',quality:75,fullPage:true});
   }
  }
 }finally{fs.writeFileSync(out+'/rendered-story.json',JSON.stringify(result,null,2));await b.close();}
 console.log(JSON.stringify({stages:result.stages.map(x=>({stage:x.stage,active:x.active})),frames:result.frames.length,errors},null,2));
})().catch(e=>{console.error(e);process.exit(1)});
