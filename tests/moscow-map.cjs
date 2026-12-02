const{chromium}=require('playwright'),fs=require('fs'),path=require('path');
const target=process.env.PROTOTYPE_URL||'http://127.0.0.1:1322/?demo=1',out=path.resolve(process.env.MOSCOW_RESULT_DIR||'test-results/moscow-map');fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch(require('./browser-options.cjs')()),checks=[],errors=[];try{
 const ctx=await browser.newContext({viewport:{width:1440,height:1050}});ctx.setDefaultTimeout(15000);
 await ctx.addInitScript(()=>{
  window.captureTest={calls:0,stopped:0,cancel:false};
  const track={readyState:'live',getSettings:()=>({displaySurface:'browser'}),addEventListener(){},stop(){window.captureTest.stopped++;}};
  Object.defineProperty(navigator.mediaDevices,'getDisplayMedia',{value:async args=>{window.captureTest.calls++;window.captureTest.args=args;if(window.captureTest.cancel)throw new DOMException('Cancelled','NotAllowedError');return{getVideoTracks:()=>[track],getTracks:()=>[track]};}});
  window.MediaStreamTrackProcessor=class{constructor(){this.readable=new ReadableStream({start(controller){const c=document.createElement('canvas');c.width=640;c.height=360;const g=c.getContext('2d');g.fillStyle='#007bfc';g.fillRect(0,0,640,360);controller.enqueue(new VideoFrame(c,{timestamp:0}));}});}};
 });
 const p=await ctx.newPage();p.on('pageerror',e=>errors.push(e.message));const check=(name,ok)=>{checks.push({name,ok});if(!ok)throw Error(name);};await p.goto(target);await p.waitForSelector('[data-scene=P01]');
 const client=await ctx.newPage();client.on('pageerror',e=>errors.push(e.message));await client.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await client.waitForSelector('[data-scene=P01]');
 await p.locator('#chapters [data-story-stage="2"]').click();await p.waitForSelector('[data-scene=P02]');await client.waitForSelector('[data-scene=P02]');
 await p.locator('#scene-menu>summary').click();check('Stage menu lists its own slide without an exit shortcut',await p.locator('#stage-outline nav button').count()===1&&await p.getByRole('button',{name:'К выбранному проекту',exact:true}).count()===0);await p.locator('#scene-menu>summary').click();
 check('Company composition is shared and scaled',await p.locator('[data-scene=P02].presentation-canvas').count()===1&&await client.locator('[data-scene=P02].presentation-canvas').count()===1);
 check('Official source map is available only to manager',await p.locator('#company-map-controls').isVisible()&&await p.locator('#company-map-controls a').getAttribute('href')==='https://samolet.ru/'&&await client.locator('#company-map-controls').count()===0);
 await p.screenshot({path:path.join(out,'company-manager.png')});await client.screenshot({path:path.join(out,'company-client.png')});check('Company text fits shared composition',await p.locator('.presentation-canvas').evaluate(el=>el.scrollHeight<=1001));
 await p.locator('#share-catalog').click();await client.locator('#catalog-live').waitFor({state:'visible'});check('Project-map frames reach client',await client.locator('#catalog-live h1').innerText()==='Карта проектов Москвы'&&await client.locator('#catalog-frame').getAttribute('width')==='640');
 check('Capture requests browser tab without audio or own panel',await p.evaluate(()=>captureTest.args.audio===false&&captureTest.args.video.displaySurface==='browser'&&captureTest.args.selfBrowserSurface==='exclude'));
 check('Client map overlay contains no private controls',await client.locator('#catalog-live select,#catalog-live textarea,#catalog-live input').count()===0);
 await p.locator('#share-catalog').click();await client.locator('#catalog-live').waitFor({state:'hidden'});check('Stopping reveals the current company slide',await client.locator('[data-scene=P02]').isVisible()&&await p.evaluate(()=>captureTest.stopped===1));
 await p.evaluate(()=>captureTest.cancel=true);await p.locator('#share-catalog').click();await p.waitForFunction(()=>document.querySelector('#catalog-share-status').textContent.includes('Захват не запущен'));check('Cancelling capture keeps the current stage',await p.locator('[data-scene=P02]').count()===1&&!await client.locator('#catalog-live').isVisible());
 await p.locator('#next').click();await p.locator('#project-hub[open]').waitFor();check('Comparison is Moscow only',await p.locator('#hub-projects .hub-project').count()===3&&await p.locator('#hub-card-prigorod-lesnoe').count()===0&&(await p.locator('#hub-priority').innerText()).includes('Москва'));
 await p.screenshot({path:path.join(out,'moscow-project-choice.png')});await p.locator('#hub-card-eko-bunino button').click();await p.waitForSelector('[data-scene=U01]');check('Explicit project choice starts stage three',await p.locator('#chapters [aria-current]').getAttribute('data-story-stage')==='3');check('Project map controls leave the project story',!await p.locator('#company-map-controls').isVisible());
 check('No runtime errors',errors.length===0);console.log(JSON.stringify({passed:checks.length,errors}));
}finally{fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify({checks,errors},null,2));await browser.close();}})().catch(e=>{console.error(e);process.exit(1);});
