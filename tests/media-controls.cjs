/* Exercise loading, target changes and media-node replacement against the real panel module. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch(require('./browser-options.cjs')()),checks=[];
 const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};
 const out=process.env.MEDIA_CONTROLS_RESULTS||'test-results/media-controls';fs.mkdirSync(out,{recursive:true});
 try{
  const page=await browser.newPage();
  const html=fs.readFileSync('outputs/eco-bunino-hugo/static/index.html','utf8').match(/<section id="media-controls"[\s\S]*?<\/section>/)[0];
  await page.setContent('<body data-role="manager">'+html+'<section id="stage"></section></body>');
  await page.addScriptTag({path:'outputs/eco-bunino-hugo/static/media-controls.js'});
  check('Panel is hidden without any video',await page.locator('#media-controls').isHidden());
  await page.evaluate(()=>{for(const id of ['left','middle','right']){const v=document.createElement('video');v.muted=true;v.dataset.editorImageTarget=id;v.dataset.editorMediaSrc=id+'.webm';document.getElementById('stage').append(v);}});
  await page.locator('#media-controls').waitFor({state:'visible'});
  check('Unknown metadata produces a safe zero timeline',await page.locator('[data-media-time]').textContent()==='0:00 / 0:00'&&!await page.locator('#media-controls').innerText().then(s=>s.includes('NaN')));
  check('Three video targets are selectable',await page.locator('[data-media-target] option').count()===3);
  const bytes=fs.readFileSync('media/editor/1f74d15d-7021-51cb-adb4-84fba77625aa.webm').toString('base64');
  await page.evaluate(async data=>{const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0)),src=URL.createObjectURL(new Blob([bytes],{type:'video/webm'}));await Promise.all([...document.querySelectorAll('#stage video')].map(v=>new Promise(resolve=>{v.onloadedmetadata=resolve;v.src=src;})));},bytes);
  await page.locator('[data-media-target]').selectOption('right');
  await page.locator('[data-media-play]').click();
  await page.waitForFunction(()=>document.querySelector('[data-editor-image-target=right]').currentTime>.1);
  check('Selecting the third target controls only that video',await page.locator('#stage video').evaluateAll(nodes=>nodes[0].paused&&nodes[1].paused&&!nodes[2].paused));
  await page.locator('[data-media-play]').click();
  await page.locator('[data-media-rate]').selectOption('1.5');
  check('Speed is applied only to the selected video',await page.locator('#stage video').evaluateAll(nodes=>nodes[0].playbackRate===1&&nodes[1].playbackRate===1&&nodes[2].playbackRate===1.5));
  for(const speed of ['0.5','0.75']){
    await page.locator('[data-media-rate]').selectOption(speed);
    check('Slow speed '+speed+' applies only to the selected video',await page.locator('#stage video').evaluateAll((nodes,s)=>nodes[0].playbackRate===1&&nodes[1].playbackRate===1&&nodes[2].playbackRate===Number(s),speed));
  }
  await page.evaluate(()=>{const old=document.querySelector('[data-editor-image-target=right]'),next=old.cloneNode();next.muted=true;old.replaceWith(next);});
  await page.waitForFunction(()=>document.querySelector('[data-editor-image-target=right]').readyState>0);
  check('Replacing the active media node preserves the selected target',await page.locator('[data-media-target]').inputValue()==='right');
  await page.locator('[data-media-play]').click();
  await page.waitForFunction(()=>!document.querySelector('[data-editor-image-target=right]').paused);
  check('The controls bind the replacement node',await page.locator('#stage video').evaluateAll(nodes=>nodes[0].paused&&nodes[1].paused&&!nodes[2].paused));
  await page.locator('[data-media-play]').click();
  await page.evaluate(()=>document.querySelector('[data-editor-image-target=right]').remove());
  await page.waitForFunction(()=>document.querySelector('[data-media-target]').value==='left');
  check('Removing the selected target safely chooses an existing one',true);
  await page.evaluate(()=>document.getElementById('stage').replaceChildren());
  await page.locator('#media-controls').waitFor({state:'hidden'});
  check('Removing every video hides the complete panel',true);
 }finally{await browser.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({checks},null,2));}
 console.log(JSON.stringify({passed:checks.length}));
})().catch(error=>{console.error(error);process.exit(1);});
