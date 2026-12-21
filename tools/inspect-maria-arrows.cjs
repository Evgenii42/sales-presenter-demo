/* Compare the same photo and arrows under the frozen Maria/final documents. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{const out='outputs/restore-maria-arrows-2026-12-21',browser=await chromium.launch(require('../tests/browser-options.cjs')()),rows=[];
try{for(const name of ['maria','before']){
 const doc=JSON.parse(fs.readFileSync(out+'/'+name+'.json')),c=await browser.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(20000);
 await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));const p=await c.newPage();await p.goto('http://127.0.0.1:1315/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
 await p.evaluate(()=>PresenterSlideController.open('U01'));await p.waitForSelector('#stage [data-scene=U01]');await p.waitForFunction(()=>{const i=document.querySelector('#stage .scene-frame>img');return i?.complete&&i.naturalWidth>0});await p.evaluate(()=>document.fonts.ready);
 const data=await p.evaluate(()=>{
  const frame=document.querySelector('#stage .presentation-canvas'),image=document.querySelector('#stage .scene-frame>img');const box=n=>{const b=n.getBoundingClientRect();return{x:b.x,y:b.y,w:b.width,h:b.height}};
  const objects=[...frame.querySelectorAll('.annotation-object-layer [data-object]')].map(g=>{const l=g.querySelector('line'),m=l.getScreenCTM(),point=(x,y)=>{const p=new DOMPoint(x,y).matrixTransform(m);return{x:p.x,y:p.y}};return{id:g.dataset.object,start:point(+l.getAttribute('x1'),+l.getAttribute('y1')),end:point(+l.getAttribute('x2'),+l.getAttribute('y2'))}});
  return{canvas:box(frame),image:box(image),natural:[image.naturalWidth,image.naturalHeight],fit:getComputedStyle(image).objectFit,src:image.dataset.editorMediaSrc||image.getAttribute('src'),objects};
 });data.name=name;rows.push(data);await p.locator('#stage .presentation-canvas').screenshot({path:out+'/'+name+'-reference.jpg',type:'jpeg',quality:90});await c.close();
}fs.writeFileSync(out+'/reference-geometry.json',JSON.stringify(rows,null,2));console.log(JSON.stringify(rows));}finally{await browser.close()}})();
