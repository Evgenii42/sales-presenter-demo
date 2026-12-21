const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
(async()=>{const out=path.resolve('outputs/main-video-bands-2026-12-21'),legacy=JSON.parse(fs.readFileSync(out+'/legacy-source.json')),full=fs.readFileSync('outputs/eco-bunino-hugo/static/editor.css','utf8'),fix=full.slice(full.indexOf('/* Videos use their own intrinsic ratio;')),checks=[],errors=[];const b=await chromium.launch(require('../../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:1600,height:1000}});c.setDefaultTimeout(25000);const check=(name,ok)=>{checks.push({name,ok:!!ok});if(!ok)throw Error(name)};let p,q;
try{await c.route('**/'+legacy.src.split('/').at(-1),r=>r.fulfill({path:path.resolve(legacy.src),contentType:'video/webm'}));p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto((process.env.BANDS_BASE||'https://evgenii42.github.io/sales-presenter-demo/')+'?demo=1&bands-test=2');await p.waitForSelector('#editor-entry:not([disabled])');q=await c.newPage();q.on('pageerror',e=>errors.push(e.message));await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);
const open=async id=>{await p.evaluate(id=>PresenterSlideController.open(id),id);for(const a of[p,q])await a.waitForSelector('#stage [data-scene="'+id+'"]')};
await open('U01');const images=[];for(const a of[p,q]){const image=a.locator('#stage .scene-frame>img').first();await image.waitFor();images.push(await image.evaluate(i=>({fit:getComputedStyle(i).objectFit,rect:i.getBoundingClientRect().toJSON()})))}
for(const a of[p,q])await a.addStyleTag({content:fix});
for(const[i,a]of[p,q].entries()){const now=await a.locator('#stage .scene-frame>img').first().evaluate(i=>({fit:getComputedStyle(i).objectFit,rect:i.getBoundingClientRect().toJSON()}));check((i?'client':'manager')+' image fit/geometry unchanged',now.fit===images[i].fit&&Math.abs(now.rect.width-images[i].rect.width)<.2&&Math.abs(now.rect.height-images[i].rect.height)<.2)}
await open('T01.2');for(const a of[p,q])await a.waitForFunction(()=>document.querySelector('#stage video')?.videoWidth>0);
const audit=[];for(const [name,src,w,h]of[['16-9',null,1920,1080],['legacy',legacy.src,1536,746]]){
 if(src)for(const a of[p,q])await a.locator('#stage video').evaluate((v,src)=>{v.pause();v.src=new URL(src,location.href);v.load()},src);
 for(const a of[p,q])await a.waitForFunction(({w,h})=>{const v=document.querySelector('#stage video');return v?.videoWidth===w&&v.videoHeight===h},{w,h});
 for(const mode of['view','captions-below','editor']){
  for(const a of[p,q])await a.evaluate(mode=>{document.body.classList.toggle('editor-on',mode==='editor');document.querySelector('#stage video').parentElement.classList.toggle('video-captions-below',mode==='captions-below')},mode);
  for(const[i,a]of[p,q].entries()){
   const v=a.locator('#stage video'),r=await v.evaluate(v=>{const r=v.getBoundingClientRect(),s=getComputedStyle(v),f=getComputedStyle(v.parentNode);return{width:v.videoWidth,height:v.videoHeight,ratio:r.width/r.height,fit:s.objectFit,background:s.backgroundColor,parentBackground:f.backgroundColor,rect:r.toJSON()}});audit.push({name,mode,window:i?'client':'manager',...r});const label=name+'/'+mode+'/'+(i?'client':'manager');check(label+' complete intrinsic ratio',Math.abs(r.ratio-w/h)<.002);check(label+' no dark fill or cover',r.background==='rgb(255, 255, 255)'&&r.fit==='contain');await v.screenshot({path:out+'/'+name+'-'+mode+'-'+i+'.jpg'});
  }
 }
}
if(process.env.BANDS_BASE){const r=await c.request.get(new URL('editor.css',process.env.BANDS_BASE).href);check('Actual canonical CSS served locally',await r.text()===full)}
fs.writeFileSync(out+'/geometry.json',JSON.stringify(audit,null,2));check('No runtime exceptions',!errors.length)
}catch(e){errors.push(e.stack||String(e));if(p)await p.screenshot({path:out+'/failure.jpg'})}finally{fs.writeFileSync(out+'/local-checks.json',JSON.stringify({checks,errors},null,2));await b.close();console.log({checks:checks.length,errors});if(errors.length)process.exitCode=1}})();
