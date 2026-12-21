/* Local main-only fixture. Does not publish or alter any authored JSON. */
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
(async()=>{
 const root=path.resolve(__dirname,'..'),out=path.join(root,'outputs/selection-closing-implementation-2026-12-21');fs.mkdirSync(out,{recursive:true});
 const closing='C-739c4453-fb56-4517-9e55-b37bc71ec3b9',doc=JSON.parse(fs.readFileSync(path.join(root,'presentation-edits.json'))),checks=[],errors=[];
 doc.scenes.$global.fields['meeting-closing-enabled']='yes';doc.scenes['$slide:'+closing]={fields:{title:'Ваш следующий шаг — своя квартира',stage:'9',position:'first',after:'',role:'meeting-closing',needsMode:'none'},objects:[]};
 const check=(name,ok)=>{checks.push({name,ok:!!ok});if(!ok)throw Error(name);console.log(name,true)};
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1500,height:1000}});c.setDefaultTimeout(20000);
 await c.addInitScript({path:path.join(root,'outputs/eco-bunino-hugo/static/meeting-closing.js')});
 await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));
 await c.route('**/media/editor/closing-plan-*',r=>{const id=/closing-plan-(\d+)\.(\w+)/.exec(r.request().url());return r.fulfill({path:path.join(root,'outputs/selection-closing-research-2026-12-21/plans',id[1]+'.'+id[2]),contentType:id[2]==='svg'?'image/svg+xml':'image/webp'})});
 let p,q;
 try{
  p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:1315/?demo=1');await p.waitForSelector('#editor-entry:not([disabled])');
  q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),'http://127.0.0.1:1315/').href);
  for(const page of[p,q])await page.addStyleTag({path:path.join(root,'outputs/eco-bunino-hugo/static/meeting-closing.css')});
  await p.evaluate(id=>PresenterSlideController.open(id),closing);for(const page of[p,q])await page.waitForSelector('[data-scene="'+closing+'"] .meeting-closing');
  check('Four original plan cards in both windows',await p.locator('[data-closing-lot]').count()===4&&await q.locator('[data-closing-lot]').count()===4);
  for(const page of[p,q])await page.waitForFunction(()=>[...document.querySelectorAll('.closing-plan img')].length===4&&[...document.querySelectorAll('.closing-plan img')].every(i=>i.complete&&i.naturalWidth>0));
  check('Four actual plan images decode in both views',true);
  check('Closing hides experimental film selector',await p.locator('#apartment-story-fields').isHidden());
  check('Manager-only edit button',await p.locator('.closing-edit').count()===1&&await q.locator('.closing-edit').count()===0);
  check('Empty meeting has no invented choices',await p.locator('.closing-chip').count()===0);
  await p.locator('.closing-edit').click();await p.locator('#needs-rooms').selectOption('2');await p.locator('#needs-children').selectOption('yes');await p.locator('#needs-budget').fill('14000000');await p.locator('#needs-text').fill('PRIVATE_CUSTOMER_ADDRESS_DO_NOT_PROJECT');await p.locator('input[name=topics][value=sport]').check();
  await p.locator('#needs-form button[type=submit]').click();await q.waitForFunction(()=>document.querySelector('.closing-needs')?.textContent.includes('2 комнаты'));
  check('Infrastructure interests carry into closing summary',(await q.locator('.closing-needs').innerText()).includes('Спорт'));
  check('Saved choices update both views',await p.locator('.closing-needs').innerText()===await q.locator('.closing-needs').innerText());
  check('Exact room plan first; other examples marked comparison',await q.locator('[data-closing-lot]').first().getAttribute('data-closing-lot')==='334093'&&await q.locator('.closing-badge').filter({hasText:'Для сравнения'}).count()===3);
  check('No private free text reaches client',!(await q.locator('body').innerText()).includes('PRIVATE_CUSTOMER_ADDRESS_DO_NOT_PROJECT'));
  check('Changes do not navigate',await p.locator('#stage [data-scene]').getAttribute('data-scene')===closing);
  const saved=await q.locator('.closing-needs').innerText();await p.locator('.closing-edit').click();await p.locator('#needs-rooms').selectOption('1');await p.locator('#needs-close').click();
  check('Cancelled modal draft does not replace summary',await q.locator('.closing-needs').innerText()===saved&&await p.locator('.closing-needs').innerText()===saved);
  const href=await p.locator('.closing-catalog').getAttribute('href'),url=new URL(href);check('Explicit catalog filters match saved room and budget',url.hostname==='samolet.ru'&&url.pathname==='/flats/mkdjekobunino/'&&url.searchParams.get('rooms')==='2'&&url.searchParams.get('price_max')==='14000000'&&[...url.searchParams.keys()].length===2);
  check('No live availability or budget-fit promise',await q.locator('.closing-source').innerText().then(s=>s.includes('не подтверждают наличие')&&s.includes('бюджету')));
  const popupPromise=p.waitForEvent('popup');await p.locator('#next').click();const popup=await popupPromise;await popup.waitForURL(/samolet\.ru/);check('Next opens catalog only after click; meeting stays',new URL(popup.url()).searchParams.get('rooms')==='2'&&await p.locator('#stage [data-scene]').getAttribute('data-scene')===closing);await popup.close();
  for(const page of[p,q])check((page===p?'Manager':'Client')+' no horizontal overflow in slide',await page.locator('.meeting-closing-scene').evaluate(n=>n.scrollWidth<=1200));
  await p.screenshot({path:path.join(out,'manager.jpg'),type:'jpeg',quality:90});await q.screenshot({path:path.join(out,'client.jpg'),type:'jpeg',quality:90});
  doc.scenes.$global.fields['meeting-closing-enabled']='no';await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');await p.evaluate(id=>PresenterSlideController.open(id),closing);await q.reload();
  for(const page of[p,q])await page.waitForFunction(id=>publicStory.scenes[id]?.meetingClosing===false,closing);
  check('Disabled opt-in rejects closing projection after authored snapshot reload',await q.locator('[data-meeting-closing]').count()===0);
  check('No browser exceptions',errors.length===0);
 }catch(e){errors.push(e.stack||String(e));if(p)await p.screenshot({path:path.join(out,'failure.jpg'),type:'jpeg'});}
 finally{fs.writeFileSync(path.join(out,'browser-checks.json'),JSON.stringify({checks,errors},null,2));await b.close();console.log(JSON.stringify({checks:checks.length,errors}));if(errors.length)process.exitCode=1;}
})();
