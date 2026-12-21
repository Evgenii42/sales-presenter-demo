/* Convert supplied author content to the existing editor schema, using actual rendered frame keys. */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),crypto=require('crypto');
(async()=>{const out=path.resolve('outputs/nikita-import-2026-12-11'),prepared=path.join(out,'prepared'),source=JSON.parse(fs.readFileSync(path.join(prepared,'source.json'),'utf8')),data=source.data,doc=JSON.parse(fs.readFileSync(path.join(prepared,'definitions.json'),'utf8')),browser=await chromium.launch(require('../tests/browser-options.cjs')());try{
 const c=await browser.newContext({viewport:{width:1600,height:1100}}),target=process.env.PROTOTYPE_URL||'http://127.0.0.1:1345/?demo=1&workspace=nikitas';c.setDefaultTimeout(20000);
 await c.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin===new URL(target).origin&&u.pathname.endsWith('/workspace-registry.json'))return r.fulfill({json:JSON.parse(fs.readFileSync('workspace-registry.json','utf8')),headers:{'X-Presenter-Test-Fixture':'1'}});if(u.origin===new URL(target).origin&&u.pathname.endsWith('/presentation-edits.json'))return r.fulfill({json:doc,headers:{'X-Presenter-Test-Fixture':'1'}});if(u.host==='api.github.com')return r.fulfill({status:403,json:{}});if(u.host==='raw.githubusercontent.com'){const match=u.pathname.match(/media\/editor\/[a-f0-9-]+\.webp$/);if(match&&fs.existsSync(path.join(prepared,match[0])))return r.fulfill({body:fs.readFileSync(path.join(prepared,match[0])),contentType:'image/webp'});return r.fulfill({status:404});}return r.continue();});
 const p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(target);await p.waitForSelector('#editor-entry:not([disabled])');
 const graphs=await p.evaluate(({doc,source})=>{const result={};for(const stage of [1,2,3,4,5,6,7,8,9,10]){
  const definition=RouteGraphModel.definition(doc,stage);let links=RouteGraphModel.defaults(doc,stage).filter(line=>{const [from,to]=line.split('|');return from!==definition.exit&&definition.ids.includes(from)&&definition.ids.includes(to);});for(const gate of source.data.gates.filter(g=>g.stage===stage)){
   links=links.filter(line=>line.split('|')[0]!==gate.gate);
   const f=doc.scenes['$screen:'+gate.gate].fields;for(const k of Object.keys(f).filter(k=>k.startsWith('next-')))links.push(`${gate.gate}|${f[k]}|answer${k.slice(5)}`);
   for(const b of source.data.branches.filter(b=>b.stage===stage))links.push(`${source.summaries[b.code]}|${brandManagerContent.branchOutlines[b.code][0].scene}|any`);
  }try{result[RouteGraphModel.key(stage)]=RouteGraphModel.validate(links,doc,stage);}catch(e){const ids=RouteGraphModel.ids(doc,stage);throw Error('Stage '+stage+' '+e.message+' '+JSON.stringify(links.filter(s=>s.split('|').slice(0,2).some(id=>!ids.includes(id)))));}
 }return result;},{doc,source});Object.assign(doc.layout,graphs);await p.reload();await p.waitForSelector('#editor-entry:not([disabled])');
 const mapping=[];
 for(const item of [...data.screens,...data.branches]){
  const isBranch=!!item.gate,id=isBranch?source.summaries[item.code]:item.code;await p.evaluate(id=>PresenterSlideController.open(id),id);await p.waitForSelector('[data-scene="'+id+'"]');
  const count=isBranch?0:(source.questions[item.code]?.length||0),keys=[];
  for(let answer=0;answer<=count;answer++){
   if(count)await p.evaluate(answer=>PresenterSlideController.selectChoice(answer,true),answer);
   await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   const key=await p.evaluate(()=>{const s=document.querySelector('#stage [data-scene]'),h=s.querySelector('.scene-frame>img,.scene-frame>video');return JSON.stringify([s.dataset.project,s.dataset.scene,currentEdition,currentLiving,currentAccent,h?.dataset.editorOriginalSrc||h?.getAttribute('src')||'']);});
   const record=structuredClone(doc.scenes[key]||{fields:{},objects:[],images:{}});
   // Replace authored client visuals, retain unrelated record fields outside this supplied content.
   for(const k of Object.keys(record.fields))if(k.startsWith('slide-meta-')||k.startsWith('overlay-layer-'))delete record.fields[k];
   Object.assign(record.fields,{title:item.title,intro:item.subtitle||'',context:item.text||'','manager-cue':item.speech||item.cue||'','manager-cue-action':item.action||'','manager-cue-title':item.title,'manager-cue-proof':[...(item.bz?.lines||[]).map(t=>'• '+t),...(item.bz?.check||[]).map(t=>'Проверить: '+t)].join('\n'),'manager-archive-cue':item.cue||'','manager-archive-bz-title':item.bz?.title||''});
   record.objects=[];record.images={};record.captions=(item.chips||[]).map((chip,i)=>({id:'nikita-'+item.code+'-'+i,text:chip.text}));delete record.positions;
   if(item.image){const entry=source.assets.find(a=>a.source==='assets/'+item.image+'.jpg');if(!entry)throw Error('Missing media '+item.image);record.images.hero={src:entry.path,fit:/layout|plan/.test(item.image)?'contain':'cover'};}
   for(const[cardIndex,card]of (item.cards||[]).entries()){
    Object.assign(record.fields,{['evidence-title-'+cardIndex]:card.title,['evidence-text-'+cardIndex]:card.desc,['evidence-caption-'+cardIndex]:''});
    const entry=source.assets.find(a=>a.source==='assets/'+card.image+'.jpg');record.images['card-'+cardIndex]={src:entry.path,fit:'cover'};
   }
   doc.scenes[key]=record;keys.push(key);
  }
  mapping.push({source:item.code,target:id,frames:keys});console.log(item.code,keys.length);
 }
 const global=doc.scenes.$global||{fields:{},objects:[],images:{}};
 // Keep the ten agreed stage names; the archive's alternative names remain in its source package.
 doc.scenes.$global=global;doc.revision=crypto.randomUUID();doc.updatedAt=new Date().toISOString();
 const validated=await p.evaluate(doc=>PresenterEditsModel(PresenterImages).validateDoc(doc),doc);if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync(path.join(prepared,'next.json'),JSON.stringify(validated,null,2)+'\n');fs.writeFileSync(path.join(out,'mapping.json'),JSON.stringify({sourceArchive:source.archiveSha256,branch:'codex/edit/nikitas',before:source.authorHead,items:mapping,frames:mapping.reduce((n,m)=>n+m.frames.length,0),records:Object.keys(validated.scenes).length,bytes:Buffer.byteLength(JSON.stringify(validated)),assets:source.assets.length},null,2));
 console.log('Prepared',mapping.length,'items; document',Object.keys(validated.scenes).length,'records');await c.close();
 }finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1)});
