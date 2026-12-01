const {createRequire}=require('node:module');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const requireRuntime=createRequire('C:/Users/ZEA/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/package.json');
const {chromium}=requireRuntime('playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'iterations/v3/qa');fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 try{
 const page=await browser.newPage({viewport:{width:1600,height:1050}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:8777');
 await page.waitForFunction(()=>document.querySelectorAll('.variant').length===2);
 assert.equal(await page.locator('#brief-count').textContent(),'4');assert.equal(await page.locator('#runs').textContent(),'8');
 assert(!(await page.locator('#variants').innerText()).includes('Gemini'));
 await page.locator('#reveal').check();await page.waitForFunction(()=>document.querySelector('#variants').textContent.includes('план сцены'));
 await page.locator('#reveal').uncheck();await page.locator('.select').first().click();assert(await page.locator('#save').isEnabled());
 // Deliberately do not save: QA is not a vote from a human editor.
 await page.locator('#dataset').selectOption('v3-development');
 await page.waitForFunction(()=>document.querySelector('#brief-count').textContent==='12'&&document.querySelectorAll('.variant').length===3);
 await page.locator('#group').selectOption('experiment');await page.locator('#reveal').check();
 await page.waitForFunction(()=>document.querySelector('#variants').textContent.includes('руководство и RAG'));
 assert.equal(await page.locator('.variant').count(),3);
 await page.locator('#group').selectOption('editorial');await page.waitForFunction(()=>document.querySelector('#variants').textContent.includes('двух внешних ревью'));
 await page.locator('#dataset').selectOption('v1');await page.waitForFunction(()=>document.querySelectorAll('.variant').length===4);
 assert.equal(await page.locator('#runs').textContent(),'96');
 await page.locator('[data-tab=library]').click();assert.equal(await page.locator('#cards .card').count(),67);
 await page.locator('#kind').selectOption('public_example');assert.equal(await page.locator('#cards .card').count(),11);
 await page.locator('#kind').selectOption('original_demo');assert.equal(await page.locator('#cards .card').count(),24);
 await page.locator('#kind').selectOption('source_analysis');assert.equal(await page.locator('#cards .card').count(),7);
 await page.locator('[data-tab=search]').click();await page.locator('#search-button').click();
 await page.waitForSelector('#search-results .card',{timeout:90000});const n=await page.locator('#search-results .card').count();assert(n>0&&n<=2);
 const abstention=await page.request.get('http://127.0.0.1:8777/api/search?q=маркетинговая%20история&format=unsupported-test-format');assert.equal((await abstention.json()).selected.length,0);
 await page.locator('[data-tab=report]').click();assert.equal(await page.locator('.scoretable tbody tr').count(),4);
 await page.locator('[data-tab=compare]').click();await page.locator('#dataset').selectOption('v3-fresh');
 await page.waitForFunction(()=>document.querySelectorAll('.variant').length===2);await page.locator('#reveal').uncheck();
 await page.screenshot({path:path.join(out,'fresh-comparison.png'),fullPage:true});
 await page.locator('[data-tab=report]').click();assert.equal(await page.locator('.scoretable tbody tr').count(),4);
 await page.screenshot({path:path.join(out,'fresh-review.png'),fullPage:true});
 await page.setViewportSize({width:720,height:1000});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.locator('[data-tab=compare]').click();assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.screenshot({path:path.join(out,'fresh-narrow.png'),fullPage:true});
 const rejection=await page.request.post('http://127.0.0.1:8777/api/review',{headers:{Origin:'https://unrelated.example','Content-Type':'application/json'},data:{preferred_key:'invalid'}});assert.equal(rejection.status(),403);
 assert.deepEqual(errors,[]);
 fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({date:new Date().toISOString(),passed:['fresh_two_blind_variants','four_fresh_briefs','eight_fresh_outputs','reveal','choose_without_save','editorial_and_experiment_groups','previous_96_outputs_retained','67_cards','11_published_examples','24_authored_demos','seven_source_analyses','role_filtered_search','unsupported_format_abstains','four_fresh_review_rows','720px_no_overflow','cross_origin_rejected','no_browser_errors'],human_votes_created:0},null,2));
 console.log('Increment UI verification passed');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
