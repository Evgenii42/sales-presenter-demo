const TEST_URL=process.env.PROTOTYPE_URL||'http://127.0.0.1:1315/?demo=1';
const RESULTS_DIR=require('node:path').resolve(process.env.RESULT_DIR||'test-results/editor');require('node:fs').mkdirSync(RESULTS_DIR,{recursive:true});
const {chromium}=require('playwright');const fs=require('node:fs');const path=require('node:path');
(async()=>{
 const b=await chromium.launch(require('./browser-options.cjs')());
 try{
 const ctx=await b.newContext({viewport:{width:1440,height:1050}}),p=await ctx.newPage(),errors=[],checks=[];
 p.on('pageerror',e=>errors.push(e.message));
 const check=(name,ok,details)=>{checks.push({name,ok,details});if(!ok)throw Error(name+': '+JSON.stringify(details))};
 const toolbar=()=>p.locator('.editor-toolbar');const button=name=>toolbar().getByRole('button',{name,exact:true});
 await p.goto(process.env.PROTOTYPE_URL||TEST_URL);await p.waitForSelector('[data-scene=P01]');await p.locator('#chapters [data-story-stage="3"]').click();await p.waitForSelector('[data-editor-caption]');
 check('Editor hidden initially',!(await toolbar().isVisible()));
 const client=await ctx.newPage();client.on('pageerror',e=>errors.push(e.message));await client.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await client.waitForSelector('[data-scene]');
 await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('0000');await p.locator('.editor-dialog').getByRole('button',{name:'Продолжить'}).click();check('Wrong PIN rejected',(await p.locator('.editor-dialog [role=status]').innerText()).includes('Неверный'));
 await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');await toolbar().waitFor({state:'visible'});
 const cap=p.locator('[data-editor-caption]').first();await cap.dblclick();await p.keyboard.insertText('Новая подпись для теста');await p.keyboard.press('Enter');
 check('Inline caption edited',(await p.locator('[data-editor-caption]').first().innerText())==='Новая подпись для теста');
 await client.waitForFunction(()=>document.querySelector('[data-editor-caption]')?.textContent==='Новая подпись для теста');check('Client preview receives edit',await client.locator('#editor-entry').count()===0);
 await button('+ Плашка').click();await p.getByRole('textbox',{name:'Текст объекта'}).fill('Дополнительная ценность');await p.locator('.editor-dialog').getByRole('button',{name:'Продолжить'}).click();check('Caption added',await p.locator('[data-editor-caption]').count()===4);
 await p.locator('[data-editor-caption]').last().click();await button('Удалить').click();check('Caption deleted',await p.locator('[data-editor-caption]').count()===3,await p.locator('[data-editor-caption]').evaluateAll(nodes=>nodes.map(n=>({text:n.textContent,selected:n.className,id:n.dataset.editorCaption}))));await toolbar().getByRole('button',{name:'Отменить',exact:true}).click();check('Undo caption deletion',await p.locator('[data-editor-caption]').count()===4);
 await p.locator('#cue').dblclick();await p.keyboard.insertText('Новая подсказка менеджеру');await p.keyboard.press('Enter');check('Manager text edited',(await p.locator('#cue').innerText())==='Новая подсказка менеджеру');check('Manager cue stays private',!(await client.locator('body').innerText()).includes('Новая подсказка менеджеру'));
 await button('○ Круг').click();await p.waitForFunction(()=>document.querySelector('.scene-frame>img')?.naturalWidth>0);
 const frame=await p.locator('.scene-frame').boundingBox();
 async function draw(name,start,end){await button(name).click();await p.mouse.move(frame.x+start[0],frame.y+start[1]);await p.mouse.down();await p.mouse.move(frame.x+end[0],frame.y+end[1],{steps:8});await p.mouse.up();}
 await draw('○ Круг',[frame.width*.12,frame.height*.15],[frame.width*.28,frame.height*.35]);await draw('□ Квадрат',[frame.width*.4,frame.height*.2],[frame.width*.55,frame.height*.4]);await draw('↗ Стрелка',[frame.width*.15,frame.height*.5],[frame.width*.4,frame.height*.7]);await draw('✎ Карандаш',[frame.width*.6,frame.height*.55],[frame.width*.8,frame.height*.7]);check('All drawing tools created objects',await p.locator('.annotation-layer [data-object]').count()===4);
 await button('Т Текст').click();await p.mouse.click(frame.x+frame.width*.7,frame.y+frame.height*.25);await p.getByRole('textbox',{name:'Текст объекта'}).fill('Комментарий на картинке');await p.locator('.editor-dialog').getByRole('button',{name:'Продолжить'}).click();check('Free text added',await p.locator('.annotation-layer text').textContent()==='Комментарий на картинке');
 await p.waitForTimeout(100);await p.screenshot({path:path.join(RESULTS_DIR,'editor-desktop.png')});
 await button('⠿ Блоки').click();
 await p.locator('#chapters>li').last().locator(':scope>.editor-block-handle').click();const before=await p.locator('#chapters .chapter').last().getAttribute('data-chapter');await toolbar().getByRole('button',{name:'Переместить блок раньше',exact:true}).click();check('Navigation block reordered',await p.locator('#chapters .chapter').nth((await p.locator('#chapters .chapter').count())-2).getAttribute('data-chapter')===before);
 await p.locator('.tools-fields>.cue-card>.editor-block-handle').click();await toolbar().getByRole('button',{name:'Переместить блок позже',exact:true}).click();check('Manager card reordered',!(await p.locator('.tools-fields>*').first().getAttribute('class')).includes('cue-card'));
 await p.locator('.story>[data-anchor=visual]>.editor-block-handle').click();await toolbar().getByRole('button',{name:'Переместить блок раньше',exact:true}).click();check('Client block reordered',await p.locator('.story>*').first().getAttribute('data-anchor')==='visual');
 await toolbar().getByRole('button',{name:'Отменить',exact:true}).click();check('Undo block order',await p.locator('.story>*').first().getAttribute('data-anchor')==='intro');
 await button('⠿ Блоки').click();await p.locator('.tools-fields>.cue-card>.editor-block-handle').click();await button('Готово').click();check('Selection highlight hidden after closing editor',await p.locator('.tools-fields>.cue-card').evaluate(node=>getComputedStyle(node).boxShadow==='none'));await p.reload();await p.waitForSelector('[data-scene=P01]');await p.locator('#chapters [data-story-stage="3"]').click();await p.waitForSelector('[data-editor-caption]');check('Draft survives reload',await p.locator('[data-editor-caption]').first().innerText()==='Новая подпись для теста');check('Shapes survive reload',await p.locator('.annotation-layer [data-object]').count()===5);check('Tools locked after reload',!(await toolbar().isVisible()));
 await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');
 await button('Опубликовать').click();await p.locator('.editor-dialog').getByRole('button',{name:'Продолжить'}).click();check('Publishing requires GitHub credentials',(await p.locator('.editor-dialog [role=status]').innerText()).includes('Нужен токен'));await p.locator('.editor-dialog').getByRole('button',{name:'Отмена'}).click();
 const draftData=await p.evaluate(()=>JSON.parse(localStorage.getItem('samolet.presenter.edits.v2')));check('Saved file contains no auth tokens',!Object.entries(draftData).some(([key,value])=>/token|password|authorization/i.test(key)||value==='8378'));
 await p.setViewportSize({width:390,height:844});await p.screenshot({path:path.join(RESULTS_DIR,'editor-mobile.png')});check('Mobile toolbar within viewport',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 check('No runtime errors',errors.length===0,errors);fs.writeFileSync(path.join(RESULTS_DIR,'verification.json'),JSON.stringify({checks,errors},null,2));console.log(JSON.stringify({passed:checks.length,checks},null,2));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
