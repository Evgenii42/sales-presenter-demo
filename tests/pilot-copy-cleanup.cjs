const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const live=process.env.COPY_LIVE==='1',out='test-results/pilot-copy-cleanup'+(live?'-public':'');fs.mkdirSync(out,{recursive:true});
 const plan=JSON.parse(fs.readFileSync('content/pilot-2026-12-24/copy-cleanup.json')),before=JSON.parse(cp.execFileSync('git',['show',plan.base+':presentation-edits.json'],{maxBuffer:16*1024*1024})),doc=JSON.parse(fs.readFileSync('presentation-edits.json')),checks=[],errors=[];
 const check=(name,value)=>{checks.push({name,ok:!!value});assert.ok(value,name);console.log(name,true)};
 const sanitize=x=>{x=structuredClone(x);delete x.revision;for(const r of Object.values(x.scenes))for(const k of Object.keys(r.fields||{}))if(k.startsWith('manager-cue')||k==='infer-known-needs')delete r.fields[k];return x};
 check('Every client field, object, image and graph is unchanged',JSON.stringify(sanitize(doc))===JSON.stringify(sanitize(before)));
 check('All 51 copy changes match their exact receipts',plan.changes.length===51&&plan.changes.every(x=>['manager-cue','manager-cue-action','manager-cue-proof'].includes(x.field)&&before.scenes[x.key].fields[x.field]===x.before&&doc.scenes[x.key].fields[x.field]===x.after));
 for(const id of ['E01.1','E01.3'])check(id+' school/daycare facts preserved verbatim',Object.entries(before.scenes).filter(([k])=>{try{return JSON.parse(k)[1]===id}catch{return false}}).every(([k,r])=>JSON.stringify(r)===JSON.stringify(doc.scenes[k])));
 const b=await chromium.launch(require('./browser-options.cjs')()),c=await b.newContext({viewport:{width:1366,height:900}});c.setDefaultTimeout(30000);
 try{
  if(!live){await c.route('**/workspace-registry.json*',r=>r.fulfill({json:JSON.parse(fs.readFileSync('workspace-registry.json')),headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}}));await c.route('https://api.github.com/**',r=>r.abort())}
  else await c.route('https://api.github.com/**',r=>r.request().method()==='GET'?r.continue():r.abort());
  c.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));const p=await c.newPage();await p.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:1442/?demo=1&workspace=final');await p.waitForSelector('#editor-entry:not([disabled])');
  const q=await c.newPage();await q.goto(new URL(await p.locator('#client-link').getAttribute('href'),p.url()).href);await q.waitForSelector('#stage [data-scene]');
  for(const [id,needles]of [['B07',['200 мм','двухкамерные']],['S71.1',['газобетон 200 мм','Пеноблок / СКЦ','ПГП 80 мм']],['S76.2',['колясок и велосипедов']],['E04.1',['Куприна, 34/2','другой филиал']],['E04.2',['Фитаревская','27']],['C-611a4a8c-f423-5f57-b22a-dd9e4225a110',['23,5','78,8']]]){
   await p.evaluate(id=>PresenterSlideController.open(id),id);for(const a of[p,q])await a.waitForSelector('#stage [data-scene="'+id+'"]');await p.waitForFunction(text=>document.querySelector('#cue-proof')?.textContent.includes(text),needles[0]);const text=await p.locator('#cue-proof').textContent();
   check(id+' useful reference is rendered',needles.every(s=>text.includes(s))&&!/content\/|Источники и ограничения:|нет подтвержденных измерений тишины/i.test(text));
   check(id+' manager reference stays off the client stage',!(await q.locator('#stage').textContent()).includes(text.trim()));
  }
  check('No runtime exceptions',errors.length===0);
 }finally{await c.close();await b.close();fs.writeFileSync(out+'/checks.json',JSON.stringify({live,checks,errors},null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
