/* Actual main definitions, manager/client pages and real video. Publication is never written. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.LINKED_LIVE==='1',out='test-results/linked-needs'+(live?'-public':'');fs.mkdirSync(out,{recursive:true});
 const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json')),checks=[],errors=[];
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(30000);
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 let passed=false;try{
  if(!live){await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort());}
  else await c.route('https://api.github.com/**',r=>r.request().method()==='GET'?r.continue():r.abort());
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  const p=await c.newPage();await p.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene]');
  const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);for(const a of[p,q])await a.waitForSelector('#stage [data-scene="'+id+'"]')};
  const answer=n=>p.locator('#authored-answers [data-answer="'+n+'"]').click(),selected=n=>p.locator('#authored-answers [data-answer="'+n+'"]').getAttribute('aria-pressed').then(x=>x==='true');
  const modal=()=>p.locator('#all-needs').click(),save=()=>p.locator('#needs-form button[type=submit]').click(),close=()=>p.locator('#needs-close').click();
  const reset=async()=>{await modal();await p.locator('#needs-reset').click();await save()};
  await open('U01');await answer(2);check('Initial household answer fills known children',await p.locator('#lead-children').inputValue()==='yes');
  for(const id of ['U07','B06']){await open(id);check(id+' preselects the matching child story',await selected(1));}
  await modal();await p.locator('#needs-story-selections>summary').click();check('Modal uses the same derived answers',await p.locator('[data-choice-group="answer:B06"] input[value="1"]').isChecked()&&await p.locator('[data-choice-group="answer:U07"] input[value="1"]').isChecked());await close();
  await open('U07');check('Next follows the suggested infrastructure branch',await p.evaluate(()=>PresenterSlideController.navigation().next.id)==='C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65');
  await open('B06');await answer(0);check('Explicit empty selection overrides a suggestion',await selected(0)&&!await selected(1));
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await open('B06');check('Explicit opt-out survives reload',await selected(0)&&!await selected(1));
  await reset();await open('U01');await answer(2);await open('B06');check('Reset removes opt-outs so fresh needs can suggest again',await selected(1));
  await open('U01');await answer(2);check('Removing the source clears owned household',await p.locator('#lead-children').inputValue()==='');
  for(const id of ['U07','B06']){await open(id);check(id+' drops the suggestion without feedback',!await selected(1));}
  await open('U07');await answer(3);await open('U01');await answer(2);await open('U07');check('A positive manual fork choice also overrides new suggestions',await selected(3)&&!await selected(1));
  await open('U01');await answer(2);await open('U07');check('Manual story survives removal of an unrelated source',await selected(3));
  await open('U01');await answer(2);await answer(1);check('Conflicting household answers stay unset',await p.locator('#lead-children').inputValue()==='');await answer(2);check('Resolving an automatic conflict restores the sole value',await p.locator('#lead-children').inputValue()==='no');
  await reset();await open('U01');await answer(2);await open('U05');for(const a of[p,q])await a.waitForFunction(()=>{const v=document.querySelector('#stage video');return v&&!v.paused&&v.currentTime>.1});
  const handles=await Promise.all([p,q].map(a=>a.locator('#stage video').elementHandle())),clocks=await Promise.all(handles.map(h=>h.evaluate(v=>v.currentTime))),titles=await Promise.all([p,q].map(a=>a.locator('#stage h1').textContent()));
  await modal();await p.locator('#needs-children').selectOption('no');await save();await p.waitForTimeout(300);
  check('Global manual edit preserves both live video nodes and clocks',(await Promise.all(handles.map((h,i)=>h.evaluate((v,t)=>v.isConnected&&!v.paused&&v.currentTime>t,clocks[i])))).every(Boolean)&&JSON.stringify(await Promise.all([p,q].map(a=>a.locator('#stage h1').textContent())))===JSON.stringify(titles));
  await open('B06');check('Manual household no overrides conflicting earlier household yes',!await selected(1));
  await answer(1);await open('U07');check('Explicit interest in children still links the child story',await selected(1));check('Child interest does not rewrite a manual household fact',await p.locator('#lead-children').inputValue()==='no');
  await open('B06');await answer(1);await open('U07');check('Removing child interest drops its linked suggestion',!await selected(1));
  await reset();await open('U07');await answer(2);await open('B06');check('Recognized sport intent links active weekends',await selected(2));
  await open('U07');await answer(2);await open('B06');check('Owned topic is removed when its source is deselected',!await selected(2));
  await reset();await open('U01');await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования',exact:true}).fill('8378');await p.locator('.editor-dialog').getByRole('button',{name:'Продолжить',exact:true}).click();await answer(2);await p.locator('.editor-toolbar').getByRole('button',{name:'Готово',exact:true}).click();await open('B06');check('Editor-only answer preview never becomes linked meeting intent',!await selected(1)&&await p.locator('#lead-children').inputValue()==='');
  await open('U01');await answer(2);await answer(2);await open('B06');check('A real answer after preview can link again',await selected(1));
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await open('U01');await answer(2);await open('B06');check('Owned defaults can still be removed after reload',!await selected(1)&&await p.locator('#lead-children').inputValue()==='');
  await reset();await modal();await p.locator('#needs-finish').selectOption('White box');await save();await open('C-1457d240-17db-4c24-9f62-4adbb125f71e');check('Known finish preselects the exact finish movie',await selected(2)&&!await selected(1)&&await p.evaluate(()=>PresenterSlideController.navigation().next.id)==='C-8b625ad7-d90d-5367-a3a1-b5c55dc96031');
  check('Client never exposes needs controls',await q.locator('#authored-needs,#needs-dialog,#known-needs').count()===0);check('No runtime exceptions',errors.length===0);passed=true;
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({live,passed,checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
