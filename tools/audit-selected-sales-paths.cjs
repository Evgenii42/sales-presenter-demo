/* Measure selected itineraries, never infer meeting length from the whole library. */
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/first-seven-sales-review-2026-12-19',doc=JSON.parse(fs.readFileSync(out+'/candidate.json'));
 const snapshot=JSON.parse(fs.readFileSync(out+'/rendered-story.json')),media=JSON.parse(fs.readFileSync('content/meeting-2026-12-19/sales-story-review/media.json'));
 const inventory=JSON.parse(fs.readFileSync('outputs/video-chapters-courtyard-summary-2026-12-19/inventory.json')),durations=new Map([...inventory,...media].map(x=>[x.path,x.seconds]));
 const byId=new Map(snapshot.frames.map(x=>[x.id,x.media.find(m=>m.tag==='VIDEO')?.src?.split('/codex/edit/evgeniiz/')[1]]));for(const m of media)byId.set(m.scene,m.path);
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext();await c.route('**/presentation-edits.json*',r=>r.fulfill({json:doc}));const p=await c.newPage();await p.goto('http://127.0.0.1:1315/?demo=1&workspace=evgeniiz');await p.waitForSelector('#editor-entry:not([disabled])');const rows=[];
 try{for(const [stage,root,cases]of[[4,'U05',[[1],[2],[1,2]]],[5,'U07',[[1],[2],[3],[4],[1,2]]],[6,'B06',[[1],[2],[3],[4],[1,2],[1,2,3,4]]]])for(const choices of cases){
  const nav=await p.evaluate(({root,choices})=>{PresenterSlideController.open(root);PresenterSlideController.selectChoice(0);for(const n of choices)PresenterSlideController.selectChoice(n);return PresenterSlideController.navigation()},{root,choices});
  const films=nav.slides.filter(s=>byId.get(s.id)).map(s=>({id:s.id,path:byId.get(s.id),seconds:durations.get(byId.get(s.id))}));
  if(films.some(x=>!Number.isFinite(x.seconds)))throw Error('Missing frozen media duration');
  const unique=[...new Map(films.map(f=>[f.path,f])).values()];rows.push({stage,choices,slides:nav.slides.map(s=>({id:s.id,title:s.title})),films,allListedFilmSeconds:films.reduce((s,f)=>s+f.seconds,0),distinctFilmSeconds:unique.reduce((s,f)=>s+f.seconds,0),note:'Film time only; excludes discussion, still slides and maps. Same-city film has meeting-once autostart, manual replay remains possible.'});
 }fs.writeFileSync(out+'/selected-paths.json',JSON.stringify(rows,null,2));console.log(JSON.stringify(rows.map(x=>({stage:x.stage,choices:x.choices,screens:x.slides.length,filmSeconds:x.distinctFilmSeconds})),null,2));}finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
