/* Actual SVG endpoints must hit the same raw photo pixels as Maria in both windows. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{const out='outputs/restore-maria-arrows-2026-12-21',live=process.env.ARROWS_LIVE==='1',prefix=live?'public':'local',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/',doc=JSON.parse(fs.readFileSync(out+'/candidate.json')),refs=JSON.parse(fs.readFileSync(out+'/reference-geometry.json')),source=refs.find(x=>x.name==='maria'),checks=[],errors=[];
 const imageBox=row=>{const b=row.image,[w,h]=row.natural,s=Math.max(b.w/w,b.h/h);return{x:b.x+(b.w-w*s)/2,y:b.y+(b.h-h*s)/2,w:w*s,h:h*s}};
 const ib=imageBox(source),expected=Object.fromEntries(source.objects.map(o=>[o.id,Object.fromEntries(['start','end'].map(k=>[k,{x:(o[k].x-ib.x)/ib.w,y:(o[k].y-ib.y)/ib.h}]))]));
 const check=(name,ok)=>{checks.push({name,ok:!!ok});console.log(name,!!ok);if(!ok)throw Error(name)};
 const b=await chromium.launch(require('../tests/browser-options.cjs')());let p;
 async function positions(page){return page.evaluate(()=>{
  const image=document.querySelector('#stage .scene-frame>img'),r=image.getBoundingClientRect(),s=Math.max(r.width/image.naturalWidth,r.height/image.naturalHeight),w=image.naturalWidth*s,h=image.naturalHeight*s,ix=r.x+(r.width-w)/2,iy=r.y+(r.height-h)/2;
  return[...document.querySelectorAll('#stage .annotation-object-layer [data-object]')].map(g=>{const l=g.querySelector('line'),m=l.getScreenCTM(),p=(x,y)=>{const a=new DOMPoint(x,y).matrixTransform(m);return{x:(a.x-ix)/w,y:(a.y-iy)/h}};return{id:g.dataset.object,start:p(+l.getAttribute('x1'),+l.getAttribute('y1')),end:p(+l.getAttribute('x2'),+l.getAttribute('y2'))}});
 });}
 try{for(const viewport of[{width:1500,height:1000},{width:1100,height:800}]){
  const c=await b.newContext({viewport});c.setDefaultTimeout(20000);if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);
  await p.evaluate(()=>PresenterSlideController.open('U01'));
  for(const [role,page]of[['manager',p],['client',q]]){
   await page.waitForSelector('#stage [data-scene=U01]');await page.waitForFunction(()=>{const i=document.querySelector('#stage .scene-frame>img');return i?.complete&&i.naturalWidth>0});await page.evaluate(()=>document.fonts.ready);
   const current=await positions(page);check(viewport.width+' '+role+' all four arrows preserved',current.length===4);
   for(const a of current)for(const edge of['start','end'])check(viewport.width+' '+role+' '+a.id.slice(0,8)+' '+edge+' equals Maria photo pixel',Math.abs(a[edge].x-expected[a.id][edge].x)<.0002&&Math.abs(a[edge].y-expected[a.id][edge].y)<.0002);
   check(viewport.width+' '+role+' removed intro stays removed',!(await page.locator('#stage').innerText()).includes('Готовый мини-город в Новой Москве со столичной регистрацией'));
   if(viewport.width===1500)await page.locator('#stage .presentation-canvas').screenshot({path:out+'/'+prefix+'-'+role+'.jpg',type:'jpeg',quality:92});
  }
  check(viewport.width+' no private controls in client',await q.locator('#all-needs,#media-controls,#cue').count()===0);await c.close();
 }
 check('No browser exceptions',errors.length===0);
 }catch(e){errors.push(e.stack||String(e));if(p&&!p.isClosed())await p.screenshot({path:out+'/'+prefix+'-failure.jpg',type:'jpeg',quality:80});}
 finally{fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1;}
})();
