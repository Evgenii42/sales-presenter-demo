/* Content transfer acceptance against pinned author/main inputs, then both real renderers. */
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{isDeepStrictEqual:eq}=require('node:util'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),pack=path.join(root,'content/review-2026-12-25/promote-evgenii-panel'),receipt=JSON.parse(fs.readFileSync(path.join(pack,'receipt.json'))),doc=JSON.parse(fs.readFileSync(path.join(root,'presentation-edits.json'))),out=path.join(root,'test-results/promote-evgenii-panel'),checks=[],errors=[];
fs.mkdirSync(out,{recursive:true});
const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
const git=(ref,file)=>cp.execFileSync('git',['show',ref+':'+file],{cwd:root,maxBuffer:40e6,stdio:'pipe'});
const old=JSON.parse(git(receipt.base,'presentation-edits.json')),author=JSON.parse(git(receipt.author,'workspaces/evgeniiz/presentation-edits.json'));
const allowed=new Set(receipt.changedKeys);
check('Only accepted existing records change',Object.keys(old.scenes).every(k=>allowed.has(k)||JSON.stringify(old.scenes[k])===JSON.stringify(doc.scenes[k])));
check('Exactly the declared custom common records are added',JSON.stringify(Object.keys(doc.scenes).filter(k=>!(k in old.scenes)).sort())===JSON.stringify([...receipt.addedKeys].sort()));
check('Current cursor configuration is retained',JSON.stringify(doc.scenes.$global)===JSON.stringify(old.scenes.$global)&&doc.scenes.$global.fields['presenter-pointer-size']==='10');
const layout=structuredClone(doc.layout);layout['skipped-slides']=layout['skipped-slides'].filter(x=>!receipt.addedSkips.includes(x));check('All graph definitions and other layout retained',JSON.stringify(layout)===JSON.stringify(old.layout));
const followupPath=path.join(root,'content/review-2026-12-25/hybrid-quality/receipt.json'),followups=fs.existsSync(followupPath)?JSON.parse(fs.readFileSync(followupPath)).movies:[];
check('Author content is preserved except declared autoplay and hybrid follow-ups',receipt.changedKeys.every(k=>{const expected=structuredClone(author.scenes[k]);if(k.startsWith('[')&&JSON.parse(k)[1]==='U07R'&&doc.scenes[k].fields['route-review']==='v1')expected.fields['route-review']='v1';const row=followups.find(x=>x.key===k);if(row){expected.images.hero.src=row.src;expected.fields['media-chapters-hero']=row.chapters.map(([t,title])=>`${String(Math.floor(Math.ceil(t)/60)).padStart(2,'0')}:${String(Math.ceil(t)%60).padStart(2,'0')} ${title.slice(0,50)}`).join('\n')}return eq(doc.scenes[k],expected)}));
const changedPaths=cp.execFileSync('git',['diff','--name-only',receipt.base],{cwd:root,encoding:'utf8'}).trim().split(/\r?\n/);check('Other author documents and runtime remain untouched',changedPaths.every(x=>!x.startsWith('workspaces/')&&!/\.(js|css|html)$/.test(x)));
const rows=new Map();for(const k of [...receipt.changedKeys,...receipt.addedKeys])if(k.startsWith('[')){const a=JSON.parse(k);if(a[4]===0)rows.set(a[1],{scene:a[1],key:k,...doc.scenes[k]})}
const ff='C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/';
const media=[];for(const item of receipt.assets){const local=path.join(root,item.src),bytes=fs.readFileSync(local);assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),item.sha256);assert.deepEqual(bytes,fs.readFileSync(path.join(root,'outputs/eco-bunino-hugo/static',item.src)));let imported=false;try{git(receipt.base,item.src)}catch{imported=true}if(imported&&item.src.endsWith('.webm')){const probe=JSON.parse(cp.execFileSync(ff+'ffprobe.exe',['-v','error','-show_format','-show_streams','-of','json',local]));assert.equal(probe.streams.length,1);assert.equal(probe.streams[0].codec_type,'video');assert(bytes.length<=8*1024**2);cp.execFileSync(ff+'ffmpeg.exe',['-v','error','-xerror','-i',local,'-an','-f','null','NUL'],{timeout:120000,stdio:'pipe'});media.push({src:item.src,seconds:Number(probe.format.duration),fullDecode:true})}}
check('Imported movies fully decode; exact hashes and mirrors',media.length===18);fs.writeFileSync(path.join(out,'media.json'),JSON.stringify(media,null,2));
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')()),c=await browser.newContext({viewport:{width:1366,height:900}});c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));try{
await c.route('https://api.github.com/**',r=>r.abort());await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
const p=await c.newPage();await p.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:1444/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
for(const row of rows.values()){
await p.evaluate(id=>PresenterSlideController.open(id),row.scene);
for(const page of[p,q]){
await page.waitForSelector('#stage [data-scene="'+row.scene+'"]');
if(row.fields?.title)await page.waitForFunction(title=>document.querySelector('#stage h1')?.textContent.trim()===title,row.fields.title);
const src=row.images?.hero?.src;
if(src?.endsWith('.webm'))await page.waitForFunction(src=>{const v=document.querySelector('#stage video');return v&&v.dataset.editorMediaSrc===src&&v.readyState>=2&&!v.error},src,{timeout:30000});
else if(src)await page.waitForFunction(src=>Array.from(document.querySelectorAll('#stage img')).some(i=>i.getAttribute('src')===src&&i.complete&&i.naturalWidth>0),src);
}
check('Both windows use accepted '+row.scene,true);
}
await p.evaluate(()=>PresenterSlideController.open('U05'));for(const page of[p,q])await page.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);
await p.locator('[data-media-replay]').click();await p.waitForFunction(()=>!document.querySelector('#stage video').paused&&document.querySelector('#stage video').currentTime>.1);
const handles=await Promise.all([p,q].map(w=>w.locator('#stage video').elementHandle())),times=await Promise.all(handles.map(h=>h.evaluate(v=>v.currentTime)));
await p.locator('#authored-answers [data-answer]').first().click();check('Choosing a future branch keeps both video nodes and clocks',(await Promise.all(handles.map((h,i)=>h.evaluate((v,t)=>v.isConnected&&v.currentTime>=t-.1,times[i])))).every(Boolean));
await p.evaluate(()=>PresenterSlideController.open('U07R'));for(const page of[p,q])await page.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);check('Arena is a shared infrastructure ending',await p.locator('#stage h1').innerText()==='На коньки — в «Самолет Арену»');
await p.evaluate(()=>PresenterSlideController.open('B06'));for(const a of await p.locator('#authored-answers [data-answer]').all())if(await a.getAttribute('aria-pressed')!=='true')await a.click();check('Arena duplicate absent from courtyard strip',await p.locator('#block-navigation [data-scene="S62.4"]').count()===0&&doc.layout['skipped-slides'].includes('S62.4'));
await q.reload();await q.waitForSelector('#stage [data-scene="B06"]');check('Reloaded client recovers current scene',true);check('Cursor controls still available and private',await p.locator('#live-ink-tools').count()===1&&await q.locator('#live-ink-tools').count()===0);check('No JavaScript errors',errors.length===0);
}finally{await c.close();await browser.close();fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({checks,errors},null,2))}})().catch(e=>{console.error(e);process.exitCode=1});
