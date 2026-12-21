/* Real supplied clips and the final-stage-four flow, without writes to GitHub. */
const fs = require('fs');
const {chromium} = require('playwright');
const out = 'outputs/meeting-routes-2026-12-18';
const change = JSON.parse(fs.readFileSync(out + '/change.json'));
const doc = JSON.parse(fs.readFileSync('presentation-edits.json'));
const before = JSON.parse(fs.readFileSync(out + '/final-before.json'));
const live = Boolean(process.env.ROUTE_VIDEOS_LIVE);
const base = live ? 'https://evgenii42.github.io/sales-presenter-demo/' : (process.env.ROUTE_VIDEOS_BASE || 'http://127.0.0.1:1342/');
const prefix = live ? 'live' : 'candidate';

(async () => {
  const browser = await chromium.launch(require('../tests/browser-options.cjs')());
  const checks = [], errors = [], requested = new Set();
  const check = (name, ok) => { checks.push({name, ok}); console.log(name, ok); if (!ok) throw Error(name); };
  const context = await browser.newContext({viewport:{width:1600,height:1100}});
  context.setDefaultTimeout(20000);
  await context.addInitScript(()=>{
    window.routeMediaTrace=[];
    const note=(kind,v,stack)=>{if(!v.closest('#stage'))return;routeMediaTrace.push({kind,time:v.currentTime,src:v.getAttribute('src'),paused:v.paused,ready:v.readyState,scene:v.closest('[data-scene]')?.dataset.scene,stack});if(routeMediaTrace.length>200)routeMediaTrace.shift();};
    const pause=HTMLMediaElement.prototype.pause;
    HTMLMediaElement.prototype.pause=function(){note('pause-call',this,new Error().stack);return pause.call(this);};
    for(const kind of ['play','pause','seeking','seeked','ended','emptied','loadedmetadata','error'])document.addEventListener(kind,event=>{if(event.target instanceof HTMLVideoElement)note(kind,event.target);},true);
  });
  if (!live) await context.route('**/presentation-edits.json*', route => route.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));
  if (!live) await context.route('https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/**/media/editor/**', async route => {
    const path = 'media/editor/' + new URL(route.request().url()).pathname.split('/media/editor/')[1];
    if(change.media.some(item=>item.src===path)) {
      const range=route.request().headers().range;
      return route.fulfill({response:await context.request.get(base+path,{headers:range?{Range:range}:{}})});
    }
    return route.continue();
  });
  let page, client;
  try {
    page = await context.newPage();
    page.on('pageerror', e => errors.push(e.message));
    page.on('request', r => { if (r.url().includes('.webm')) requested.add(r.url()); });
    await page.goto(base + '?demo=1&workspace=final');
    await page.waitForSelector('#editor-entry:not([disabled])');
    check('New route clips are not eagerly loaded by the opening', requested.size === 0);
    check('Candidate document validates', await page.evaluate(value => { PresenterEditsModel(PresenterImages).validateDoc(value); return true; }, doc));
    if(!live){
      const source=change.media[0].src,bytes=fs.readFileSync(source);
      const partial=await context.request.get(base+source,{headers:{Range:'bytes=0-31'}});
      check('Local media server supports exact byte-range delivery',partial.status()===206&&partial.headers()['content-range']==='bytes 0-31/'+bytes.length&&(await partial.body()).equals(bytes.subarray(0,32)));
      const invalid=await context.request.get(base+source,{headers:{Range:'bytes='+bytes.length+'-'}});
      check('Out-of-range media requests return 416',invalid.status()===416);
    }
    await page.locator('#all-needs').click();
    await page.locator('#needs-purpose').selectOption('self');
    await page.locator('#needs-children').selectOption('yes');
    await page.locator('#needs-place').fill('Москва, тестовый адрес');
    await page.locator('#needs-form button[type=submit]').click();
    await page.locator('#chapters [data-story-stage="4"]').click();
    const scene = async (target, id) => { await target.waitForSelector('#stage [data-scene="' + id + '"]'); };
    await scene(page, 'U05');
    client = await context.newPage();
    client.on('pageerror', e => errors.push(e.message));
    await client.goto(new URL(await page.locator('#client-link').getAttribute('href'), page.url()).href);
    await scene(client, 'U05');
    const open = async id => { await page.evaluate(id => PresenterSlideController.open(id), id); await scene(page,id); await scene(client,id); };
    const forward = async id => { await page.locator('#next').click(); await scene(page,id); await scene(client,id); };
    const video = target => target.locator('.scene-frame>video');
    const state = target => video(target).evaluate(v => ({time:v.currentTime, duration:v.duration, paused:v.paused, ended:v.ended, width:v.videoWidth,height:v.videoHeight,fit:getComputedStyle(v).objectFit,loop:v.loop,muted:v.muted,controls:v.controls,src:v.dataset.editorMediaSrc}));

    for (const media of change.media.filter(x => x.src.endsWith('.webm'))) {
      await open(media.scene);
      for (const target of [page,client]) await target.waitForFunction(() => document.querySelector('.scene-frame>video')?.readyState >= 1);
      const a = await state(page), b = await state(client);
      check(media.scene + ' loads the exact complete supplied clip', a.src === media.src && b.src === media.src && a.width === 1536 && a.height === 746 && Math.abs(a.duration-media.duration)<.1);
      check(media.scene + ' is paused, contained, muted and has no automatic loop', a.paused && b.paused && a.fit==='contain' && b.fit==='contain' && a.muted && b.muted && !a.loop && !b.loop);
      check(media.scene + ' controls exist only in the manager panel',!a.controls&&!b.controls&&await page.locator('#media-controls').isVisible()&&await page.locator('#stage #media-controls').count()===0&&await client.locator('#media-controls').count()===0);
      check(media.scene + ' main clips use same-origin Pages delivery',await video(page).evaluate((v,url)=>v.src===url,new URL(media.src,base).href)&&await video(client).evaluate((v,url)=>v.src===url,new URL(media.src,base).href));
      check(media.scene + ' has no old photographic overlays on the map', await page.locator('.frame-note>span,[data-object]').count()===0 && await client.locator('.frame-note>span,[data-object]').count()===0);
      check(media.scene + ' empty caption layer does not darken the map',await page.locator('.frame-notes').evaluate(n=>getComputedStyle(n).display==='none')&&await client.locator('.frame-notes').evaluate(n=>getComputedStyle(n).display==='none'));
      check(media.scene + ' supplement is closed outside editing', await page.locator('#manager-supplement').count()===1 && !await page.locator('#manager-supplement').evaluate(n=>n.open));
      await page.getByRole('combobox',{name:'Скорость видео',exact:true}).selectOption('2');
      await page.locator('#media-controls [data-media-play]').click();
      await client.waitForFunction(()=>{const v=document.querySelector('.scene-frame>video');return v&&!v.paused&&v.currentTime>.1;});
      check(media.scene + ' private manager play starts synchronized client playback', !(await state(page)).paused);
      await page.locator('#media-controls [data-media-play]').click();
      const seekTo=async seconds=>{await page.locator('[data-media-seek]').evaluate((n,time)=>{n.value=String(time);n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));},seconds);await page.waitForFunction(time=>{const v=document.querySelector('.scene-frame>video');return v&&!v.seeking&&Math.abs(v.currentTime-time)<.2;},seconds);};
      await seekTo(2);
      await client.waitForFunction(()=>{const v=document.querySelector('.scene-frame>video');return v?.paused&&Math.abs(v.currentTime-2)<.35;});
      check(media.scene + ' client follows pause and seek', true);
      await seekTo(a.duration-.6);
      await page.locator('#media-controls [data-media-play]').click();
      await page.waitForFunction(()=>document.querySelector('.scene-frame>video')?.ended);
      await client.waitForFunction(()=>{const v=document.querySelector('.scene-frame>video');return v?.paused&&v.currentTime>v.duration-.4;});
      check(media.scene + ' ends on the final map in both windows', (await state(page)).time>(await state(page)).duration-.1 && await video(client).isVisible());
      await page.screenshot({path:out+'/'+prefix+'-'+media.scene+'-manager.png',fullPage:true});
      await client.screenshot({path:out+'/'+prefix+'-'+media.scene+'-client.png',fullPage:true});
      await page.locator('#media-controls [data-media-replay]').click();
      await client.waitForFunction(()=>{const v=document.querySelector('.scene-frame>video');return v&&!v.paused&&v.currentTime<3;});
      check(media.scene + ' manager can replay after the end',true);
      await page.locator('#media-controls [data-media-play]').click();
    }

    await open('T02.2');
    await page.waitForFunction(()=>document.querySelector('.scene-frame>img')?.naturalWidth===1536);
    check('Road-development screen uses the supplied final map and retains planned-road explanation',await page.locator('.scene-frame>img').getAttribute('src').then(src=>src.includes(change.media[3].src)) && (await page.locator('#stage').innerText()).includes('проектируемые дороги'));
    check('The video panel disappears on a still-image slide',await page.locator('#media-controls').isHidden());
    await page.screenshot({path:out+'/'+prefix+'-road-plan.png',fullPage:true});
    await open('U05');
    check('Entry offers only the two agreed transport stories', JSON.stringify(await page.locator('#authored-answers [data-answer]:not([data-answer="0"])').allTextContents())===JSON.stringify(['Общественный транспорт','Личный автомобиль']));
    for(const n of [1,2]) if(await page.locator('#authored-answers [data-answer="'+n+'"]').getAttribute('aria-pressed')!=='true') await page.locator('#authored-answers [data-answer="'+n+'"]').click();
    check('Both choices keep the overview video', (await state(page)).src===change.media[0].src);
    await page.locator('#all-needs').click();
    check('Both choices, family and personal address are stored in the main needs window',await page.locator('[data-choice-group="answer:U05"] input:checked').count()===2 && await page.locator('#needs-children').inputValue()==='yes' && await page.locator('#needs-place').inputValue()==='Москва, тестовый адрес');
    await page.locator('#needs-close').click();
    await page.reload();
    await page.waitForSelector('#editor-entry:not([disabled])');
    await page.locator('#chapters [data-story-stage="4"]').click();
    await scene(page,'U05');
    check('Selected transport stories survive reload',await page.locator('#authored-answers [aria-pressed=true]').count()===2);
    await page.locator('#scene-menu>summary').click();
    check('Retired intros and the separate map screen are absent from the stage menu',await Promise.all(change.skipped.map(id=>page.locator('#stage-outline [data-stage-scene="'+id+'"]').count())).then(a=>a.every(n=>n===0)));
    await page.screenshot({path:out+'/'+prefix+'-selected-graph.png',fullPage:true});
    await page.locator('#scene-menu>summary').click();
    const sequence=['T01.1','T01.2','T01.3','T02.1','T02.2','T02.3','T02.4','T02.5','T02.6',change.morning,change.wayhome,'U07'];
    for(const id of sequence){
      await forward(id);
      if(id==='T02.1'){
        await page.locator('#back').click();await scene(page,'T01.3');await scene(client,'T01.3');await forward('T02.1');
        check('Back and Next preserve the boundary between selected stories',true);
      }
      if(id===change.morning){
        check('The useful morning question is retained on the shared morning slide',await page.locator('#authored-answers [data-answer="2"]').textContent()==='Школа');
        await page.locator('#authored-answers [data-answer="2"]').click();
      }
    }
    check('Both complete stories run before one shared continuation into infrastructure',true);
    await page.locator('#all-needs').click();
    check('The moved morning answer persists into infrastructure',await page.locator('[data-choice-group="answer:'+change.morning+'"] input[value="2"]').isChecked());
    await page.locator('#needs-close').click();
    await open('T02.1');
    check('Personal route controls are available without a mandatory map slide',await page.locator('#share-catalog').isVisible());
    await page.locator('#editor-entry').click();await page.getByRole('textbox',{name:'Код редактирования'}).fill('8378');await page.keyboard.press('Enter');
    await page.waitForSelector('body.editor-on');
    check('Route supplement opens for normal editing',await page.locator('#manager-supplement').evaluate(n=>n.open)&&await page.locator('#cue-action').isVisible());
    await page.locator('.editor-toolbar').getByRole('button',{name:'Медиа',exact:true}).click();
    check('Video can be replaced using the existing media editor',await page.getByLabel('Размещение медиа',{exact:true}).inputValue()==='contain' && await page.getByLabel('Без звука',{exact:true}).isChecked() && !await page.getByLabel('Повторять видео',{exact:true}).isChecked());
    await page.locator('.editor-image-dialog').getByRole('button',{name:'Отмена',exact:true}).click();
    await page.locator('.editor-toolbar').getByRole('button',{name:'Готово',exact:true}).click();
    check('Closing editing preserves the clip and collapses extra copy',!await page.locator('#manager-supplement').evaluate(n=>n.open)&&(await state(page)).src===change.media[2].src);
    check('Private manager and meeting controls are absent on the client',await client.locator('#needs-dialog,#cue,#manager-supplement,.editor-toolbar').count()===0);
    await client.setViewportSize({width:390,height:844});
    check('Client layout has no horizontal page overflow at 390px',await client.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    check('Out-of-scope scene records are unchanged',Object.entries(before.scenes).every(([key,value])=>change.changedKeys.includes(key)||JSON.stringify(doc.scenes[key])===JSON.stringify(value)));
    check('Other stage graphs are unchanged',Object.entries(before.layout).every(([key,value])=>['route-links','skipped-slides'].includes(key)||JSON.stringify(doc.layout[key])===JSON.stringify(value)));
    check('No runtime exceptions',errors.length===0);
  } catch(error) {
    errors.push(error.message);
    const diagnostics=[];
    for(const target of [page,client].filter(Boolean)) diagnostics.push(await target.evaluate(()=>({url:location.href,trace:window.routeMediaTrace,media:[...document.querySelectorAll('#stage video')].map(v=>({src:v.src,time:v.currentTime,ready:v.readyState,duration:v.duration,paused:v.paused,error:v.error?.message,seekable:[...Array(v.seekable.length)].map((_,i)=>[v.seekable.start(i),v.seekable.end(i)])}))})));
    fs.writeFileSync(out+'/'+prefix+'-failure-media.json',JSON.stringify(diagnostics,null,2));
    if(page) await page.screenshot({path:out+'/'+prefix+'-failed.png',fullPage:true});
    throw error;
  } finally {
    fs.writeFileSync(out+'/'+prefix+'-checks.json',JSON.stringify({checks,errors},null,2));
    await browser.close();
    console.log(JSON.stringify({passed:checks.filter(c=>c.ok).length,errors}));
  }
})().catch(error=>{console.error(error);process.exit(1);});
