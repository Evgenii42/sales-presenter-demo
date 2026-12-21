/* Read-only visual diagnostic: inspect controls, never submit or publish editor content. */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const out=path.resolve(process.env.SPACING_RESULTS||'outputs/story-action-spacing-2026-12-11/audit');
const base=process.env.PROTOTYPE_URL||'http://127.0.0.1:1345/?demo=1';
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch(require('../tests/browser-options.cjs')()),findings=new Map(),errors=[],coverage=[];
 async function scan(page,label,width){
  const found=await page.evaluate(()=>{
   const surface=e=>e.closest('dialog[open],.copy,.panel,.needs-card,.cue-card,.knowledge-card,.controls,.bar,.editor-toolbar,.menu-content')||document.body;
   const compact=e=>e.closest('.authored-answers,.visual-options,.segmented,.editor-toolbar,.controls,.bar,.route-link-list');
   const key=e=>e.id||e.getAttribute('aria-label')||e.name||e.textContent.trim().slice(0,90)||e.tagName;
   function paintedRect(e){let r=e.getBoundingClientRect();for(let n=e.parentElement;n&&n!==document.body;n=n.parentElement){if(n.matches('dialog,.tools-fields'))continue;const s=getComputedStyle(n),b=n.getBoundingClientRect();let left=r.left,right=r.right,top=r.top,bottom=r.bottom;if(/auto|scroll|hidden|clip/.test(s.overflowX)){left=Math.max(left,b.left);right=Math.min(right,b.right);}if(/auto|scroll|hidden|clip/.test(s.overflowY)){top=Math.max(top,b.top);bottom=Math.min(bottom,b.bottom);}r={left,right,top,bottom,width:Math.max(0,right-left),height:Math.max(0,bottom-top)};}return r;}
   const items=[...document.querySelectorAll('button,a[href],input:not([type=hidden]),select,textarea,summary')].filter(e=>e.checkVisibility()&&getComputedStyle(e).opacity!=='0'&&!e.closest('#stage')&&!e.closest('[inert]')).map(e=>({e,r:paintedRect(e)})).filter(x=>x.r.width>0&&x.r.height>0),rows=[];
   for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){
    const a=items[i],b=items[j];if(a.e.closest('#chapters')!==b.e.closest('#chapters')&&(a.e.closest('#chapters')||b.e.closest('#chapters')))continue;if(Boolean(a.e.closest('.needs-dialog-footer'))!==Boolean(b.e.closest('.needs-dialog-footer')))continue;if(surface(a.e)!==surface(b.e)||a.e.contains(b.e)||b.e.contains(a.e))continue;
    const min=compact(a.e)&&compact(a.e)===compact(b.e)?2:8,ox=Math.min(a.r.right,b.r.right)-Math.max(a.r.left,b.r.left),oy=Math.min(a.r.bottom,b.r.bottom)-Math.max(a.r.top,b.r.top);
    let gap,axis;if(oy>=Math.min(a.r.height,b.r.height)*.5){gap=Math.max(a.r.left,b.r.left)-Math.min(a.r.right,b.r.right);axis='horizontal';}
    else if(ox>=Math.min(a.r.width,b.r.width)*.5){gap=Math.max(a.r.top,b.r.top)-Math.min(a.r.bottom,b.r.bottom);axis='vertical';}else continue;
    if(gap<min-.1)rows.push({surface:surface(a.e).id||surface(a.e).className||surface(a.e).tagName,first:key(a.e),second:key(b.e),gap:Math.round(gap*100)/100,axis,min});
   }
   return rows;
  });
  coverage.push({label,width,findings:found.length});for(const f of found){const key=JSON.stringify([width,f]);if(!findings.has(key))findings.set(key,{...f,width,examples:[]});const v=findings.get(key);if(v.examples.length<8)v.examples.push(label);}
 }
 try{
  for(const kind of (process.env.SPACING_ONLY_WORKSPACES?[]:['source','nikitas'])){
   const context=await browser.newContext(),page=await context.newPage();page.on('pageerror',e=>errors.push({kind,message:e.message}));
   const target=new URL(base);if(kind==='nikitas'){
    target.searchParams.set('workspace','nikitas');const doc=JSON.parse(execFileSync('git',['show','6e0f46e28ee460744e693ca787b99157df19cdbf:workspaces/nikitas/presentation-edits.json'],{encoding:'utf8'}));
    await context.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin===target.origin&&u.pathname.endsWith('/workspace-registry.json'))return r.fulfill({json:JSON.parse(fs.readFileSync('workspace-registry.json','utf8')),headers:{'X-Presenter-Test-Fixture':'1'}});if(u.origin===target.origin&&u.pathname.endsWith('/presentation-edits.json'))return r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}});if(u.host==='api.github.com')return r.fulfill({status:403,json:{}});return r.continue();});
   }
   await page.goto(target.href);await page.waitForSelector('#editor-entry:not([disabled])');const ids=await page.evaluate(()=>Object.keys(publicStory.scenes));
   for(const width of (process.env.SPACING_ONLY_EDITOR?[]:[1440,1024,390])){
    await page.setViewportSize({width,height:1000});let visited=0;
    for(const id of ids){const active=await page.evaluate(id=>{PresenterSlideController.open(id);return document.querySelector('#stage [data-scene]')?.dataset.scene;},id);if(active!==id)continue;await scan(page,kind+':'+id,width);visited++;}
    await page.locator('#all-needs').click();await scan(page,kind+':needs',width);await page.locator('#needs-dialog').screenshot({path:path.join(out,kind+'-needs-'+width+'.png')});await page.locator('#needs-close').click();
    await page.evaluate(()=>PresenterSlideController.open('U05'));await page.locator('#scene-menu>summary').click();await scan(page,kind+':graph',width);await page.locator('#scene-menu>summary').click();
    fs.writeFileSync(path.join(out,'findings.json'),JSON.stringify({coverage,findings:[...findings.values()],errors},null,2));console.log(kind,width,visited,'slides inspected');
   }
   await page.evaluate(()=>PresenterSlideController.open('P01'));await page.locator('#editor-entry').click();await page.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await page.keyboard.press('Enter');
   for(const width of[1440,390]){await page.setViewportSize({width,height:1000});await scan(page,kind+':editor-toolbar',width);
    for(const name of['Тексты','Тип экрана','Медиа','+ Слайд','+ Плашка']){await page.locator('.editor-toolbar').getByRole('button',{name,exact:true}).click();if(name==='Тип экрана'){await page.getByRole('combobox',{name:'Тип экрана',exact:true}).selectOption('question');const add=page.getByRole('button',{name:'+ Ответ',exact:true});if(await add.isVisible())await add.click();await scan(page,kind+':editor-answers',width);}await scan(page,kind+':editor-'+name,width);await page.locator('dialog[open]').last().screenshot({path:path.join(out,kind+'-editor-'+name.replace(/[^а-яa-z]/gi,'')+'-'+width+'.png')});await page.keyboard.press('Escape');}
   }
   for(const width of[1440,390]){await page.setViewportSize({width,height:1000});await page.evaluate(()=>PresenterSlideController.open('U05'));if(!await page.locator('#scene-menu').evaluate(n=>n.open))await page.locator('#scene-menu>summary').click();await page.locator('#edit-route-graph').click();await scan(page,kind+':editor-transitions',width);await page.locator('.route-graph-dialog').screenshot({path:path.join(out,kind+'-editor-transitions-'+width+'.png')});await page.keyboard.press('Escape');if(await page.locator('#scene-menu').evaluate(n=>n.open))await page.locator('#scene-menu>summary').click();}
   await context.close();
  }
  if(!process.env.SPACING_ONLY_EDITOR){const page=await browser.newPage();page.on('pageerror',e=>errors.push({kind:'workspaces',message:e.message}));await page.route('**/workspace-registry.json',r=>r.fulfill({json:JSON.parse(fs.readFileSync('workspace-registry.json','utf8')),headers:{'X-Presenter-Test-Fixture':'1'}}));await page.goto(new URL('workspaces.html',base).href);await page.waitForSelector('.workspace-create');
  for(const width of[1440,390]){await page.setViewportSize({width,height:1000});await scan(page,'workspaces',width);await page.screenshot({path:path.join(out,'workspaces-'+width+'.png'),fullPage:true});await page.getByRole('textbox',{name:'Имя редактора',exact:true}).fill('Проверка отступов');await page.getByRole('textbox',{name:'ID редактора',exact:true}).fill('spacing-audit-only');await page.getByRole('button',{name:'Новый редактор',exact:true}).click();await page.waitForSelector('.workspace-token-dialog[open]');await scan(page,'workspace-token-dialog',width);await page.locator('.workspace-token-dialog').screenshot({path:path.join(out,'workspace-token-'+width+'.png')});await page.keyboard.press('Escape');}}
 }finally{await browser.close();fs.writeFileSync(path.join(out,'findings.json'),JSON.stringify({coverage,findings:[...findings.values()],errors},null,2));}
 console.log(JSON.stringify({screens:coverage.length,uniqueFindings:findings.size,errors}));
})().catch(e=>{console.error(e);process.exit(1)});
