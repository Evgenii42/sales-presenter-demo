/* Every active movie must start, not merely decode. Fresh meeting preserves once-per-meeting policy. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),doc=require('../presentation-edits.json'),receipt=require('../content/review-2026-12-25/arena-autoplay/receipt.json'),out=path.join(root,'test-results/all-active-autoplay'),errors=[],results=[];fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')()),c=await browser.newContext({viewport:{width:1366,height:900}});c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));try{
await c.route('https://api.github.com/**',r=>r.abort());await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
const p=await c.newPage();await p.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:1444/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
const hybridPath=path.join(root,'content/review-2026-12-25/hybrid-quality/receipt.json'),hybrids=fs.existsSync(hybridPath)?JSON.parse(fs.readFileSync(hybridPath)).movies:[];
const movies=receipt.movies.map(row=>({...row,src:hybrids.find(x=>x.scene===row.scene)?.src||row.src})).sort((a,b)=>(a.scene==='U07R'?-1:b.scene==='U07R'?1:0));for(const row of movies){
await p.evaluate(id=>PresenterSlideController.open(id),row.scene);
for(const page of[p,q]){await page.waitForSelector('#stage [data-scene="'+row.scene+'"]');await page.waitForFunction(src=>{const v=document.querySelector('#stage video');return v?.dataset.editorMediaSrc===src&&v.readyState>=2&&!v.paused&&v.currentTime>.04&&!v.error},row.src,{timeout:15000});}
const values=await Promise.all([p,q].map(w=>w.locator('#stage video').evaluate(v=>({ready:v.readyState,paused:v.paused,time:v.currentTime,loop:v.loop,error:v.error?.message||null}))));assert(values.every(v=>!v.paused&&v.time>0&&!v.loop&&!v.error));results.push({scene:row.scene,src:row.src,windows:values});console.log(row.scene,'started in both windows');
}assert.equal(results.length,41);assert.equal(errors.length,0);console.log('All active autoplay:41 movies passed');
}finally{await c.close();await browser.close();fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({results,errors},null,2))}})().catch(e=>{console.error(e);process.exitCode=1});
