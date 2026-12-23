/* One selected video after a static prologue. Real VP9 decode in both windows. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const out='test-results/selected-next-shared-browser';fs.mkdirSync(out,{recursive:true});const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json')),checks=[],errors=[],requests=[];
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(30000);
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 let manager,client;try{
  await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort());
  await c.addInitScript(()=>Object.defineProperty(navigator,'connection',{value:Object.assign(new EventTarget(),{saveData:false,effectiveType:'4g'})}));
  if(process.env.PREFETCH_DEBUG==='1')await c.route('**/editor.js*',r=>r.fulfill({contentType:'text/javascript',body:fs.readFileSync('editor.js','utf8').replace('nextMedia=!enabled&&publicationApplied&&selected?.eligible?',"window.prefetchTrace={enabled,publicationApplied,currentEdition,currentLiving,currentProject,selected,direct:nextHero(doc,nav?.next?.id),nav};nextMedia=!enabled&&publicationApplied&&selected?.eligible?")}));
  c.on('page',p=>{p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(r.resourceType()==='fetch'&&/\/media\//.test(r.url()))requests.push({window:p===manager?'manager':'client',url:r.url()})})});
  manager=await c.newPage();await manager.goto('http://127.0.0.1:1442/?demo=1&workspace=final');await manager.waitForSelector('#editor-entry:not([disabled])');
  client=await c.newPage();await client.goto(new URL(await manager.locator('#client-link').getAttribute('href'),manager.url()).href);await client.waitForSelector('#stage [data-scene]');
  await manager.evaluate(()=>PresenterSlideController.open('U01'));await manager.locator('#authored-answers [data-answer="2"]').click();await manager.evaluate(()=>PresenterSlideController.open('U07'));
  for(const p of[manager,client])await p.waitForSelector('#stage [data-scene="U07"]');
  const path='media/stage5/E01.3-sketch-r02-';
  await manager.waitForFunction(path=>PresenterSelectedNextMedia.snapshot().desired?.startsWith(path)&&PresenterSelectedNextMedia.snapshot().entries===1,path);
  await client.waitForFunction(()=>PresenterSelectedNextMedia.snapshot().received>=1);
  check('Lookahead chooses child movie after the static intro',await manager.evaluate(path=>PresenterSelectedNextMedia.snapshot().desired.startsWith(path),path));
  check('Only manager downloads the speculative file',await client.evaluate(()=>PresenterSelectedNextMedia.snapshot().requests===0)&&requests.filter(r=>r.url.includes('E01.3-sketch-r02-')).length===1);
  check('Warm transfer never changes current scene',await manager.locator('#stage [data-scene]').getAttribute('data-scene')==='U07'&&await client.locator('#stage [data-scene]').getAttribute('data-scene')==='U07');
  const lateWarm=await c.newPage();await lateWarm.goto(client.url());await lateWarm.waitForSelector('#stage [data-scene="U07"]');await lateWarm.waitForFunction(()=>PresenterSelectedNextMedia.snapshot().received>=1);
  check('Late client receives an already completed desired file',await lateWarm.evaluate(()=>PresenterSelectedNextMedia.snapshot().requests===0));await lateWarm.close();
  await manager.locator('#next').click();for(const p of[manager,client])await p.waitForSelector('#stage [data-scene="C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65"]');
  await manager.waitForFunction(()=>document.querySelector('#stage .scene-frame>img')?.complete);
  check('Static prologue keeps the already loaded video',await manager.evaluate(path=>PresenterSelectedNextMedia.snapshot().desired?.startsWith(path)&&PresenterSelectedNextMedia.snapshot().entries===1,path));
  await manager.locator('#next').click();for(const p of[manager,client]){await p.waitForSelector('#stage [data-scene="E01.3"]');await p.waitForFunction(()=>{const v=document.querySelector('#stage video');return v?.getAttribute('src')?.startsWith('blob:')&&!v.paused&&v.currentTime>.1})}
  check('Both windows consume the transferred Blob on explicit Next',true);
  check('No repeated download through the prologue',requests.filter(r=>r.url.includes('E01.3-sketch-r02-')).length===1);
  check('Each pool stays within its retained caps',(await Promise.all([manager,client].map(p=>p.evaluate(()=>{const s=PresenterSelectedNextMedia.snapshot();return s.entries<=2&&s.retainedBytes<=16*1024*1024})))).every(Boolean));
  const late=await c.newPage();await late.goto(client.url());await late.waitForSelector('#stage [data-scene="E01.3"]');await late.waitForFunction(()=>document.querySelector('#stage video')?.readyState>=2);
  check('A late client can still show the actual current movie',await late.locator('#stage video').evaluate(v=>!v.controls&&!v.loop));
  await late.close();await manager.evaluate(()=>PresenterSlideController.open('U05'));for(const p of[manager,client])await p.waitForFunction(()=>document.querySelector('#stage [data-scene="U05"] video')?.currentTime>.1);
  const nodes=await Promise.all([manager,client].map(p=>p.locator('#stage video').elementHandle())),clocks=await Promise.all(nodes.map(n=>n.evaluate(v=>v.currentTime)));
  await manager.locator('#authored-answers [data-answer="1"]').click();await manager.locator('#authored-answers [data-answer="0"]').click();await manager.locator('#authored-answers [data-answer="2"]').click();
  const car=Object.entries(doc.scenes).find(([k,r])=>{try{const p=JSON.parse(k);return p[1]==='T02.1'&&p[4]===0&&r.images?.hero?.kind==='video'}catch{return false}})[1].images.hero.src;
  await manager.waitForFunction(path=>PresenterSelectedNextMedia.snapshot().desired===path&&PresenterSelectedNextMedia.snapshot().entries>=1,car);await client.waitForFunction(path=>PresenterSelectedNextMedia.snapshot().desired===path&&PresenterSelectedNextMedia.snapshot().received>=1,car);
  check('Route change replaces the selected warm target',await manager.evaluate(()=>PresenterSlideController.navigation().next.id)==='T02.1');
  check('Warm packets and choice changes preserve both current movies',(await Promise.all(nodes.map((n,i)=>n.evaluate((v,t)=>v.isConnected&&!v.paused&&v.currentTime>t,clocks[i])))).every(Boolean));
  await manager.locator('[data-media-play]').click();await client.waitForFunction(()=>document.querySelector('#stage video')?.paused);
  await manager.locator('#editor-entry').click();await manager.getByRole('textbox',{name:'Код редактирования',exact:true}).fill('8378');await manager.locator('.editor-dialog').getByRole('button',{name:'Продолжить',exact:true}).click();
  await manager.waitForSelector('body.editor-on');await manager.waitForFunction(()=>PresenterSelectedNextMedia.snapshot().desired===undefined);await client.waitForFunction(()=>PresenterSelectedNextMedia.snapshot().desired===undefined);check('Editing clears speculative intent in both windows',true);
  await manager.locator('.editor-toolbar').getByRole('button',{name:'Готово',exact:true}).click();check('Manual pause survives editor exit',await manager.locator('#stage video').evaluate(v=>v.paused));
  check('No runtime exceptions',errors.length===0);
 }catch(e){errors.push(e.message);for(const [role,p]of[['manager',manager],['client',client]])if(p)try{const diagnostic=await p.evaluate(()=>({scene:document.querySelector('#stage [data-scene]')?.dataset.scene,media:[...document.querySelectorAll('#stage img,#stage video')].map(v=>({src:v.getAttribute('src'),width:v.naturalWidth,ready:v.readyState,paused:v.paused,time:v.currentTime,error:v.error?.message})),pool:PresenterSelectedNextMedia.snapshot(),nav:window.PresenterSlideController?.navigation(),common:window.PresenterSlideController?.commonMedia('E01.3'),trace:window.prefetchTrace}));fs.writeFileSync(out+'/'+role+'-diagnostic.json',JSON.stringify(diagnostic,null,2));console.log(role,JSON.stringify(diagnostic))}catch{}throw e;
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({checks,errors,requests},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
