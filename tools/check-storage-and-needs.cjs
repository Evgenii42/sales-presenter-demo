const{chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const out='outputs/storage-and-needs-2026-12-16',audit=JSON.parse(fs.readFileSync(out+'/change.json','utf8')),doc=JSON.parse(fs.readFileSync('presentation-edits.json','utf8')),live=!!process.env.STORAGE_PUBLIC,checks=[],errors=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1100}}),target='https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.35.2';
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 if(!live){await c.route(u=>u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'),r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));for(const asset of audit.assets)await c.route(u=>u.pathname.endsWith('/'+asset.path),r=>r.fulfill({body:fs.readFileSync(asset.path),contentType:'image/webp'}));}
 const scene=async(p,id)=>{await p.waitForSelector(`#stage [data-scene="${id}"]`);await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));};
 const select=async(p,n)=>p.locator(`#authored-answers [data-answer="${n}"]`).click();
 const selected=async(p,n)=>await p.locator(`#authored-answers [data-answer="${n}"]`).getAttribute('aria-pressed')==='true';
 const source=audit.changes[audit.activeKey].after;
 try{
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(target);await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="3"]').click();await scene(p,'U01');
  // Empty answers must not block any frame, including the inserted final slide.
  for(const id of ['U01','U02','U03','U04',audit.id]){await scene(p,id);await p.locator('#next').click();}await scene(p,'U05');check('Five frames work without required answers',true);
  await p.locator('#chapters [data-story-stage="3"]').click();await scene(p,'U01');
  await p.locator('#all-needs').click();await p.locator('#needs-purpose').selectOption('self');await p.locator('#needs-dialog button[type=submit]').click();
  const title=await p.locator('#stage h1').textContent(),photo=await p.locator('#stage .scene-frame img').getAttribute('src');
  check('Family choices visible',await p.locator('#authored-question').textContent()==='Кто будет жить в квартире?');await select(p,2);
  check('Family answer highlighted and fills children',await selected(p,2)&&await p.locator('#lead-children').inputValue()==='yes');
  check('Family selection keeps brand content',await p.locator('#stage h1').textContent()===title&&await p.locator('#stage .scene-frame img').getAttribute('src')===photo&&await p.locator('#stage .annotation-layer [data-object]').count()===4);
  await p.locator('#next').click();await scene(p,'U02');check('Forest keeps known needs',await p.locator('#authored-needs').isHidden()&&await p.locator('#known-needs').innerText().then(x=>x.includes('С детьми')));
  await p.locator('#next').click();await scene(p,'U03');check('School question matches school frame',await p.locator('#authored-question').textContent()==='Дети ходят в школу или сад? Какой класс и группа?');await select(p,1);check('Daycare selected',await selected(p,1));
  await p.locator('#next').click();await scene(p,'U04');check('Sport question matches leisure frame',await p.locator('#authored-question').textContent()==='Важны ли занятия спортом рядом с домом?');await select(p,2);check('Sport selected',await selected(p,2));
  check('Next preview names storage slide',await p.locator('#next-slide-preview').innerText().then(x=>x.includes(source.fields.title)));
  await p.locator('#next').click();await scene(p,audit.id);
  check('Storage is still stage three',await p.locator('#chapters [data-story-stage="3"]').getAttribute('aria-current').then(x=>x==='step'||x==='true').catch(()=>false)||await p.locator('#chapters [data-story-stage="3"]').evaluate(el=>el.className.includes('active')||el.closest('li')?.className.includes('active')));
  const menuIds=await p.locator('#stage-outline [data-stage-scene]').evaluateAll(nodes=>nodes.map(n=>n.dataset.stageScene));
  check('Stage menu contains all five slides and route exit',JSON.stringify(menuIds.filter(id=>id!=='U05').sort())===JSON.stringify(['U01','U02','U03','U04',audit.id].sort())&&menuIds.includes('U05'));
  const exact=async()=>await p.locator('#stage h1').textContent()===source.fields.title&&await p.locator('#cue').textContent()===source.fields['manager-cue']&&JSON.stringify(await p.locator('#stage .frame-note>span').allTextContents())===JSON.stringify(source.captions.map(x=>x.text));
  check('Exact Nikita storage content',await exact());
  await select(p,3);await select(p,2);check('Multiple mandatory conditions highlighted',await selected(p,3)&&await selected(p,2));check('Choice keeps exact storage content',await exact());
  await p.locator('#all-needs').click();
  const choice=(id,n)=>p.locator(`[data-choice-scene="${id}"] input[value="${n}"]`);
  check('All choices synchronized to main dialog',await choice('U01',2).isChecked()&&await choice('U03',1).isChecked()&&await choice('U04',2).isChecked()&&await choice(audit.id,3).isChecked()&&await choice(audit.id,2).isChecked());
  const topic=label=>p.locator('#needs-dialog label').filter({hasText:new RegExp('^'+label+'$')}).locator('input[name=topics]');
  check('Needs include daycare sport storage and parking',await topic('Детский сад').isChecked()&&await topic('Спорт').isChecked()&&await topic('Места для хранения').isChecked()&&await p.locator('#needs-dialog input[name=topics][value=parking]').isChecked());
  check('Storage answer does not add repair',!await topic('Готовность к въезду').isChecked());await p.locator('#needs-close').click();
  const q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await scene(q,audit.id);
  check('Client loads storage photo and captions',await q.locator('#stage .scene-frame img').getAttribute('src').then(s=>s.includes(audit.assets[0].path))&&JSON.stringify(await q.locator('#stage .frame-note>span').allTextContents())===JSON.stringify(source.captions.map(x=>x.text)));
  check('Manager choices stay private',!await q.locator('body').innerText().then(s=>s.includes(source.fields['manager-cue'])||s.includes('Что обязательно, чтобы вариант имел смысл смотреть?')));
  for(const[name,page]of[['manager',p],['client',q]])await page.screenshot({path:`${out}/${live?'public':'candidate'}-${name}.png`,fullPage:true});
  await p.locator('#back').click();await scene(p,'U04');check('Back returns to leisure with selected sport',await selected(p,2));await p.locator('#next').click();await scene(p,audit.id);check('Conditions survive back and forward',await selected(p,3)&&await selected(p,2));await p.locator('#next').click();await scene(p,'U05');check('Storage leads to routes',true);await p.locator('#back').click();await scene(p,audit.id);check('Back from routes returns to storage',await selected(p,2)&&await selected(p,3));
  await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="3"]').click();await scene(p,'U01');check('Family survives reload',await selected(p,2));
  for(const id of ['U01','U02','U03','U04']){await scene(p,id);await p.locator('#next').click();}await scene(p,audit.id);check('Multiple conditions survive reload',await selected(p,2)&&await selected(p,3));
  check('No runtime exceptions',!errors.length);console.log(JSON.stringify({live,count:checks.length,checks,errors}));
 }catch(e){errors.push(e.message);const pages=c.pages();if(pages[0]){fs.writeFileSync(`${out}/last-failed-outline.html`,await pages[0].locator('#stage-outline').evaluate(el=>el.outerHTML));await pages[0].screenshot({path:`${out}/last-failed-screen.png`,fullPage:true});}throw e;}finally{fs.writeFileSync(`${out}/${live?'public':'candidate'}-checks.json`,JSON.stringify({live,checks,errors},null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
