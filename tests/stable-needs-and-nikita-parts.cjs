/* Real manager/client regression, using the current Nikita snapshot and local clips. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{spawn}=require('node:child_process'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'outputs/stable-needs-and-nikita-parts-2026-12-22',process.env.STABLE_NEEDS_BASELINE?'baseline':'');
fs.mkdirSync(out,{recursive:true});
const doc=JSON.parse(fs.readFileSync(path.join(root,'workspaces/nikitas/presentation-edits.json'))),checks=[],errors=[];
const check=(name,ok)=>{checks.push({name,ok:!!ok});assert(ok,name);console.log(name)};
const server=spawn(process.execPath,['tools/dev.mjs'],{cwd:root,env:{...process.env,PORT:'1315'},stdio:['ignore','pipe','pipe']});
let b;
(async()=>{
 await new Promise((resolve,reject)=>{server.stdout.on('data',d=>{if(String(d).includes('Prototype:'))resolve()});server.once('exit',code=>reject(Error('Dev server '+code)));server.stderr.on('data',d=>console.log(String(d)))});
 b=await chromium.launch(require('./browser-options.cjs')());
 const c=await b.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(15000);
 if(process.env.STABLE_NEEDS_BASELINE)await c.route('**/manager.js?*',r=>r.fulfill({body:require('node:child_process').execFileSync('git',['show','c56e10f23346e9f14d7d308472943fd7361338d1:manager.js'],{cwd:root}),contentType:'application/javascript'}));
 await c.route('**/workspace-registry.json*',r=>r.fulfill({path:path.join(root,'workspace-registry.json'),headers:{'Content-Type':'application/json','X-Presenter-Test-Fixture':'1'}}));
 await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
 await c.route('https://raw.githubusercontent.com/**/media/editor/*',r=>{
  const file=path.join(root,'media/editor',new URL(r.request().url()).pathname.split('/').pop());
  return fs.existsSync(file)?r.fulfill({path:file,contentType:file.endsWith('.webm')?'video/webm':'image/webp',headers:{'Access-Control-Allow-Origin':'*'}}):r.abort();
 });
 const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));
 await p.goto('http://127.0.0.1:1315/?demo=1&workspace=nikitas');await p.waitForSelector('#editor-entry:not([disabled])');
 const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
 async function open(id){await p.evaluate(id=>PresenterSlideController.open(id),id);for(const page of [p,q])await page.waitForSelector('#stage [data-scene="'+id+'"]');await p.waitForTimeout(100);}
 async function snapshot(page){return page.locator('#stage').evaluate(n=>({scene:n.querySelector('[data-scene]').dataset.scene,title:n.querySelector('h1').textContent,intro:n.querySelector('[data-scene-intro]')?.textContent,src:n.querySelector('.scene-frame>video,.scene-frame>img')?.src}));}
 const buttonSelector='#authored-answers [data-answer]:not([data-answer="0"]):visible,#visual-options button:not(:first-child):visible,[data-infrastructure-choice]:visible,[data-experience-choice]:visible';
 const excluded=new Set([...(doc.layout['skipped-slides']||[]),...(doc.layout['hidden-slides']||[])]);
 const forks=[...new Set(['U05','U07','B06','U15',...Object.entries(doc.scenes).filter(([k,r])=>/^\$(screen|slide):/.test(k)&&r.fields.needsMode==='question').map(([k])=>k.slice(k.indexOf(':')+1))])].filter(id=>!excluded.has(id));
 for(const id of forks){
  await open(id);const options=p.locator(buttonSelector);if(!await options.count())continue;
  if(id==='B06'){
   await p.waitForFunction(()=>document.querySelector('#stage video')?.dataset.autoReadyAt);
   const state=await p.locator('#stage video').evaluate(n=>({paused:n.paused,elapsed:performance.now()-Number(n.dataset.autoReadyAt)}));
   check('Full-download opening waits before automatic playback',state.elapsed<2000&&state.paused);
   await p.waitForFunction(()=>!document.querySelector('#stage video').paused);
   check('Opening starts two seconds after full download',await p.locator('#stage video').evaluate(n=>performance.now()-Number(n.dataset.autoReadyAt)>=1950));
  }
  const before=await Promise.all([snapshot(p),snapshot(q)]),nodes=await Promise.all([p.locator('#stage .scene-frame>video,#stage .scene-frame>img').elementHandle(),q.locator('#stage .scene-frame>video,#stage .scene-frame>img').elementHandle()]);
  for(let i=0;i<Math.min(2,await options.count());i++){await options.nth(i).click();await p.waitForTimeout(150);for(const [j,page]of [p,q].entries()){assert.deepEqual(await snapshot(page),before[j]);check(id+' answer '+i+' preserves '+(j?'client':'manager')+' visual and DOM',await nodes[j].evaluate(n=>n.isConnected));}}
 }
 await open('B06');await p.locator('#authored-answers [data-answer="0"]').click();
 const v=p.locator('#stage video');await v.waitFor();await p.waitForFunction(()=>Number.isFinite(document.querySelector('#stage video')?.duration));
 check('Opening does not loop',await v.evaluate(n=>!n.loop));
 if(await v.evaluate(n=>n.paused))await p.locator('[data-media-play]').click();
 await p.waitForFunction(()=>!document.querySelector('#stage video').paused);
 const old=await v.elementHandle(),time=await v.evaluate(n=>n.currentTime),base=await snapshot(p);
 await p.locator('#authored-answers [data-answer="1"]').click();await p.locator('#authored-answers [data-answer="5"]').click();await p.waitForTimeout(200);
 assert.deepEqual(await snapshot(p),base);check('Answer changes keep the same running video and clock',await old.evaluate((n,t)=>n.isConnected&&n.currentTime>=t,time));
 check('Two chosen needs persist',await p.locator('#authored-answers [aria-pressed=true]').count()===2);
 await p.evaluate(()=>PresenterRouteGraph.focus('B06'));await p.locator('#stage-outline [data-stage-scene="S62.1"]').click();await p.locator('#scene-menu>summary').click();await p.waitForTimeout(100);assert.deepEqual(await snapshot(p),base);assert.deepEqual(await snapshot(q),base);check('Graph need selection preserves both windows and running media',await old.evaluate(n=>n.isConnected));await p.locator('#authored-answers [data-answer="2"]').click();
 await p.locator('#all-needs').click();await p.locator('#needs-story-selections>summary').click();await p.locator('[data-choice-group="answer:B06"] input[value="2"]').check();await p.locator('#needs-form button[type=submit]').click();await p.waitForTimeout(150);assert.deepEqual(await snapshot(p),base);check('Needs dialog keeps the opening and video',await old.evaluate(n=>n.isConnected));
 await p.locator('#authored-answers [data-answer="2"]').click();
 await v.evaluate(n=>{n.currentTime=n.duration-.12;n.play()});await p.waitForFunction(()=>document.querySelector('#stage video')?.ended);await p.waitForTimeout(400);
 check('Opening stops on its final frame',await v.evaluate(n=>n.ended&&n.paused&&n.currentTime>n.duration-.1));
 const expected=['S61.1','S61.2','S61.3','S61.4','S61.5','S61.6','S65.1','S65.2','B07'];
 for(const id of expected){await p.locator('#next').click();await p.waitForSelector('#stage [data-scene="'+id+'"]');await q.waitForSelector('#stage [data-scene="'+id+'"]');if(id!=='B07'){const clip=p.locator('#stage video');await clip.waitFor();await p.waitForFunction(()=>Number.isFinite(document.querySelector('#stage video')?.duration));check(id+' is a separate contained nonlooping clip',await clip.evaluate(n=>!n.loop&&!n.controls&&n.duration<11&&n.style.objectFit==='contain'));}}
 check('Children, quiet and one common continuation follow the saved route',true);
 check('Client has no media controls',await q.locator('[data-media-play],.manager-media-controls,video[controls]').count()===0);
 await p.locator('#back').click();await p.waitForSelector('#stage [data-scene="S65.2"]');check('Back returns to the preceding episode',true);
 await open('B06');check('Selections survive the full story',await p.locator('#authored-answers [aria-pressed=true]').count()===2);
 await p.locator('#editor-entry').click();await p.getByLabel('Код редактирования',{exact:true}).fill('8378');await p.locator('dialog[open]').getByRole('button',{name:'Продолжить',exact:true}).click();await p.waitForSelector('body.editor-on');
 await p.evaluate(()=>PresenterSlideController.selectChoice(1,true));check('Explicit editor preview retains the answer-specific frame',await p.evaluate(()=>currentAccent===1));
 await p.getByRole('button',{name:'Готово',exact:true}).click();await p.waitForFunction(()=>currentAccent===0);check('Leaving the editor restores the common presentation frame',true);
 check('No runtime exceptions',errors.length===0);
})().catch(e=>{errors.push(e.stack||String(e));console.error(e.message);process.exitCode=1}).finally(async()=>{if(b)await b.close();server.kill();fs.writeFileSync(path.join(out,'browser-checks.json'),JSON.stringify({checks,errors},null,2))});
