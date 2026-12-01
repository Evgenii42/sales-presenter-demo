const {createRequire}=require('node:module');
const requireRuntime=createRequire('C:/Users/ZEA/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/package.json');
const {chromium}=requireRuntime('playwright');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 const page=await browser.newPage({viewport:{width:1440,height:944},deviceScaleFactor:1});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:1315/?demo=1');
 await page.waitForSelector('[data-scene]');
 await page.screenshot({path:path.join(__dirname,process.argv[2]||'baseline.png')});
 console.log(JSON.stringify({errors,scene:await page.locator('[data-scene]').getAttribute('data-scene'),title:await page.title()}));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
