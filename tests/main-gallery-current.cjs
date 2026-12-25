/* Review must deliver the same current files and load only the movie requested. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),manifest=require('../video-review/main/manifest.json'),decoded=require('../content/review-2026-12-25/hybrid-quality/decode-all.json'),checks=[],errors=[],requests=[];
const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name)};
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')()),page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));try{
check('Exactly the41 current decoded movie sources',manifest.videos.length===41&&manifest.revision===decoded.revision&&manifest.videos.every(r=>decoded.movies.some(m=>m.scene===r.scene&&m.src===r.source&&m.sha256===r.sha256)));
await page.goto((process.env.BASE_URL||'http://127.0.0.1:1444/')+'video-review/main/index.html');await page.locator('article').nth(40).waitFor({state:'attached'});
check('No movie loads until requested',await page.locator('video[src]').count()===0&&!requests.some(u=>/\.(webm|mp4)(?:\?|$)/.test(u)));
check('Every current movie has an individual link',await page.locator('article>a').count()===41);
for(const id of ['E01.3','C-ddaf33da-1f4d-5c89-a43b-6a3653c1e6b3']){const card=page.locator('[data-scene="'+id+'"]');await card.getByRole('button',{name:'Смотреть',exact:true}).click();await page.waitForFunction(id=>{const v=document.querySelector('[data-scene="'+id+'"] video');return v?.readyState>=2&&!v.paused&&v.currentTime>.04&&!v.error},id);check(id+' native playback with one source attached',await page.locator('video[src]').count()===1)}
await page.locator('#stage').selectOption('5');check('Filter stops the hidden movie and leaves only infrastructure',await page.locator('video[src]').count()===0&&await page.locator('article:visible').count()===10&&page.url().includes('stage=5'));
await page.reload();await page.locator('article').nth(40).waitFor({state:'attached'});check('Shareable block filter survives reload',await page.locator('article:visible').count()===10&&await page.locator('video[src]').count()===0);
check('No browser script errors',errors.length===0);
}catch(e){errors.push(e.stack||String(e));throw e}finally{const out=path.join(root,'test-results/main-gallery-current');fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({checks,errors},null,2));await browser.close();console.log(JSON.stringify({checks:checks.length,errors}));}})().catch(e=>{console.error(e);process.exitCode=1});
