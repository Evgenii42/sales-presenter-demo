// Pending execution on the prepared workstation. No model or GitHub API calls.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const target=process.env.PROTOTYPE_URL||'http://127.0.0.1:1315/?demo=1';
const results=path.resolve(process.env.RESULT_DIR||'test-results/brand-content-browser');
fs.mkdirSync(results,{recursive:true});
(async()=>{
 const browser=await chromium.launch(require('./browser-options.cjs')());
 const context=await browser.newContext({viewport:{width:1600,height:1100}});
 const page=await context.newPage(),checks=[],errors=[];
 page.on('pageerror',error=>errors.push(error.message));
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 const scene=()=>page.locator('#stage [data-scene]').getAttribute('data-scene');
 try{
  await page.goto(target);await page.waitForSelector('[data-scene=P01]');
  check('Supplied brand edition opens by default',await page.locator('#copy-edition').inputValue()==='brand');
  check('Source brand heading is visible',await page.locator('#stage h1').innerText()==='От первого впечатления — к своей квартире');
  const client=await context.newPage();client.on('pageerror',error=>errors.push(error.message));
  await client.goto(new URL(await page.locator('#client-link').getAttribute('href'),page.url()).href);
  await client.waitForSelector('[data-scene=P01]');
  await page.locator('#next').click();await page.waitForSelector('[data-scene=P04]');
  await page.locator('#lead-purpose').selectOption('self');
  await page.locator('#lead-children').selectOption('yes');
  await page.locator('#lead-topic').selectOption('school');
  await page.locator('#manager-notes > summary').click();await page.locator('#confirmed').fill('BRAND PRIVATE WORKING NOTE');
  await page.locator('#next').click();await page.waitForSelector('[data-scene=P02]');check('Company follows intake with the source company card first',await page.locator('.company-evidence article').count()===4);await page.locator('#next').click();await page.locator('#project-hub[open]').waitFor();
  await page.locator('#hub-projects button').first().click();await page.waitForSelector('[data-scene=U01]');
  await page.locator('#presentation-menu summary').first().click();
  await page.locator('#copy-edition').selectOption('gemini');
  check('Earlier edition keeps the selected scene',await scene()==='U01');
  await page.locator('#copy-edition').selectOption('brand');
  const comparedTitle=await page.locator('#stage h1').innerText();
  await page.locator('#compare-copy').click();await page.locator('#copy-comparison[open]').waitFor();
  check('Brand copy participates in comparison with the confirmed need',await page.locator('#copy-comparison table').first().innerText().then(text=>text.includes('Бренд · рабочая редакция'))&&await page.locator('#copy-comparison table').first().locator('tbody tr').first().locator('td').last().innerText()===comparedTitle);
  await page.locator('#copy-comparison button').first().click();await page.keyboard.press('Escape');
  const visited=[];
  for(let guard=0;guard<40;guard++){
   const id=await scene();visited.push(id);
   await client.waitForSelector(`[data-scene="${id}"]`);
   check(`Client sees brand content for ${id}`,await client.locator('#stage h1').innerText()===await page.locator('#stage h1').innerText());
   await page.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(image=>image.complete&&image.naturalWidth>0));
   if(['B06','B07'].includes(id))check(`Real photo has no inherited spatial caption points in ${id}`,await page.locator('.frame-note-pinned').count()===0&&await page.locator('.scene-frame>img').getAttribute('src').then(src=>src.startsWith('media/brand/')&&src.endsWith('.webp')));
   if(id==='U09'||id==='U10'){
    const profiles=await page.locator('#living-profile option').evaluateAll(options=>options.map(option=>option.value).filter(Boolean));
    for(const profile of profiles){await page.locator('#living-profile').selectOption(profile);await page.waitForFunction(({profile})=>document.querySelector('#stage [data-living]')?.dataset.living===profile,{profile});check(`Manager cue matches the selected life profile ${id}/${profile}`,await page.locator('#cue-title').innerText()===await page.locator('#stage h1').innerText());if(id==='U09')check(`Plan action follows the selected profile ${profile}`,await page.locator('#cue-action').innerText()===await page.evaluate(key=>brandManagerContent.profiles[key],profile));}
    await page.locator('#living-profile').selectOption('self-family');
   }
   if(id==='U07'){
    await page.locator('#branch-options button').first().click();await page.waitForSelector('[data-scene="F01.1"]');
    for(let i=0;i<4;i++)await page.locator('#next').click();
    await page.waitForSelector('[data-scene=B06]');
    check('Environment branch returns to the new main environment frame',await scene()==='B06');
    continue;
   }
   if(id==='U20')break;
   await page.locator('#next').click();
  }
  check('Core source stages and universal purchase value precede the catalog',['B06','B07','U15','B09','U09','U19','U20'].every(id=>visited.includes(id)));
  check('Manager notes never enter the client interface',!(await client.locator('body').innerText()).includes('BRAND PRIVATE WORKING NOTE')&&await client.locator('#cue,textarea').count()===0);
  await page.locator('#editor-entry').click();await page.getByRole('textbox',{name:'Код редактирования'}).fill('8378');
  await page.locator('.editor-dialog').getByRole('button',{name:'Продолжить'}).click();
  await page.locator('.editor-toolbar').getByRole('button',{name:'Картинка',exact:true}).click();
  const options=page.locator('.editor-image-dialog').getByRole('combobox',{name:'Библиотека изображений'}).locator('option');
  check('All supplied WebP photos are available to the editor',await options.evaluateAll(items=>items.filter(item=>item.value.startsWith('media/brand/')).length===66));
  check('No runtime errors',errors.length===0);
 }finally{
  fs.writeFileSync(path.join(results,'verification.json'),JSON.stringify({checks,errors},null,2));
  await browser.close();
 }
 console.log(JSON.stringify({passed:checks.length,checks},null,2));
})().catch(error=>{console.error(error);process.exit(1);});
