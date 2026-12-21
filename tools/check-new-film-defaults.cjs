const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.SALES_LIVE==='1',base=live?'https://evgenii42.github.io/sales-presenter-demo/':'http://127.0.0.1:1315/',out='outputs/first-seven-sales-review-2026-12-19',media=JSON.parse(fs.readFileSync('content/meeting-2026-12-19/sales-story-review/media.json')),checks=[],errors=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext();
 if(!live)await c.route('**/presentation-edits.json*',r=>r.fulfill({json:JSON.parse(fs.readFileSync(out+'/candidate.json'))}));
 const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name)};
 try{
  await p.goto(base+'?demo=1&workspace=evgeniiz');await p.waitForSelector('#editor-entry:not([disabled])');
  check('Fresh catalog URL loaded',await p.locator('script[src*="video-chapters-data.js?v=0.36.1-sales1"]').count()===1);
  for(const film of media)check(film.id+' source defaults match exact montage chapters',await p.evaluate(({path,chapters})=>JSON.stringify(PresenterVideoChapters.defaults(path).map(x=>[x.time,x.title]))===JSON.stringify(chapters),film));
  await p.evaluate(()=>PresenterSlideController.open('B07C'));await p.waitForSelector('[data-media-chapter="7"]');
  await p.locator('#editor-entry').click();await p.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await p.keyboard.press('Enter');await p.locator('.editor-toolbar').waitFor({state:'visible'});
  await p.locator('.media-chapter-edit').click();const input=p.getByRole('textbox',{name:'Время и названия глав'});await input.fill('00:00 Свой текст\n00:05 Своя глава');await p.getByRole('button',{name:'По умолчанию',exact:true}).click();
  const value=await input.inputValue();check('Default button restores seven construction chapters instead of Start',value.split('\n').length===7&&value.includes('Что держит этаж?')&&value.includes('Можно допить чай'));
  check('No runtime exceptions',!errors.length);
 }catch(e){errors.push(e.message);throw e}finally{await b.close();fs.writeFileSync(out+'/'+(live?'public':'local')+'-default-checks.json',JSON.stringify({checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exit(1)});
