const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/architecture-linear-2026-12-19',live=process.env.ARCH_LIVE==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/',order=JSON.parse(fs.readFileSync(out+'/linear-order.json')),checks=[],errors=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')());
 const check=(name,ok)=>{checks.push({name,ok});console.log(name,ok);if(!ok)throw Error(name)};
 try{for(const w of JSON.parse(fs.readFileSync('workspace-registry.json')).workspaces){
  const c=await b.newContext({viewport:{width:1711,height:1100}});
  if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:JSON.parse(fs.readFileSync(w.path))}));
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'?demo=1'+(w.id==='final'?'':'&workspace='+w.id));await p.waitForSelector('#editor-entry:not([disabled])');
  await p.evaluate(()=>PresenterSlideController.open('B07'));await p.waitForSelector('#stage [data-scene="B07"]');
  check(w.id+' nine screens in fixed order',JSON.stringify(await p.locator('#block-navigation [data-block-slide]').evaluateAll(a=>a.map(e=>e.dataset.blockSlide)))===JSON.stringify(order));
  check(w.id+' no architecture choices',await p.locator('#experience-options').isHidden()&&await p.locator('#visual-controls').isHidden());
  for(const id of order.slice(1)){await p.locator('#next').click();await p.waitForSelector('#stage [data-scene="'+id+'"]');check(w.id+' Next reaches '+id,true)}
  await p.locator('#next').click();await p.waitForSelector('#stage [data-scene="U15"]');check(w.id+' exits to stage eight',true);
  const values=await p.locator('[data-media-rate] option').evaluateAll(a=>a.map(x=>x.value));check(w.id+' slow presets without 2x',JSON.stringify(values)===JSON.stringify(['0.5','0.75','1','1.5']));
  check(w.id+' matching button presets',JSON.stringify(await p.locator('[data-media-speed]').evaluateAll(a=>a.map(x=>x.dataset.mediaSpeed)))===JSON.stringify(values));
  if(w.id==='evgeniiz'){
   await p.evaluate(()=>PresenterSlideController.open('B07C'));await p.waitForSelector('#stage [data-scene="B07C"]');
   const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),base).href);await q.waitForSelector('#stage [data-scene="B07C"]');
   check('Client follows construction slide',await q.locator('#stage h1').innerText()==='Что скрывается за фасадом');
   check('Client has neither private navigation nor speed controls',await q.locator('#block-navigation,#media-controls,[data-media-speed]').count()===0);
   await p.screenshot({path:out+'/'+(live?'public':'local')+'-manager.png',fullPage:true});await q.screenshot({path:out+'/'+(live?'public':'local')+'-client.png',fullPage:true});
  }await c.close();
 }check('No runtime exceptions',!errors.length)}catch(e){errors.push(e.message);throw e}finally{await b.close();fs.writeFileSync(out+'/'+(live?'public':'local')+'-checks.json',JSON.stringify({checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exit(1)});
