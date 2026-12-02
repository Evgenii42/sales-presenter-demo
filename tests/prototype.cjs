const TEST_URL=process.env.PROTOTYPE_URL||'http://127.0.0.1:1315/?demo=1';
const RESULTS_DIR=require('node:path').resolve(process.env.RESULT_DIR||'test-results/prototype');require('node:fs').mkdirSync(RESULTS_DIR,{recursive:true});
const {chromium}=require('playwright');const fs=require('node:fs');const path=require('node:path');
(async()=>{
 const browser=await chromium.launch(require('./browser-options.cjs')());
 const context=await browser.newContext({viewport:{width:1440,height:944},deviceScaleFactor:1});
 const resultsDir=process.env.RESULT_DIR||RESULTS_DIR;fs.mkdirSync(resultsDir,{recursive:true});
 const target=process.env.PROTOTYPE_URL||TEST_URL;
 const page=await context.newPage();const errors=[],checks=[],failedRequests=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400&&r.url().startsWith(new URL(target).origin))failedRequests.push([r.status(),r.url()])});
 const check=(name,ok,details)=>{checks.push({name,ok,details});if(!ok)throw Error(name+': '+JSON.stringify(details))};
 const scene=()=>page.locator('#stage [data-scene]').getAttribute('data-scene');
 const screenshot=async name=>{
   await page.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(img=>img.complete&&img.naturalWidth>0),undefined,{timeout:30000});
   await page.screenshot({path:path.join(resultsDir,name+'.png')});
 };
 await page.goto(target);await page.waitForSelector('[data-scene]');
 check('Intro loads',await scene()==='P01');
 const client=await context.newPage();await client.goto(await page.locator('#client-link').getAttribute('href').then(h=>new URL(h,page.url()).href));await client.waitForSelector('[data-scene]');
 check('Two-window initial sync',await client.locator('[data-scene]').getAttribute('data-scene')==='P01');
 await screenshot('manager-intro');
 await page.locator('#next').click();await page.waitForSelector('[data-scene=P04]');
 await page.locator('#lead-purpose').selectOption('self');await page.locator('#lead-children').selectOption('yes');await page.locator('#lead-topic').selectOption('school');await screenshot('manager-intake');
 await page.locator('#manager-notes > summary').click();await page.locator('#confirmed').fill('PRIVATE MANAGER NOTE');
 await client.waitForSelector('[data-scene=P04]');check('Manager-only privacy',!(await client.locator('body').innerText()).includes('PRIVATE MANAGER NOTE')&&await client.locator('textarea, #cue, #lead-purpose').count()===0);
 check('Captions remain visible',await client.locator('.frame-note:visible').count()>0);
 await page.locator('#next').click();await page.waitForSelector('[data-scene=P02]');await screenshot('manager-company');await page.locator('#next').click();await page.locator('#project-hub[open]').waitFor();await screenshot('project-hub');
 console.log('Hub buttons',await page.locator('#hub-projects button').allTextContents());
 await page.locator('#hub-projects button').first().click();await page.waitForSelector('[data-scene=U01]');await screenshot('manager-project');
 await page.locator('#pane-divider').focus();await page.keyboard.press('ArrowLeft');const ratio=Number(await page.locator('#pane-divider').getAttribute('aria-valuenow'));check('Keyboard pane resize',ratio<50,ratio);
 await page.locator('#pane-divider').dblclick();
 await page.locator('#chapters [data-chapter="U05"]').click();await page.waitForSelector('[data-scene=U05]');
 console.log('Visual choices',await page.locator('#visual-options button').allTextContents());
 const transportChoices=page.locator('#visual-options button');
 await transportChoices.last().click();const lastTitle=await page.locator('#stage h1').innerText();await transportChoices.nth(1).click();const otherTitle=await page.locator('#stage h1').innerText();check('Transport changes narrative',lastTitle!==otherTitle,{lastTitle,otherTitle});
 const branches=page.locator('#branch-options button');if(await branches.count()){await branches.first().click();check('Branch opens',!(await scene()).startsWith('U'));await page.locator('#back').click();}
 await screenshot('manager-route');
 await page.locator('#chapters .chapter[data-chapter="U15"]').click();
 for(let step=0;step<8&&await scene()!=='U09';step++)await page.locator('#next').click();
 await page.waitForSelector('[data-scene=U09]');await screenshot('manager-life');
 if(await page.locator('#layout-library').isVisible()){await page.locator('#layout-library').evaluate(e=>e.open=true);await page.locator('#layout-library-life').click();await page.waitForSelector('[data-scene=U10]');check('Layout to life scenario',await scene()==='U10');}
 await page.locator('#chapters [data-chapter="B09"]').click();await page.locator('#scene-menu > summary').click();await page.locator('#stage-outline summary').filter({hasText:'Сравнение'}).click();await page.locator('#stage-outline [data-stage-scene="U17"]').click();await page.waitForSelector('[data-scene=U17]');
 await page.locator('#next').click();await page.locator('#next').click();await page.waitForSelector('[data-scene=U19]');await screenshot('manager-selection');
 await client.waitForSelector('[data-scene=U19]');await client.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(img=>img.complete&&img.naturalWidth>0));await client.screenshot({path:path.join(resultsDir,'client-selection.png')});
 await page.locator('#presentation-menu summary').first().click();check('Rehearsal opens',await page.locator('#practice').isVisible());await page.keyboard.press('Escape');check('Escape closes menu',!(await page.locator('#presentation-menu').getAttribute('open'))&&!(await page.locator('#practice').isVisible()));
 for(const [w,h] of [[1920,1080],[1366,768],[1024,768],[768,1024],[390,844]]){
   await page.setViewportSize({width:w,height:h});await page.waitForTimeout(100);
   const geometry=await page.evaluate(()=>({viewport:innerWidth,scroll:document.documentElement.scrollWidth,tools:document.querySelector('.tools').getBoundingClientRect().width,preview:document.querySelector('.client-preview').getBoundingClientRect().width,nav:document.querySelectorAll('#chapters button').length}));
   check('No page overflow '+w,geometry.scroll<=w,geometry);check('Visible navigation labels '+w,await page.locator('#chapters b').first().isVisible());await screenshot('responsive-'+w);
 }
 check('No script errors',errors.length===0,errors);check('No missing local assets',failedRequests.length===0,failedRequests);
 fs.writeFileSync(path.join(resultsDir,'verification.json'),JSON.stringify({createdAt:new Date().toISOString(),target,checks,errors,failedRequests},null,2));
 console.log(JSON.stringify({passed:checks.length,checks},null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
