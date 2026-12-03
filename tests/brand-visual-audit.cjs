const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const base=process.env.PROTOTYPE_URL||'http://127.0.0.1:1321/?demo=1',out=path.resolve(process.env.AUDIT_RESULT_DIR||'test-results/brand-visual-audit');fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')());try{
 const context=await browser.newContext({viewport:{width:1440,height:1000}}),manager=await context.newPage(),p=await context.newPage(),errors=[],missing=[],frames=[],overflow=[];p.on('pageerror',e=>errors.push(e.message));p.on('response',r=>{if(r.status()>=400&&r.url().startsWith(new URL(base).origin))missing.push(r.url());});
 await manager.goto(base);await manager.waitForSelector('[data-scene]');await p.goto(new URL(await manager.locator('#client-link').getAttribute('href'),base).href);await p.waitForSelector('[data-scene]');
 const config=await p.evaluate(()=>({scenes:Object.keys(brandContent.scenes),profiles:Object.keys(livingProfiles),variants:Object.entries(visualContexts).flatMap(([id,options])=>options.map((_,i)=>({id,index:i+1})))}));
 async function inspect(id,profile='',index=0){
  await p.evaluate(({id,profile,index})=>{renderScene(id,demoProject,profile,false,'brand');if(index)applyVisualAccent(index);},{id,profile,index});
  await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(image=>image.complete&&image.naturalWidth>0));
  const result=await p.evaluate(()=>{const frame=document.querySelector('.scene-frame'),rect=frame?.getBoundingClientRect();return {title:document.querySelector('#stage h1')?.textContent,horizontal:document.documentElement.scrollWidth>innerWidth,captions:[...document.querySelectorAll('.frame-note')].map(el=>{const box=el.getBoundingClientRect();return {text:el.innerText,outside:!!rect&&(box.left<rect.left-2||box.right>rect.right+2||box.top<rect.top-2||box.bottom>rect.bottom+2)};})};});
  frames.push({id,profile,index,...result});if(result.horizontal||result.captions.some(c=>c.outside))overflow.push({id,profile,index,...result});
  if(!profile&&!index&&['P01','P02','U03','B06','B07','B09','U20'].includes(id))await p.screenshot({path:path.join(out,`${id}.png`),fullPage:true});
 }
 for(const id of config.scenes)await inspect(id);for(const profile of config.profiles)for(const id of ['U09','U10'])await inspect(id,profile);for(const {id,index}of config.variants)await inspect(id,'',index);
 const checks=[{name:'Every brand scene rendered',ok:config.scenes.length===Object.keys(JSON.parse(fs.readFileSync('content/brand-2026-12-01/public.json','utf8')).scenes).length},{name:'All life profiles and visual variants rendered',ok:frames.length===config.scenes.length+config.profiles.length*2+config.variants.length},{name:'No horizontal overflow or cropped captions',ok:overflow.length===0},{name:'No runtime errors',ok:errors.length===0},{name:'No missing assets',ok:missing.length===0}];
 fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify({checks,rendered:frames.length,overflow,errors,missing,frames},null,2));console.log(JSON.stringify({checks,rendered:frames.length,overflow:overflow.map(x=>({id:x.id,profile:x.profile,index:x.index,captions:x.captions.filter(c=>c.outside)}))}));if(checks.some(c=>!c.ok))process.exitCode=1;
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1);});
