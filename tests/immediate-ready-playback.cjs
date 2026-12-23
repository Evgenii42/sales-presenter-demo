/* Native decode plus controlled readiness/state regressions for the manager-owned policy. */
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const checks=[],errors=[],out='test-results/immediate-ready-playback';fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch(require('./browser-options.cjs')());
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 const html=fs.readFileSync('outputs/eco-bunino-hugo/static/index.html','utf8').match(/<section id="media-controls"[\s\S]*?<\/section>/)[0];
 async function page(){const p=await b.newPage();p.on('pageerror',e=>errors.push(e.message));await p.route('https://example.test/**',r=>r.abort());await p.setContent('<body data-role="manager">'+html+'<section id="stage"></section></body>');await p.evaluate(()=>{window.extraFetches=0;window.fetch=()=>{extraFetches++;throw Error('Unexpected full-file fetch')}});await p.addScriptTag({path:'outputs/eco-bunino-hugo/static/media-controls.js'});return p;}
 try{
  const p=await page();
  await p.evaluate(()=>{
   window.policy=(key='A',extra={})=>document.dispatchEvent(new CustomEvent('presenter:media-policy',{detail:{key,review:true,delay:2000,...extra}}));
   window.fixture=(name,settings={})=>{
    const v=document.createElement('video');v.preload='none';v.dataset.editorMediaSrc=name+'.webm';v.dataset.editorImageTarget='hero';v.setAttribute('src','https://example.test/'+name+'.webm');
    const s={ready:0,paused:true,ended:false,end:0,calls:0,reject:false,...settings};v.test=s;
    for(const [k,f]of Object.entries({readyState:()=>s.ready,paused:()=>s.paused,ended:()=>s.ended,duration:()=>10,error:()=>null,buffered:()=>({length:s.end?1:0,start:()=>0,end:()=>s.end})}))Object.defineProperty(v,k,{get:f});
    v.play=()=>{s.calls++;s.at=performance.now();if(s.reject)return Promise.reject(Object.assign(Error('blocked'),{name:'NotAllowedError'}));s.paused=false;v.dispatchEvent(new Event('play'));return Promise.resolve()};v.pause=()=>{s.paused=true;v.dispatchEvent(new Event('pause'))};
    window.v=v;document.querySelector('#stage').replaceChildren(v);return s;
   };
   fixture('first');policy();
  });
  check('Not-ready player waits',await p.evaluate(()=>v.test.calls===0));
  await p.evaluate(()=>{v.test.ready=2;v.dispatchEvent(new Event('loadeddata'))});
  check('Partial first frame alone does not force a network movie',await p.evaluate(()=>v.test.calls===0));
  const immediate=await p.evaluate(()=>{const t=performance.now();v.test.ready=3;v.test.end=2;v.dispatchEvent(new Event('canplay'));return{calls:v.test.calls,ms:v.test.at-t,marked:!!v.dataset.autoReadyAt}});
  check('Native canplay starts in the same event, without two seconds',immediate.calls===1&&immediate.ms<100);
  check('Partial playback readiness does not claim full buffering',!immediate.marked);
  await p.locator('[data-media-play]').click();await p.evaluate(()=>{for(const n of ['progress','canplay','timeupdate'])v.dispatchEvent(new Event(n));policy()});
  check('Manual pause survives recurring readiness and reconcile',await p.evaluate(()=>v.test.paused&&v.test.calls===1));
  await p.evaluate(()=>{v.test.end=10;v.dispatchEvent(new Event('progress'))});
  check('Full native buffering still releases the selected-next gate',await p.evaluate(()=>!!v.dataset.autoReadyAt));
  await p.evaluate(()=>{fixture('editing',{ready:4,end:10});policy('editing',{editing:true});policy('editing',{editing:false})});
  check('Editor visit prevents an automatic restart on exit',await p.evaluate(()=>v.test.calls===0));
  await p.locator('[data-media-play]').click();check('Manual Play remains available after editing',await p.evaluate(()=>v.test.calls===1&&!v.test.paused));
  await p.evaluate(()=>{fixture('blocked',{ready:3,reject:true});policy('blocked')});await p.waitForFunction(()=>document.querySelector('[data-media-status]').textContent.includes('Нажмите'));
  await p.evaluate(()=>{v.dispatchEvent(new Event('canplay'));policy('blocked')});
  check('Rejected autoplay does not retry on events',await p.evaluate(()=>v.test.calls===1));
  await p.evaluate(()=>{fixture('ended',{ready:4,end:10,ended:true});policy('ended');v.dispatchEvent(new Event('canplay'))});
  check('Ended movie holds its last frame',await p.evaluate(()=>v.test.calls===0));
  await p.evaluate(()=>{fixture('once',{ready:4,end:10});policy('once',{once:true});fixture('once',{ready:4,end:10});policy('once-back',{once:true})});
  check('Once-per-meeting movie is not replayed on Back',await p.evaluate(()=>v.test.calls===0));
  await p.evaluate(()=>{fixture('changed',{ready:3});policy('changed');v.pause();v.test.calls=0;v.setAttribute('src','https://example.test/replacement.webm');policy('changed')});
  check('Same DOM with a different source owns a new attempt',await p.evaluate(()=>v.test.calls===1&&!v.test.paused));
  await p.evaluate(()=>{fixture('seek');policy('seek');document.querySelector('[data-media-seek]').value='2';document.querySelector('[data-media-seek]').dispatchEvent(new Event('change'));v.test.ready=4;v.dispatchEvent(new Event('canplay'))});
  check('Manual seek while loading prevents a later automatic start',await p.evaluate(()=>v.test.calls===0));
  check('No duplicate confirmation fetch',await p.evaluate(()=>extraFetches===0));
  await p.close();
  const q=await page(),bytes=fs.readFileSync('outputs/eco-bunino-hugo/static/media/stage9/01-finished-life-r02-5afcc140bb57.webm').toString('base64');
  await q.evaluate(data=>{const v=document.createElement('video');v.muted=true;v.playsInline=true;v.dataset.editorImageTarget='hero';v.dataset.editorMediaSrc='real.webm';v.src=URL.createObjectURL(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))],{type:'video/webm'}));window.v=v;window.loadedAt=0;v.addEventListener('loadeddata',()=>loadedAt=performance.now(),{once:true});v.addEventListener('play',()=>window.playedAt=performance.now(),{once:true});document.querySelector('#stage').append(v);document.dispatchEvent(new CustomEvent('presenter:media-policy',{detail:{key:'native',review:true,delay:2000}}))},bytes);
  await q.waitForFunction(()=>v.currentTime>.15&&!v.paused);
  check('Real VP9 Blob decodes and plays without the artificial delay',await q.evaluate(()=>playedAt-loadedAt<500&&!v.loop&&!v.controls&&extraFetches===0));
  await q.locator('[data-media-play]').click();await q.waitForTimeout(300);check('Real native pause is retained',await q.evaluate(()=>v.paused));
  check('No browser exceptions',errors.length===0);
 }finally{await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
