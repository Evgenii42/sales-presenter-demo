/* Inventory actual rendered common frames after selecting every available branch. No edits. */
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process'),{chromium}=require('playwright');
(async()=>{
 const out=process.env.MEDIA_AUDIT_OUT||'test-results/active-main-media';fs.mkdirSync(out,{recursive:true});const doc=JSON.parse(fs.readFileSync('presentation-edits.json')),registry=JSON.parse(fs.readFileSync('workspace-registry.json')),errors=[],frames=[];
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(20000);
 try{
  await c.addInitScript(()=>Object.defineProperty(navigator,'connection',{value:Object.assign(new EventTarget(),{saveData:true,effectiveType:'4g'})}));
  await c.route('**/workspace-registry.json*',r=>r.fulfill({json:registry,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort());await c.route('**/media/**',r=>r.abort());
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const ids=new Map();for(const entry of['P01','P02','U01','U05','U07','B06','B07','U15','C-1457d240-17db-4c24-9f62-4adbb125f71e']){
   await p.evaluate(id=>PresenterSlideController.open(id),entry);await p.waitForSelector('#stage [data-scene="'+entry+'"]');
   for(const selector of['#authored-answers [data-answer]:not([data-answer="0"])','#infrastructure-options button','#experience-options button','#visual-options button:not(:first-child)']){
    const buttons=p.locator(selector);for(let i=0;i<await buttons.count();i++){const button=buttons.nth(i);if(await button.isVisible()&&await button.getAttribute('aria-pressed')!=='true')await button.click()}
   }
   const nav=await p.evaluate(()=>PresenterSlideController.navigation());for(const item of nav.slides)ids.set(item.id,nav.stage);
  }
  for(const [id,stage]of ids){
   await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('#stage [data-scene="'+id+'"]');await p.waitForTimeout(70);
   const row=await p.evaluate(()=>{const a=document.querySelector('#stage [data-scene]'),v=a.querySelector('.scene-frame>video,.scene-frame>img');return{scene:a.dataset.scene,title:a.querySelector('h1')?.textContent,kind:v?.tagName==='VIDEO'?'video':v?'image':'none',source:v?.dataset.editorMediaSrc||v?.getAttribute('src'),original:v?.dataset.editorOriginalSrc,frameKey:JSON.stringify([a.dataset.project,a.dataset.scene,currentEdition,currentLiving,currentAccent,v?.dataset.editorOriginalSrc||'']),intro:a.querySelector('[data-scene-intro]')?.textContent||'',context:a.querySelector('[data-scene-context]')?.textContent||''}});
   row.stage=stage;if(row.source?.startsWith('media/')&&fs.existsSync(row.source)){const bytes=fs.readFileSync(row.source);row.bytes=bytes.length;row.sha256=crypto.createHash('sha256').update(bytes).digest('hex');if(row.kind==='video'){const ffprobe=process.env.FFPROBE_BIN||'C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/ffprobe.exe';row.probe=JSON.parse(cp.execFileSync(ffprobe,['-v','error','-show_entries','format=duration:stream=codec_name,width,height,avg_frame_rate','-of','json',row.source],{encoding:'utf8'}))}}
   frames.push(row);
  }
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/manifest.json',JSON.stringify({revision:doc.revision,frames,errors},null,2))}
 console.log(JSON.stringify({activeFrames:frames.length,videos:frames.filter(x=>x.kind==='video').length,uniqueVideos:new Set(frames.filter(x=>x.kind==='video').map(x=>x.source)).size,errors}));
})().catch(e=>{console.error(e);process.exitCode=1});
