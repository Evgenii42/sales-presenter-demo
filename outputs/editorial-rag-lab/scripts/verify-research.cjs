const {createRequire}=require('node:module'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const runtime=createRequire('C:/Users/ZEA/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/package.json');
const {chromium}=runtime('playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'iterations/v4/qa');fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 try{
  const page=await browser.newPage({viewport:{width:1600,height:1050}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:8777');
  await page.waitForFunction(()=>document.querySelector('#brief-count').textContent==='6'&&document.querySelectorAll('.variant').length===2);
  assert.equal(await page.locator('#runs').textContent(),'12');assert(!(await page.locator('#variants').innerText()).includes('Kimi'));
  await page.locator('#reveal').check();await page.waitForFunction(()=>document.querySelector('#variants').textContent.includes('инструкция R1'));
  await page.locator('#reveal').uncheck();await page.locator('#brief').selectOption('K06');await page.waitForFunction(()=>document.querySelector('#brief-text').textContent.includes('велосипеда'));
  await page.locator('.select').first().click();assert(await page.locator('#save').isEnabled());
  // No fake human votes are submitted.
  await page.locator('[data-tab=report]').click();assert.equal(await page.locator('.scoretable tbody tr').count(),12);
  assert((await page.locator('#report-content').innerText()).includes('рост ее чисел сам по себе не является улучшением текста'));
  assert((await page.locator('#report-content').innerText()).includes('12 оценок означают 6 текстов'));
  await page.screenshot({path:path.join(out,'validation-reviews.png'),fullPage:true});
  await page.locator('details summary').click();assert((await page.locator('#report-content').innerText()).includes('Порог исходной процедуры: не пройден'));
  await page.setViewportSize({width:720,height:1000});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.locator('[data-tab=compare]').click();await page.screenshot({path:path.join(out,'validation-narrow.png'),fullPage:true});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.setViewportSize({width:1600,height:1050});await page.locator('#brief').selectOption('K01');await page.waitForSelector('.variant');await page.screenshot({path:path.join(out,'validation-comparison.png'),fullPage:true});
  await page.locator('#dataset').selectOption('v1');await page.waitForFunction(()=>document.querySelectorAll('.variant').length===4);assert.equal(await page.locator('#runs').textContent(),'96');
  await page.locator('#dataset').selectOption('v3-fresh');await page.waitForFunction(()=>document.querySelector('#brief-count').textContent==='4'&&document.querySelectorAll('.variant').length===2);
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({date:new Date().toISOString(),passed:['six_heldout_briefs','twelve_finished_copies','blind_variants','source_reveal','change_brief','choose_without_save','two_review_procedures_separate','six_times_two_not_twelve_independent_stories','legacy_failure_visible','720px_no_overflow','old_96_outputs_retained','v3_pilot_accessible','no_browser_errors'],human_votes_created:0},null,2));
  console.log('Research UI passed');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
