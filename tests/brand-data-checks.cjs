// Pure checks: usable by Node and by an isolated V8 with supplied source strings.
function verifyBrandData(sources) {
 const prefix='outputs/eco-bunino-hugo/static/';
 const syntax=Object.entries(sources).map(([file,source])=>{
  try{new Function(source);return {file,passed:true};}
  catch(error){return {file,passed:false,error:String(error)};}
 });
 if(syntax.some(item=>!item.passed))return {syntax,checks:[],assets:[],uncoveredVariants:[]};
 const modules=['story-public.js','projects.js','audience-story.js','eco-layouts.js','living-scenes.js','visual-context.js','story-manager.js','brand-public.js','brand-manager.js'];
 // Only data helpers are executed. The renderer's application entry is omitted.
 const prelude='const ResizeObserver=class{observe(){}}; const document={body:{dataset:{role:"manager"}},getElementById:()=>({})}; const kimiCopy={},kimiManagerCopy={},geminiCopy={},geminiManagerCopy={},deepseekCopy={},deepseekManagerCopy={},revisedCopy={};\n';
 const show=sources[prefix+'show.js'].split('PresenterWorkspace.ready.then(() => {')[0].split('if (location.protocol === "file:")')[0];
 const bundle=prelude+modules.map(file=>sources[prefix+file]).join('\n')+'\n'+show+'\nreturn {publicStory,managerStory,brandContent,brandManagerContent,audienceArt,livingProfiles,livingFrame,frameFor,phaseFor,artworkUrl,brandFrameFor,brandVisualOption,visualContexts,projectScenes,copyLine,comparisonFrameCopy,setComparisonScene(id){currentScene=id;currentProject=demoProject;currentLiving="";currentAccent=0;}};';
 const api=new Function(bundle)();
 const checks=[],assets=new Set();
 const check=(name,ok,details)=>checks.push({name,passed:!!ok,...(details===undefined?{}:{details})});
 check('Real content modules initialize together',true);
 for(const [id,content]of Object.entries(api.brandContent.scenes)){
  const frame=api.brandFrameFor(id,api.frameFor(api.publicStory.scenes[id]));
  if(id==='P01'){
   check('Company scene resolves four cards instead of a hero image',api.brandContent.companyCards.length===4);
   continue;
  }
  check('Frame resolves: '+id,frame.title===content.title&&!!api.audienceArt[frame.artwork]);
  if(api.audienceArt[frame.artwork])assets.add(api.artworkUrl(frame.artwork));
  if(frame.artwork?.startsWith('brand-'))check('New photo has no inherited coordinate points: '+id,frame.points===null);
 }
 for(const key of Object.keys(api.livingProfiles))for(const id of ['U09','U10']){
  const original=api.livingFrame(id,key),frame=api.brandFrameFor(id,original,key);
  check(`Selected real plan/life image retained: ${key}/${id}`,frame.artwork===original.artwork);
  check(`Brand profile copy selected: ${key}/${id}`,frame.title===api.brandContent.profiles[key][id==='U09'?'planTitle':'lifeTitle']);
  assets.add(api.artworkUrl(frame.artwork));
 }
 const uncovered=[];
 for(const [id,options]of Object.entries(api.visualContexts))options.forEach((option,index)=>{
  const next=api.brandVisualOption(id,index+1,option);
  if(next===option)uncovered.push({id,index:index+1,control:option.control,topic:option.topic,artwork:option.artwork});
  else{
   check(`Visual variant resolves: ${id}/${index+1}`,!!api.audienceArt[next.artwork]&&!!next.title&&!!next.context);
   assets.add(api.artworkUrl(next.artwork));
  }
 });
 check('Every original visual variant is adapted',uncovered.length===0,uncovered);
 const manager=sources[prefix+'manager.js'];
 const nextSource=manager.slice(manager.indexOf('  function nextMain(id)'),manager.indexOf('  function futureReviewReturn()'));
 const makeRoute=new Function('order','managerStory','publicStory','projectScenes','phaseFor','isTransportStory','routeGraph',`const openingOrder=publicStory.meetingOpening||[...publicStory.companyOpening,'P04']; const branchSteps=new Map(); for(const [gate,branches] of Object.entries(managerStory.gates))for(const branch of branches)branch.scenes.forEach((id,i)=>branchSteps.set(id,{gate,branch,i})); const futureReviewReturn=()=>undefined;\n${nextSource}\nreturn {nextMain,nextFor};`);
 for(const route of ['main','short']){
  const helpers=makeRoute(api.managerStory[route],api.managerStory,api.publicStory,api.projectScenes,api.phaseFor,id=>api.brandContent.scenes[id]?.presentation==='routes',{handles:id=>api.brandContent.scenes[id]?.presentation==='routes',next:id=>id==='U06'?'U07':'U06'});
  for(const [gate,branches]of Object.entries(api.managerStory.gates))for(const branch of branches){
   const expected=helpers.nextMain(gate),actual=helpers.nextFor(branch.scenes.at(-1));
   check(`Actual ${route} branch continuation: ${branch.id}`,!!actual&&actual===expected,{gate,target:actual});
  }
 }
 for(const [id,phase]of Object.entries(api.brandContent.phaseMap))check('Phase lookup: '+id,api.phaseFor(id)===phase);
 check('Brand text bypasses historical model rewrites',api.copyLine('Текст бренда','brand','Старая редакция')==='Текст бренда');
 check('Public content excludes manager guidance',!JSON.stringify(api.brandContent).includes('"cue":'));
 api.setComparisonScene('P01');
 const oldRows=api.comparisonFrameCopy(),brandRows=api.comparisonFrameCopy('brand');
 check('Additional company card has a separate comparison identity',brandRows.some(row=>row[0]==='Карточка · О компании')&&!oldRows.some(row=>row[0]==='Карточка · О компании'));
 check('Brand opening contains all four source card roles while earlier opening retains its image',['О компании','О проекте','Планировка','Покупка'].every(role=>brandRows.some(row=>row[0]===`Карточка · ${role}`))&&!oldRows.some(row=>row[0].startsWith('Карточка ·')));
 return {date:'2026-12-01',scope:'isolated-V8-syntax-and-content-functions-with-DOM-stub',syntax,checks,assets:[...assets],uncoveredVariants:uncovered,
  notRun:['application DOM rendering','real browser','OpenSpec CLI','model review']};
}
verifyBrandData.files=['story-public.js','projects.js','audience-story.js','eco-layouts.js','living-scenes.js','visual-context.js','story-manager.js','brand-public.js','brand-manager.js','show.js','manager.js','editor-images.js','editor-media-store.js','media-playback.js','editor-model.js','workspaces.js','workspace-merge.js','workspace-github.js','workspace-dashboard.js'].map(file=>'outputs/eco-bunino-hugo/static/'+file).concat(['tests/brand-content.cjs','tests/editor-images.cjs']);
module.exports=verifyBrandData;
