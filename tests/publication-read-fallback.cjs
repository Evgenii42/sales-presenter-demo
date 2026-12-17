/* Real saved author content must survive API limits; no live writes. */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const target=process.env.PROTOTYPE_URL||'http://127.0.0.1:1345/?demo=1';
const out=path.resolve(process.env.READ_FALLBACK_RESULTS||'outputs/publication-read-fallback-2026-12-09');fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')()),checks=[],errors=[];const registry=JSON.parse(fs.readFileSync('workspace-registry.json','utf8')),check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};try{
 async function setup(w,mode){
  const c=await browser.newContext({viewport:{width:1600,height:1100}});c.setDefaultTimeout(15000);
  const doc=JSON.parse(fs.readFileSync(w.path,'utf8')),updated=structuredClone(doc),key=Object.keys(doc.scenes).find(k=>k.startsWith('[')&&JSON.parse(k)[1]==='U01');
  updated.revision='newer-remote';updated.scenes[key].fields.title='Свежая публикация из своей ветки';let writes=0;
  await c.route('**/*',async r=>{const req=r.request(),u=new URL(req.url()),h={'access-control-allow-origin':'*'};
   if(u.origin===new URL(target).origin&&u.pathname.endsWith('/workspace-registry.json'))return r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}});
   if(u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'))return mode==='missing'?r.fulfill({status:404}):r.fulfill({json:doc});
   if(u.host==='api.github.com'){
    if(req.method()!=='GET'){writes++;return r.fulfill({status:500,json:{},headers:h});}
    if(req.headers().authorization)return r.fulfill({json:{sha:'remote-file-sha',content:Buffer.from(JSON.stringify(updated)).toString('base64')},headers:h});
    return r.fulfill({status:403,json:{message:'API rate limit exceeded'},headers:h});
   }
   if(u.host==='raw.githubusercontent.com'){
    if(u.pathname.endsWith('/presentation-edits.json'))return mode==='raw'?r.fulfill({json:updated,headers:h}):mode==='invalid'?r.fulfill({json:{broken:true},headers:h}):r.fulfill({status:503,headers:h});
    const media=u.pathname.match(/media\/editor\/.+$/)?.[0];if(media&&fs.existsSync(media))return r.fulfill({body:fs.readFileSync(media),contentType:'image/webp',headers:h});
    return r.fulfill({status:404,headers:h});
   }
   return r.continue();
  });
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));const u=new URL(target);u.searchParams.set('workspace',w.id);await p.goto(u.href);await p.waitForSelector('#editor-entry:not([disabled])');
  return{c,p,doc,key,writes:()=>writes};
 }
 for(const w of registry.workspaces){const {c,p,doc,key}=await setup(w,'site');await p.evaluate(()=>PresenterSlideController.open('U01'));await p.waitForSelector('[data-scene=U01]');
  const record=doc.scenes[key],objectIds=(record.objects||[]).map(o=>o.id).sort(),labels=(record.fields['slide-meta-order']||'').split(',').map(id=>record.fields['slide-meta-'+id+'-text']).filter(Boolean);
  const objects=page=>page.locator('[data-object]').evaluateAll(nodes=>nodes.map(n=>n.dataset.object).sort());
  const header=async page=>{const facts=await page.locator('.slide-meta-facts>li').allTextContents();return facts.length===labels.length&&labels.every(label=>facts.some(text=>text.includes(label.replace(/ё/g,'е').replace(/Ё/g,'Е'))));};
  if(w.id==='marial')check('Maria fixture retains the approved arrows and filled header',objectIds.length===4&&labels.includes('Московская регистрация'));
  check(w.id+': actual approved title applied after API 403',await p.locator('#stage h1').innerText()===doc.scenes[key].fields.title);
  check(w.id+': every saved object survives fallback',JSON.stringify(await objects(p))===JSON.stringify(objectIds));
  check(w.id+': saved header labels survive fallback',await header(p));
  const client=await c.newPage();client.on('pageerror',e=>errors.push(e.message));await client.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await client.waitForSelector('[data-scene=U01]');await client.waitForFunction(count=>document.querySelectorAll('[data-object]').length===count,objectIds.length);
  check(w.id+': client uses the same saved objects and header',JSON.stringify(await objects(client))===JSON.stringify(objectIds)&&await header(client));
  if(w.id==='marial'){
   await p.screenshot({path:path.join(out,'maria-manager.png'),fullPage:true});await client.screenshot({path:path.join(out,'maria-client.png'),fullPage:true});
   await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');await p.waitForSelector('body.editor-on');
   check('Site fallback still opens editor with all saved objects',JSON.stringify(await objects(p))===JSON.stringify(objectIds));
  }
  await c.close();
 }
 const maria=registry.workspaces.find(w=>w.id==='marial');
 for(const mode of ['raw','invalid']){const{c,p,doc,key,writes}=await setup(maria,mode);await p.evaluate(()=>PresenterSlideController.open('U01'));await p.waitForSelector('[data-scene=U01]');
  check(mode+': correct safe source applied',await p.locator('#stage h1').innerText()===(mode==='raw'?'Свежая публикация из своей ветки':doc.scenes[key].fields.title));
  check(mode+': explicit source recorded',await p.locator('#stage').getAttribute('data-publication-source')===(mode==='raw'?'raw':'site'));
  if(mode==='invalid'){
   await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');await p.waitForSelector('body.editor-on');
   await p.locator('.editor-toolbar').getByRole('button',{name:'Тексты',exact:true}).click();await p.getByRole('textbox',{name:'Заголовок для клиента',exact:true}).fill('Локальное изменение');await p.locator('.editor-dialog .primary').click();
   await p.locator('.editor-toolbar').getByRole('button',{name:'Опубликовать',exact:true}).click();await p.getByRole('textbox',{name:'GitHub-токен',exact:true}).fill('mock-read-fallback');await p.locator('.editor-publication-dialog .primary').click();
   await p.waitForFunction(()=>document.querySelector('.editor-publication-dialog')?.textContent.includes('изменилась после открытия'));
   check('Stale deployed snapshot cannot overwrite a newer author publication',writes()===0);
  }
  await c.close();
 }
 const{c,p}=await setup(maria,'missing');await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');await p.waitForFunction(()=>document.querySelector('.editor-dialog')?.textContent.includes('Актуальная публикация недоступна'));
 check('No snapshot available does not enable editing an empty replacement',!await p.locator('body').evaluate(n=>n.classList.contains('editor-on')));await c.close();check('No runtime exceptions',!errors.length);
 }finally{await browser.close();fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({checks,errors},null,2));}console.log(JSON.stringify({passed:checks.length,errors}));})().catch(e=>{console.error(e);process.exit(1)});
