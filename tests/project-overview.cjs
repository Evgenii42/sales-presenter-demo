const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const target=process.env.PROTOTYPE_URL||'http://127.0.0.1:1322/?demo=1',out=path.resolve(process.env.OVERVIEW_RESULT_DIR||'test-results/project-overview');fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')()),checks=[],errors=[];try{
 const ctx=await browser.newContext({viewport:{width:1600,height:1100}});ctx.setDefaultTimeout(15000);const p=await ctx.newPage();p.on('pageerror',e=>errors.push(e.message));const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 const ids=['U01','U02','U03','U04'],copy=JSON.parse(fs.readFileSync('content/brand-2026-12-01/copy.json','utf8'));
 const enter=async()=>{await p.locator('#chapters [data-story-stage="3"]').click();await p.waitForSelector('[data-scene=U01]');};
 const snapshot=page=>page.locator('#stage').evaluate(el=>({title:el.querySelector('h1').textContent,image:el.querySelector('.scene-frame>img').getAttribute('src'),captions:[...el.querySelectorAll('.frame-note>span')].map(n=>n.textContent)}));
 const setNeeds=async(purpose,children,topic,travel='')=>{await p.locator('#all-needs').click();await p.locator('#needs-dialog[open]').waitFor();await p.locator('#needs-purpose').selectOption(purpose);await p.locator('#needs-children').selectOption(children);await p.locator('#needs-topic').selectOption(topic);for(const box of await p.locator('#needs-travel-modes input').all())await box.uncheck();if(travel)await p.locator('#needs-travel-modes input[value="'+travel+'"]').check();await p.locator('#needs-form button[type=submit]').click();await p.locator('#needs-dialog').waitFor({state:'hidden'});};
 await p.goto(target);await p.waitForSelector('[data-scene=P01]');await enter();
 check('Unknown needs stay behind the Needs button, without invented chips',await p.locator('#all-needs').isVisible()&&await p.locator('#known-needs-empty').isHidden()&&await p.locator('#known-needs .known-need').count()===0);
 const client=await ctx.newPage();client.on('pageerror',e=>errors.push(e.message));await client.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await client.waitForSelector('[data-scene=U01]');
 const baseline={};
 for(const id of ids){
  await p.waitForSelector(`[data-scene=${id}]`);await client.waitForSelector(`[data-scene=${id}]`);await p.waitForFunction(()=>document.querySelector('.scene-frame>img')?.naturalWidth>0);
  baseline[id]=await snapshot(p);
  check('Source overview title and photograph '+id,baseline[id].title===copy.scenes[id].title&&baseline[id].image===copy.scenes[id].photo.replace('brand-','media/brand/photo-')+'.webp');
  check('No answer selector or repeat fields '+id,await p.locator('#quick-needs,#visual-controls,#household-fields,#future-fields,#priority-fields,#manager-notes,#branch-options,#skip-scene').evaluateAll(nodes=>nodes.every(el=>el.hidden)));
  check('Useful source-specific reference '+id,(await p.locator('#cue-proof').innerText()).length>250&&await p.locator('#cue-sources').isHidden());
  check('Client shares one scaled composition '+id,await client.locator('.presentation-canvas.project-overview').count()===1&&JSON.stringify(await snapshot(client))===JSON.stringify(baseline[id]));
  check('No false caption pins '+id,await p.locator('.frame-note-pinned,.slanted-leader').count()===0&&(await p.locator('.frame-note>span').count())>0);
  await p.screenshot({path:path.join(out,id+'-manager.png')});await client.screenshot({path:path.join(out,id+'-client.png')});
  await p.locator('#next').click();
 }
 await p.waitForSelector('[data-scene=U05]');check('Overview continues to source stage 4 routes',await p.locator('#chapters [aria-current]').getAttribute('data-story-stage')==='4'&&await p.locator('#visual-controls').isVisible());
 await p.locator('#back').click();await p.waitForSelector('[data-scene=U04]');check('Back returns to the last overview photo',JSON.stringify(await snapshot(p))===JSON.stringify(baseline.U04));
 await enter();await p.locator('#knowledge-card>summary').click();check('Reference can collapse',!await p.locator('#cue-proof').isVisible());await p.locator('#next').click();await p.waitForSelector('[data-scene=U02]');check('Reference remains collapsed on next slide',!await p.locator('#cue-proof').isVisible());await p.locator('#knowledge-card>summary').click();
 for(const [purpose,children,topic,travel]of [['self','yes','school',''],['self','no','commute','auto'],['rent','','rent','']]){
  await enter();await setNeeds(purpose,children,topic,travel);
  check('Existing needs become private chips '+purpose+'/'+topic,await p.locator('#known-needs .known-need').count()>=2&&await p.locator('#quick-needs').isHidden()&&await client.locator('#known-needs,#needs-dialog,#cue-proof').count()===0);
  check('Corrections preserve the current slide and authoritative values '+topic,await p.locator('#lead-purpose').inputValue()===purpose&&await p.locator('#lead-topic').inputValue()===topic&&await p.locator('[data-scene=U01]').count()===1);
  for(const id of ids){await p.waitForSelector(`[data-scene=${id}]`);await client.waitForSelector(`[data-scene=${id}]`);check('No inherited variation '+topic+'/'+id,JSON.stringify(await snapshot(p))===JSON.stringify(baseline[id])&&JSON.stringify(await snapshot(client))===JSON.stringify(baseline[id]));if(id!=='U04')await p.locator('#next').click();}
 }
 await enter();await client.evaluate(()=>applyVisualAccent(1));check('Client ignores stale accent messages',JSON.stringify(await snapshot(client))===JSON.stringify(baseline.U01));
 for(const width of [1920,1440,1024,768]){await p.setViewportSize({width,height:1050});check('Overview stays within the viewport '+width,await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)&&await p.locator('.presentation-canvas').evaluate(el=>el.scrollHeight<=1001));}
 await p.setViewportSize({width:1600,height:1100});await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');
 await p.locator('#cue-proof').dblclick();await p.keyboard.press('Control+A');await p.keyboard.insertText('PRIVATE OVERVIEW REFERENCE');await p.keyboard.press('Enter');
 await p.locator('.editor-toolbar').getByRole('button',{name:'Готово',exact:true}).click();check('Reference remains editable and private',(await p.locator('#cue-proof').innerText())==='PRIVATE OVERVIEW REFERENCE'&&!(await client.locator('body').innerText()).includes('PRIVATE OVERVIEW REFERENCE'));
 check('No runtime errors',errors.length===0);console.log(JSON.stringify({passed:checks.length,errors}));
}finally{fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify({checks,errors},null,2));await browser.close();}})().catch(e=>{console.error(e);process.exit(1);});
