/* Read-only capture of actual published route content for comparison with primary meeting sources. */
const fs=require('fs'),cp=require('child_process'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/route-meeting-audit-2026-12-18';fs.mkdirSync(out,{recursive:true});
 const sha=cp.execFileSync('git',['rev-parse','origin/main'],{encoding:'utf8'}).trim();
 const doc=JSON.parse(cp.execFileSync('git',['show',sha+':presentation-edits.json'],{encoding:'utf8'}));
 const sourceIds=['U05','T01.1','T01.2','T01.3','T02.1','T02.2','T02.3','T02.4','T02.5','T02.6','C-22011da3-ab2e-403f-b854-d548a013ab38','C-183f44b0-a1ad-4bcd-b049-608e721403da'];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}}),p=await c.newPage(),errors=[],screens=[];
 p.on('pageerror',e=>errors.push(e.message));
 try{
  await p.goto('https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final');
  await p.waitForSelector('#editor-entry:not([disabled])');
  for(const id of sourceIds){
   await p.evaluate(id=>PresenterSlideController.open(id),id);
   await p.waitForSelector('#stage [data-scene="'+id+'"]');
   await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));
   if(id==='T02.1')await p.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);
   const value=await p.evaluate(()=>{const text=s=>document.querySelector(s)?.textContent||'';return{title:text('#stage h1'),intro:text('#stage [data-scene-intro]'),context:text('#stage [data-scene-context]'),speech:text('#cue'),supplement:text('#cue-action'),knowledge:text('#cue-proof'),supplementClosed:!document.getElementById('manager-supplement')?.open,media:[...document.querySelectorAll('#stage .scene-frame>img,#stage .scene-frame>video')].map(n=>({tag:n.tagName,src:n.getAttribute('src'),key:n.dataset.editorMediaSrc,controls:n.tagName==='VIDEO'?n.controls:undefined})),captions:[...document.querySelectorAll('#stage .frame-note>span')].map(n=>n.textContent),facts:text('#stage .slide-meta'),mapAvailable:!!document.querySelector('#share-catalog')&&!document.querySelector('#share-catalog').hidden};});
   value.mapAvailable=await p.locator('#share-catalog').isVisible();
   screens.push({id,...value});
   if(['T01.2','T01.3','T02.1','T02.2','T02.6'].includes(id))await p.screenshot({path:out+'/'+id+'.png',fullPage:true});
  }
  fs.writeFileSync(out+'/published-capture.json',JSON.stringify({sha,revision:doc.revision,publicationSource:await p.locator('#stage').getAttribute('data-publication-source'),screens,errors},null,2));
  fs.writeFileSync(out+'/frozen-stage-four.json',JSON.stringify({sha,layout:doc.layout,scenes:Object.fromEntries(Object.entries(doc.scenes).filter(([key])=>{if(key.startsWith('$'))return sourceIds.some(id=>key.endsWith(':'+id));try{return sourceIds.includes(JSON.parse(key)[1]);}catch{return false;}}))},null,2));
  console.log(JSON.stringify({sha,screens:screens.length,ordinaryMetroPhotos:screens.filter(s=>s.media.some(m=>/routes-(?:future-)?metro\.webp/.test(m.src))).map(s=>s.id),errors}));
 }finally{await b.close();}
})().catch(error=>{console.error(error);process.exit(1);});
