import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {root,readJSON,writeJSON,openDB} from './db.mjs';
import {retrieve} from './retrieval.mjs';
import {retrieveV2} from './retrieval-v2.mjs';
const port=8777;
const db=await openDB();
const modes=['plain','guide','manual','retrieval'];
const names={plain:'Бриф',guide:'Бриф и руководство',manual:'Примеры редактора',retrieval:'Примеры из RAG'};
const datasets={v1:{title:'Первый эксперимент',path:'',briefs:'data/briefs.json'},'v2-development':{title:'Версия 2 · исходные брифы',path:'iterations/v2/development',briefs:'data/briefs.json'},'v2-validation':{title:'Версия 2 · новые брифы',path:'iterations/v2/validation',briefs:'iterations/v2/data/validation-briefs.json'},'v3-development':{title:'Gemini через n8n · исходные брифы',path:'iterations/v3/development',briefs:'data/briefs.json'},'v3-validation':{title:'Gemini через n8n · новые брифы',path:'iterations/v3/validation',briefs:'iterations/v2/data/validation-briefs.json'}};
datasets['v3-fresh']={title:'Новый процесс · план сцены',path:'iterations/v3/fresh',briefs:'iterations/v3/fresh-scene-briefs.json'};
datasets['v4-validation']={title:'Исследование v4 · 6 новых заданий',path:'iterations/v4/validation',briefs:'iterations/v4/validation-briefs.json'};
datasets['v5-validation']={title:'Структура текста · 6 заданий L',path:'iterations/v5/validation',briefs:'iterations/v5/validation-briefs.json',research:true,acceptanceSet:true,description:'Отделение клиентского рассказа, подписей и заметок менеджера. Шесть новых заданий на момент первой проверки. Последующие правки на L являются разработкой.',arms:[{mode:'previous_r1',file:'previous_r1',name:'Kimi · прежний процесс R1'},{mode:'structured_kimi',file:'kimi',name:'Kimi · отдельные поля сцены'},{mode:'structured_gemini',file:'gemini',name:'Gemini · отдельные поля сцены'},{mode:'author_edit',file:'author_edit',name:'Codex · авторская редакция'}]};
datasets['v6-validation']={title:'Точечная редактура · 6 новых заданий M',path:'iterations/v6/validation',briefs:'iterations/v6/validation-briefs.json',research:true,acceptanceSet:true,description:'Черновик Kimi, критика Gemini через n8n, точечные замены Kimi. Шесть новых заданий M. Ни один приемочный балл не использован для доработки до этой проверки.',arms:[{mode:'baseline',file:'baseline',name:'Kimi · до точечных замен'},{mode:'candidate',file:'candidate',name:'Kimi + критика Gemini · точечные замены'}]};
datasets['v7-development']={title:'Автор и способ подачи · разработка на L',path:'iterations/v7/development',briefs:'iterations/v5/validation-briefs.json',research:true,acceptanceSet:false,description:'Разработка на уже использованных L: прежний Kimi, обращение на вы, сокращенный запрос, Muse Spark и Beam. Эти баллы служат выбору способа; независимая приемка проводится на N.',arms:[{mode:'previous_r1',file:'previous_r1',name:'Kimi · прежний R1'},{mode:'address_isolated',file:'address_isolated',name:'Kimi · только обращение на вы'},{mode:'address_only',file:'address_only',name:'Kimi · обращение и краткая инструкция типа'},{mode:'direct_kimi',file:'direct_kimi',name:'Kimi · краткий запрос'},{mode:'direct_muse',file:'direct_muse',name:'Muse Spark · тот же краткий запрос'},{mode:'direct_beam',file:'direct_beam',name:'Beam · тот же краткий запрос'}]};
datasets['v7-validation']={title:'Краткий запрос · 6 новых заданий N',path:'iterations/v7/validation',briefs:'iterations/v7/validation-briefs.json',research:true,acceptanceSet:true,description:'Способ выбран на L и зафиксирован до генерации N. Сравниваем краткий запрос Kimi с прежним R1. Новые задачи включают известную аренду, самостоятельность отца, неизвестную функцию комнаты и смешанный транспорт.',arms:[{mode:'baseline',file:'baseline',name:'Kimi · прежний R1'},{mode:'candidate',file:'candidate',name:'Kimi · краткий авторский запрос'}]};
for(const [id,version,title] of [['v9-writing','v9','GigaChat локально · разработка на N'],['v11-writing','v11','T-lite локально · разработка на N']]){
 const model=version==='v9'?'GigaChat 3.1 Q6_K':'T-lite 2.1 Q6_K';
 datasets[id]={title,path:`iterations/${version}/compare`,briefs:'iterations/v7/validation-briefs.json',research:true,acceptanceSet:false,description:`${model}, один случай и строгая схема. Сравнение с сохраненным Kimi на уже использованных N. Рецензент Gemini другого семейства; это один рецензент, не прохождение исходного порога двух моделей. T-lite является российским дообучением Qwen3; компактный локальный GigaChat не равен облачному флагману.`,arms:[{mode:'kimi_current',file:'kimi_current',name:'Kimi · сохраненный контроль'},...(version==='v9'?[{mode:'local_batch',file:'local_batch',name:model+' · пакет из шести'}]:[]),...['baseline','world','r1_world'].map(mode=>({mode:'local_'+mode,file:'local_'+mode,name:model+' · '+({baseline:'один случай и схема',world:'разделение жизни и показа',r1_world:'микродействия и разделение'}[mode])}))]};
}
datasets['v11-tuning']={title:'Настройки T-lite · разработка на N',path:'iterations/v11/tuning-compare',briefs:'iterations/v7/validation-briefs.json',research:true,acceptanceSet:false,description:'Тот же запрос, схема, seed и N. Меняются вместе температура 0,6 и presence penalty 1,0 по примеру разработчика. Сравнение с общими настройками и Kimi. Один независимый по семейству рецензент Gemini; это разработка, не новая приемка.',arms:[{mode:'kimi_current',file:'kimi_current',name:'Kimi · сохраненный контроль'},{mode:'local_baseline',file:'local_baseline',name:'T-lite · общие настройки'},{mode:'local_author_settings',file:'local_author_settings',name:'T-lite · настройки из примера разработчика'}]};
function optional(name,fallback=null){try{return readJSON(name);}catch{return fallback;}}
function currentDataset(url){return Object.hasOwn(datasets,url.searchParams.get('dataset'))?url.searchParams.get('dataset'):'v1';}
function collected(dataset,mode,rep){
 if(dataset==='v1')return optional(`results/${mode}__${rep}.json`);
 if(datasets[dataset].research){
  const arm=datasets[dataset].arms.find(x=>x.mode===mode),run=arm&&optional(`${datasets[dataset].path}/${arm.file}.json`);
  return rep===1&&run?{...run,all_briefs_once:run.answers.length===6}:null;
 }
 if(dataset==='v3-fresh'||dataset==='v4-validation'){
  const run=optional(`${datasets[dataset].path}/${mode}.json`);
  return rep===1&&run?{...run,all_briefs_once:run.answers.length===(dataset==='v3-fresh'?4:6)}:null;
 }
 const folder=datasets[dataset].path,answers=[];
 for(let i=0;i<4;i++)answers.push(...(optional(`${folder}/${mode}__${rep}__${i}.json`)?.answers||[]));
 return answers.length?{answers,all_briefs_once:answers.length===12}:null;
}
function variants(id,rep,dataset='v1'){
 if(datasets[dataset].research)return rep===1?datasets[dataset].arms.map(arm=>{const answer=collected(dataset,arm.mode,1)?.answers.find(x=>x.id===id);return answer?{mode:arm.mode,name:arm.name,answer,key:crypto.createHash('sha256').update(`${id}:${arm.mode}:${dataset}:research-ui`).digest('hex').slice(0,12)}:null;}).filter(Boolean).sort((a,b)=>a.key.localeCompare(b.key)):[];
 if(dataset==='v4-validation')return rep===1?['baseline','candidate'].map(mode=>{const answer=collected(dataset,mode,1)?.answers.find(x=>x.id===id);return answer?{mode,name:mode==='baseline'?'Gemini · прежний процесс':'Kimi · инструкция R1 после исследования',answer,key:crypto.createHash('sha256').update(`${id}:${mode}:validation-v4-ui`).digest('hex').slice(0,12)}:null;}).filter(Boolean).sort((a,b)=>a.key.localeCompare(b.key)):[];
 if(dataset==='v3-fresh')return rep===1?['baseline','candidate'].map(mode=>{const answer=collected(dataset,mode,1)?.answers.find(x=>x.id===id);return answer?{mode,name:mode==='baseline'?'Gemini · прежний процесс':'Gemini · план сцены и смысловая проверка',answer,key:crypto.createHash('sha256').update(`${id}:${mode}:fresh-contract-v1`).digest('hex').slice(0,12)}:null;}).filter(Boolean).sort((a,b)=>a.key.localeCompare(b.key)):[];
 if(dataset.startsWith('v3-')){
  const split=dataset.endsWith('development')?'development':'validation';
  const values=['guide','rag'].map(mode=>{const answer=collected(dataset,mode,rep)?.answers.find(x=>x.id===id);return answer?{mode,name:mode==='guide'?'Gemini · руководство':'Gemini · руководство и RAG',answer}:null;}).filter(Boolean);
  const old=split==='development'?optional('results/manual__1.json')?.answers:[];
  if(split==='validation')for(let i=0;i<4;i++)old.push(...(optional(`iterations/editorial-release/baseline-validation/batch-${i}.json`)?.answers||[]));
  if(rep===1){const answer=old?.find(x=>x.id===id);if(answer)values.push({mode:'previous_manual',name:'Предыдущий процесс · DeepSeek с примерами',answer});}
  const refined=optional(`iterations/v3/refined/${split}.json`)?.answers.find(x=>x.id===id);
  if(rep===1&&refined)values.push({mode:'refined',name:'Gemini · после редакторского разбора',answer:refined});
  const acceptance=optional(`iterations/v3/acceptance/${split}.json`)?.answers.find(x=>x.id===id);
  if(rep===1&&acceptance)values.push({mode:'acceptance',name:'Gemini · после двух внешних ревью',answer:acceptance});
  return values.map(v=>({...v,key:crypto.createHash('sha256').update(`${split}:${id}:${v.mode}:gemini-v3-fixed`).digest('hex').slice(0,12)})).sort((a,b)=>a.key.localeCompare(b.key));
 }
 if(dataset!=='v1'){
  const subset=dataset.endsWith('development')?'development':'validation';
  const values=['guide','rag'].map(mode=>{const run=collected(dataset,mode,rep),answer=run?.answers.find(x=>x.id===id);return answer?{mode,name:mode==='guide'?'Новый процесс без RAG':'Новый процесс с RAG',answer}:null;}).filter(Boolean);
  if(subset==='development'){const answer=optional(`results/manual__${rep}.json`)?.answers.find(x=>x.id===id);if(answer)values.push({mode:'previous_manual',name:'Предыдущая версия с примерами',answer});}
  return values.map(v=>({...v,key:crypto.createHash('sha256').update(`${subset}:${id}:${rep}:${v.mode}:v2`).digest('hex').slice(0,12)})).sort((a,b)=>a.key.localeCompare(b.key));
 }
 const found=modes.map(mode=>{const run=optional(`results/${mode}__${rep}.json`);const answer=run?.answers?.find(x=>x.id===id);return answer?{mode,answer,checks:run.checks[id]}:null;}).filter(Boolean);
 return found.map(x=>({...x,key:crypto.createHash('sha256').update(`${id}:${rep}:${x.mode}:editorial-v1`).digest('hex').slice(0,12)})).sort((a,b)=>a.key.localeCompare(b.key));
}
const server=http.createServer(async(req,res)=>{
 const url=new URL(req.url,`http://127.0.0.1:${port}`);
 const dataset=currentDataset(url),config=datasets[dataset];
 const json=(value,status=200)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(value));};
 try{
  if(req.method==='GET' && url.pathname==='/'){
   res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(fs.readFileSync(path.join(root,'ui/index.html')));return;
  }
  if(req.method==='GET' && url.pathname==='/app.js'){
   res.writeHead(200,{'Content-Type':'text/javascript; charset=utf-8','Cache-Control':'no-store'});res.end(fs.readFileSync(path.join(root,'ui/app.js')));return;
  }
  if(req.method==='GET' && url.pathname==='/api/datasets')return json(Object.entries(datasets).map(([id,c])=>({id,title:c.title})));
  if(req.method==='GET' && url.pathname==='/api/meta'){
   if(config.research){
    const summary=optional(`${config.path}/reviews/summary.json`);
    if(summary){summary.research_snapshot=true;summary.description=config.description;summary.acceptanceSet=config.acceptanceSet;summary.armNames=Object.fromEntries(config.arms.map(x=>[x.mode,x.name]));summary.formalByArm=Object.fromEntries(config.arms.map(x=>{const checks=collected(dataset,x.mode,1)?.formal_checks;return [x.mode,checks?`${checks.filter(c=>c.passed).length} / ${checks.length}`:'не проверено'];}));summary.extraGroups=optional(`${config.path}/supplementary-gemini/summary.json`)?.groups;}
    return json({dataset,title:config.title,index:optional('iterations/v2/data/index-manifest.json'),research:true,expectedRuns:config.arms.length,summary,runs:config.arms.map(({mode})=>{const run=collected(dataset,mode,1);return run?{mode,rep:1,complete:run.all_briefs_once,answers:run.answers.length}:null;}).filter(Boolean)});
   }
   if(dataset==='v4-validation'){
    const summary=optional('iterations/v4/validation/summary.json');
    if(summary)summary.validation_v4=true;
    return json({dataset,title:config.title,index:optional('iterations/v2/data/index-manifest.json'),summary,runs:['baseline','candidate'].map(mode=>{const run=collected(dataset,mode,1);return run?{mode,rep:1,complete:run.all_briefs_once,answers:run.answers.length}:null;}).filter(Boolean)});
   }
   const split=dataset.endsWith('development')?'development':'validation';
   const acceptance=dataset.startsWith('v3-')?optional(`iterations/v3/acceptance/${split}-summary.json`):null;
   if(acceptance)acceptance.groups=acceptance.groups.map(g=>({...g,mode:g.mode==='refined'?'acceptance':g.mode}));
   return json({dataset,title:config.title,index:optional('iterations/v2/data/index-manifest.json')||optional('data/index-manifest.json'),retrieval:optional('results/retrieval-metrics.json'),summary:optional(dataset==='v1'?'results/summary.json':dataset==='v3-fresh'?`${config.path}/summary.json`:dataset.startsWith('v3-')?`${config.path}/review-summary.json`:`${config.path}/summary.json`),refinedSummary:dataset.startsWith('v3-')&&dataset!=='v3-fresh'?optional(`iterations/v3/refined/${split}-summary.json`):null,acceptanceSummary:dataset==='v3-fresh'?null:acceptance,runs:(dataset==='v1'?modes:dataset==='v3-fresh'?['baseline','candidate']:['guide','rag']).flatMap(mode=>(dataset.startsWith('v3-')?[1]:[1,2]).map(rep=>{const run=collected(dataset,mode,rep);return run?{mode,name:names[mode]||mode,rep,complete:run.all_briefs_once,answers:run.answers.length}:null;})).filter(Boolean)});
  }
  if(req.method==='GET' && url.pathname==='/api/briefs')return json(readJSON(config.briefs).briefs.map(({id,title,brief})=>({id,title,brief})));
  if(req.method==='GET' && url.pathname==='/api/corpus')return json(optional('iterations/v2/data/corpus.json')||readJSON('data/corpus.json'));
  if(req.method==='GET' && url.pathname==='/api/fact-filters')return json({controls:optional('iterations/v13/controls.json'),results:[...['v13','v14'].flatMap(version=>['gigachat','tlite'].map(model=>{const d=optional(`iterations/${version}/${model}/summary.json`);return d?{version,model,...d}:null;}))].filter(Boolean)});
  if(req.method==='GET' && url.pathname==='/api/compare'){
   const id=url.searchParams.get('id'),rep=Number(url.searchParams.get('rep')||1),reveal=url.searchParams.get('reveal')==='true';
   const group=url.searchParams.get('group');
   const filtered=variants(id,rep,dataset).filter(v=>!dataset.startsWith('v3-')||dataset==='v3-fresh'||!group||(group==='editorial'?['previous_manual','refined','acceptance']:['previous_manual','guide','rag']).includes(v.mode));
   return json(filtered.map((v,i)=>({key:v.key,label:String.fromCharCode(65+i),answer:v.answer,...(reveal?{mode:v.name||names[v.mode],checks:v.checks}:{})})));
  }
  if(req.method==='GET' && url.pathname==='/api/search'){
   const q=(url.searchParams.get('q')||'').trim().slice(0,500);if(q.length<3)return json({selected:[]});
   const format=url.searchParams.get('format')||'';
   return json(await retrieveV2(db,q,format,2));
  }
  if(req.method==='GET' && url.pathname==='/api/export-reviews')return json(optional('results/human-reviews.json',[]));
  if(req.method==='POST' && url.pathname==='/api/review'){
   if(req.headers.origin!==`http://127.0.0.1:${port}` || !req.headers['content-type']?.startsWith('application/json'))return json({error:'origin or content type'},403);
   let body='';for await(const chunk of req){body+=chunk;if(body.length>10000)return json({error:'body too large'},413);}
   const review=JSON.parse(body),possible=variants(review.brief_id,Number(review.rep),dataset);
   const chosen=possible.find(x=>x.key===review.preferred_key);if(!chosen && review.preferred_key!=='tie')return json({error:'unknown variant'},400);
   const stored=optional('results/human-reviews.json',[]);stored.push({dataset,brief_id:review.brief_id,rep:Number(review.rep),preferred_key:review.preferred_key,mode:chosen?.mode||'tie',comment:String(review.comment||'').slice(0,3000),created_at:new Date().toISOString(),source:'human_ui'});
   writeJSON('results/human-reviews.json',stored);return json({saved:true});
  }
  return json({error:'not found'},404);
 }catch(error){console.error(error.name,error.message);json({error:'operation failed'},500);}
});
server.listen(port,'127.0.0.1',()=>console.log(`Editorial RAG lab: http://127.0.0.1:${port}`));
for(const signal of ['SIGTERM','SIGINT'])process.on(signal,()=>server.close(async()=>{await db.close();process.exit(0);}));
