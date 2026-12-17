const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),p=await b.newPage();
 const checks=[];
 try{
  await p.goto('https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final');
  await p.waitForSelector('#editor-entry:not([disabled])');
  const scene=id=>p.waitForSelector('#stage [data-scene="'+id+'"]');
  await p.evaluate(()=>PresenterSlideController.open('T02.1'));await scene('T02.1');
  await p.locator('#next').click();await scene('T02.3');checks.push('Live Next bypasses T02.2');
  await p.locator('#back').click();await scene('T02.1');checks.push('Live Back returns to combined screen');
  await p.locator('#scene-menu>summary').click();
  if(await p.locator('[data-stage-scene="T02.2"]').count()!==0)throw Error('Duplicate remains visible in the graph');
  checks.push('Graph omits duplicate T02.2');
  if(await p.locator('[data-stage-scene="T02.1"]').count()!==1)throw Error('Combined graph node is missing');
  checks.push('Combined T02.1 remains visible in the graph');
  await p.screenshot({path:'outputs/route-film-v3-2026-12-18/car-merge-final-menu.png',fullPage:true});
 }finally{fs.writeFileSync('outputs/route-film-v3-2026-12-18/car-merge-final-live-checks.json',JSON.stringify({checks},null,2));await b.close();console.log(checks)}
})().catch(e=>{console.error(e);process.exit(1)});
