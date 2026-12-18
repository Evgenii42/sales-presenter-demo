const TEST_URL=process.env.PROTOTYPE_URL||'http://127.0.0.1:1315/?demo=1';
const RESULTS_DIR=require('node:path').resolve(process.env.RESULT_DIR||'test-results/layout');require('node:fs').mkdirSync(RESULTS_DIR,{recursive:true});
const {chromium}=require('playwright');const fs=require('node:fs');const path=require('node:path');
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')());try{
 const ctx=await browser.newContext({viewport:{width:1440,height:944}});const p=await ctx.newPage();await p.goto(TEST_URL);await p.waitForSelector('[data-scene]');const checks=[];function check(name,ok,data){checks.push({name,ok,data});if(!ok)throw Error(name+JSON.stringify(data))}
 // ResizeObserver settles the initial 4px divider shift before taking drag coordinates.
 await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
 let bounds=await p.locator('#pane-divider').boundingBox();await p.mouse.move(bounds.x+4,bounds.y+120);await p.mouse.down();await p.mouse.move(bounds.x-130,bounds.y+120,{steps:10});await p.mouse.up();const changed=await p.locator('#pane-divider').getAttribute('aria-valuenow');check('Pointer resize',Number(changed)<50,changed);
 await p.reload();await p.waitForSelector('[data-scene]');await p.waitForFunction(value=>document.querySelector('#pane-divider').getAttribute('aria-valuenow')===value,changed);check('Width survives reload',await p.locator('#pane-divider').getAttribute('aria-valuenow')===changed);
 await p.locator('#pane-divider').focus();await p.keyboard.press('Home');let tools=await p.locator('.tools').boundingBox();check('Minimum manager width',tools.width>=459.5,tools.width);await p.keyboard.press('End');let preview=await p.locator('.client-preview').boundingBox();check('Minimum client width',preview.width>=459.5,preview.width);await p.locator('#pane-divider').dblclick();
 check('Only the working edition is exposed',await p.locator('select#copy-edition').count()===0&&await p.locator('#compare-copy').isHidden());

 await p.setViewportSize({width:390,height:844});await p.locator('#scene-menu>summary').click();const menuBounds=await p.locator('#stage-outline').boundingBox();check('Mobile menu stays in viewport',menuBounds.x>=0&&menuBounds.x+menuBounds.width<=390,menuBounds);await p.keyboard.press('Escape');
 const client=await ctx.newPage();await client.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await client.waitForSelector('[data-scene]');const imgs=await client.locator('img').evaluateAll(imgs=>imgs.map(e=>({src:e.getAttribute('src'),width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,loaded:e.complete&&e.naturalWidth>0})));check('Client assets load',imgs.every(e=>e.loaded),imgs);
 await client.screenshot({path:path.join(RESULTS_DIR,'client-intro.png')});
 const header=await p.locator('.bar').boundingBox();await p.setViewportSize({width:1440,height:944});check('Desktop header height 84px',Math.abs((await p.locator('.bar').boundingBox()).height-84)<1);
 fs.writeFileSync(path.join(RESULTS_DIR,'extra-verification.json'),JSON.stringify({checks},null,2));console.log(JSON.stringify({passed:checks.length,checks},null,2));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
