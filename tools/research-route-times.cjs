/* Read calculator results as a passenger sees them; no keys and no publication. */
const fs=require('fs'),{chromium}=require('playwright');
const targets=['universitet','vorobyovy-gory','biblioteka-imeni-lenina','spartak','dinamo','cska','cherkizovskaya','avtozavodskaya-2','universitet-druzhby-narodov'];
(async()=>{
 const out='outputs/route-video-production-2026-12-18',rows=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')());
 try{
  const p=await b.newPage();
  for(const target of targets){
   const url='https://nametro.info/moscow/novomoskovskaya-1-to-'+target;
   await p.goto(url,{waitUntil:'domcontentloaded'});
   await p.waitForSelector('.text-duration',{timeout:20000});
   rows.push({target,url,retrievedAt:new Date().toISOString(),alternatives:await p.locator('.app-search-results-tabs').innerText(),description:await p.locator('body').innerText()});
   fs.writeFileSync(out+'/route-times-research.json',JSON.stringify({origin:'Новомосковская, линия 1',provider:'nametro.info',rows},null,2));
   console.log(target,rows.at(-1).alternatives.replaceAll('\n',' / '));
  }
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
