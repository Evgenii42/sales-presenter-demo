/* Candidate fixtures are explicit; live mode reads real public document/media. No publication writes. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.KATYA_PILOT_LIVE==='1',out='outputs/katya-pilot-refresh';
 const plan=JSON.parse(fs.readFileSync(out+'/plan.json')),doc=JSON.parse(execFileSync('git',['show',plan.main+':presentation-edits.json'])),old=JSON.parse(execFileSync('git',['show',plan.katyaBefore+':workspaces/katya/presentation-edits.json'])),registry=JSON.parse(fs.readFileSync('workspace-registry.json'));
 fs.mkdirSync('work/katya-pilot',{recursive:true});
 const base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1442/';
 const checks=[],errors=[],check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 const b=await chromium.launch(require('./browser-options.cjs')());
 async function context(fixture){
  const c=await b.newContext({viewport:{width:1366,height:900},acceptDownloads:true});c.setDefaultTimeout(45000);
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  await c.route('https://api.github.com/**',r=>fixture?r.abort():r.request().method()==='GET'?r.continue():r.abort());
  if(fixture){
   await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));
   await c.route('**/workspaces/katya/presentation-edits.json*',r=>r.fulfill({json:fixture(),headers:{'X-Presenter-Test-Fixture':'1'}}));
   await c.route('https://raw.githubusercontent.com/**/media/**',r=>{const path='media/'+decodeURIComponent(new URL(r.request().url()).pathname.split('/media/')[1]);assert.ok(!path.includes('..')&&fs.existsSync(path));return r.fulfill({path})});
  }
  return c;
 }
 const ready=p=>p.waitForSelector('#editor-entry:not([disabled])');
 const scene=(p,id)=>p.waitForSelector('#stage [data-scene="'+id+'"]');
 async function enable(p){await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования',exact:true}).fill('8378');await p.locator('.editor-dialog').getByRole('button',{name:'Продолжить',exact:true}).click();await p.locator('.editor-toolbar').waitFor({state:'visible'})}
 async function edit(p,text){await p.locator('.editor-toolbar').getByRole('button',{name:'Тексты',exact:true}).click();await p.locator('.editor-dialog [data-text-key="manager-cue"]').fill(text);await p.locator('.editor-dialog').getByRole('button',{name:'Сохранить',exact:true}).click();await p.waitForFunction(t=>document.querySelector('#cue').textContent===t,text)}
 try{
  const c=await context(live?null:()=>doc),p=await c.newPage();await p.goto(base+'?demo=1&workspace=katya&verify='+Date.now());await ready(p);
  check('Katya retains her existing branch and normal editor',await p.evaluate(()=>PresenterWorkspace.valid&&PresenterWorkspace.id==='katya'&&PresenterWorkspace.ref==='codex/edit/katya'));
  check('Complete pilot document and graphs validate',await p.evaluate(d=>{PresenterEditsModel(PresenterImages).validateDoc(d);return true},doc));
  await p.evaluate(()=>PresenterSlideController.open('P01'));await scene(p,'P01');
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,'P01');
  check('Client remains in Katya workspace',new URL(q.url()).searchParams.get('workspace')==='katya');
  check('Clean main opening applied in both windows',(await Promise.all([p,q].map(w=>w.locator('#stage [data-scene-intro],#stage [data-scene-context]').allTextContents()))).every(a=>a.every(t=>!t.trim())));
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);for(const w of[p,q])await scene(w,id)};
  await open('U01');await p.locator('#authored-answers [data-answer="2"]').click();await open('B06');
  check('Children need propagates to Katya next-block default',await p.locator('#authored-answers [data-answer="1"]').getAttribute('aria-pressed')==='true');
  const movies=['E01.4','E04.1','C-ddaf33da-1f4d-5c89-a43b-6a3653c1e6b3','C-8b625ad7-d90d-5367-a3a1-b5c55dc96031','C-3398c474-79c1-5899-86b0-cb361f12b130','C-611a4a8c-f423-5f57-b22a-dd9e4225a110'];
  for(const id of movies){
   await open(id);for(const w of[p,q])await w.waitForFunction(()=>{const v=document.querySelector('#stage .scene-frame>video');return v?.readyState>=3&&!v.paused&&v.currentTime>0});
   const state=await Promise.all([p,q].map(w=>w.evaluate(()=>{const v=document.querySelector('#stage .scene-frame>video');return{src:v.dataset.editorMediaSrc,w:v.videoWidth,h:v.videoHeight,loop:v.loop}})));
   const expected=doc.scenes['$slide:'+id]?.images?.hero?.src||Object.entries(doc.scenes).find(([key,r])=>{if(!key.startsWith('['))return false;const k=JSON.parse(key);return k[1]===id&&r.images?.hero?.src?.endsWith('.webm')})?.[1].images.hero.src;
   check(id+' new pilot movie plays in both Katya windows',state.every(s=>s.src===expected&&s.w>0&&s.h>0&&!s.loop));
   check(id+' manager controls stay private',await p.locator('[data-media-play]').count()>0&&await q.locator('[data-media-play],video[controls]').count()===0);
  }
  await open('U05');for(const w of[p,q])await w.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.currentTime>.1});
  const handles=await Promise.all([p,q].map(w=>w.locator('#stage video').elementHandle())),clocks=await Promise.all(handles.map(h=>h.evaluate(v=>v.currentTime)));
  await p.locator('#authored-answers [data-answer="1"]').click();await p.waitForTimeout(300);
  check('Katya choice preserves both current video nodes and clocks',(await Promise.all(handles.map((h,i)=>h.evaluate((v,t)=>v.isConnected&&v.currentTime>=t,clocks[i])))).every(Boolean));
  await open('P01');const clientBefore=await q.locator('#stage').textContent();await enable(p);
  const note='"Комментарий Кати: проверка обновленного пилота"',updated=await p.locator('#cue').textContent()+'\n'+note;await edit(p,updated);
  check('Quoted feedback uses ordinary manager text',await p.locator('#cue').textContent()===updated);
  check('Quoted manager feedback stays private',await q.locator('#stage').textContent()===clientBefore&&!(await q.locator('body').textContent()).includes(note));
  await p.locator('.editor-toolbar summary').filter({hasText:'Файл и сброс'}).click();const dl=p.waitForEvent('download');await p.getByRole('button',{name:'Скачать JSON',exact:true}).click();const file='work/katya-pilot/'+(live?'public':'candidate')+'-synthetic-export.json';await(await dl).saveAs(file);
  check('Quoted feedback exports without publication',Object.values(JSON.parse(fs.readFileSync(file)).scenes).some(r=>r.fields?.['manager-cue']?.includes(note)));
  await p.reload();await ready(p);await enable(p);await p.waitForFunction(t=>document.querySelector('#cue').textContent===t,updated);check('Saved Katya feedback survives reload',true);
  await p.locator('.editor-toolbar').getByRole('button',{name:'Готово',exact:true}).click();
  const final=await c.newPage();await final.goto(base+'?demo=1&workspace=final');await ready(final);check('Main is isolated from Katya synthetic feedback',!(await final.locator('#cue').textContent()).includes(note));
  await c.close();
  if(!live){
   let version=old;const recovery=await context(()=>version),r=await recovery.newPage();await r.goto(base+'?demo=1&workspace=katya');await ready(r);await enable(r);await r.evaluate(()=>PresenterSlideController.open('P01'));await scene(r,'P01');
   const note='"Сохраненный черновик до обновления пилота"';await edit(r,await r.locator('#cue').textContent()+'\n'+note);
   version=doc;await r.reload();await ready(r);const key=await r.evaluate(()=>PresenterWorkspace.key('samolet.presenter.edits.v2'));
   await r.waitForFunction(({key,note})=>{const s=localStorage.getItem(key+'.previous');return s&&Object.values(JSON.parse(s).scenes).some(r=>r.fields?.['manager-cue']?.includes(note))},{key,note});
   const archive=await r.evaluate(k=>JSON.parse(localStorage.getItem(k+'.previous')),key);check('Changed base archives a complete saved old draft',archive.recovery?.completeBase===true&&Object.keys(archive.scenes).length>=Object.keys(old.scenes).length);
   await enable(r);await r.locator('.editor-toolbar summary').filter({hasText:'Файл и сброс'}).click();const dl=r.waitForEvent('download');await r.locator('#editor-previous').click();await(await dl).saveAs('work/katya-pilot/recovered-synthetic-draft.json');
   check('Old quoted feedback remains downloadable',Object.values(JSON.parse(fs.readFileSync('work/katya-pilot/recovered-synthetic-draft.json')).scenes).some(r=>r.fields?.['manager-cue']?.includes(note)));
   check('New base loads after archiving old draft',(await r.locator('#stage [data-scene-intro],#stage [data-scene-context]').allTextContents()).every(t=>!t.trim()));await recovery.close();
  }
  check('No browser exceptions',errors.length===0);
 }finally{await b.close();fs.writeFileSync(out+'/'+(live?'public':'candidate')+'-browser.json',JSON.stringify({live,checks,errors},null,2)+'\n')}
})().catch(e=>{console.error(e);process.exitCode=1});
