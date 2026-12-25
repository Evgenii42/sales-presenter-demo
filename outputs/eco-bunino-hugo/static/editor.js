/* Prototype editor. The PIN reveals tools; GitHub credentials authorize publication. */
(async () => {
  await PresenterWorkspace.ready;
  'use strict';
  const isManager = document.body.dataset.role === 'manager';
  const stageEl = document.getElementById('stage');
  if (!stageEl) return;
  const SVG = 'http://www.w3.org/2000/svg';
  const workspace=window.PresenterWorkspace;
  const storageKey = workspace.key('samolet.presenter.edits.v2');
  const imageTools=window.PresenterImages;
  const imageCache=new Map();
  const emptyRecord = () => ({fields:{},objects:[],images:{}});
  const emptyDoc = () => ({schemaVersion:2,revision:'initial',scenes:{},layout:{}});
  const clone = value => JSON.parse(JSON.stringify(value));
  const equal = (a,b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
  const bounded = (value,min,max) => Math.max(min,Math.min(max,value));
  let published = emptyDoc(), drafts = {scenes:{},layout:{}}, remotePreview,remotePreviewMediaRef;
  let enabled = false, tool = 'select', color = '#ff4b4b', stroke = 3;
  let currentKey = '', frameEl, imageEl, canvas, fields = new Map(), baseCaptions = [];
  let captionDrag;const placementNodes=new Map();
  let selected, selectedBlock, drawing, inlineEdit, reconciling = false, queued = false;
  let histories = [], redos = [], channel, channelSession, previewEnabled = true;
  let toolbar, statusEl, dragBlock;
  let savedRevision,savedBaseSnapshot,readToken='';
  let draftGeneration=0;
  let publicationReady=false,publicationApplied=false;
  let nextMedia,warmRequest;
  const clientId=crypto.randomUUID(),clientStatuses=new Map();
  function reportClientStatus(){
    if(isManager)return;connectPreview();
    const video=stageEl.querySelector('video[data-editor-media-src]');
    channel?.postMessage({type:'client-status',id:clientId,visibility:document.visibilityState,key:currentKey,media:video?PresenterMediaPlayback.state(stageEl,currentKey,video):null});
  }
  function renderClientStatus(){
    if(!isManager)return;
    const label=document.getElementById('client-playback-status');if(!label)return;
    const current=PresenterMediaPlayback.state(stageEl,currentKey),now=Date.now();
    const statuses=[...clientStatuses.values()].filter(item=>now-item.received<15000);
    const set=text=>{if(label.textContent!==text)label.textContent=text;};
    if(!statuses.length){set('Статус клиентского окна пока неизвестен');return;}
    for(const s of statuses){const mismatch=current&&!current.paused&&s.key===currentKey&&s.media?.src===current.src&&s.media?.paused;s.mismatchSince=mismatch?(s.mismatchSince||now):0;}
    const hidden=statuses.filter(s=>s.visibility==='hidden').length,updating=statuses.some(s=>s.key!==currentKey),paused=statuses.some(s=>s.mismatchSince&&now-s.mismatchSince>=1500),ended=stageEl.querySelector('video[data-editor-media-src]')?.ended;
    set((statuses.length>1?'Клиентских окон: '+statuses.length+'. ':'Клиент: ')+(hidden===statuses.length?'окно скрыто':hidden?'часть окон скрыта':'окно видно')+(updating?'; обновляет слайд':paused?'; видео приостановлено при воспроизведении у менеджера':ended?'; ролик завершен':current?.paused?'; видео на паузе у менеджера':''));
  }
  function receiveClientStatus(data){
    if(!/^[a-f0-9-]{36}$/i.test(data.id||'')||!['visible','hidden'].includes(data.visibility)||typeof data.key!=='string'||data.key.length>2000)return;
    const m=data.media;if(m&&(!(typeof m.src==='string'&&m.src.length<=300)||typeof m.paused!=='boolean'||!Number.isFinite(m.time)||m.time<0||m.time>86400))return;
    if(!clientStatuses.has(data.id)&&clientStatuses.size>=8)clientStatuses.delete(clientStatuses.keys().next().value);
    const old=clientStatuses.get(data.id),mismatchSince=old?.key===data.key&&old?.media?.src===m?.src?old?.mismatchSince:0;
    clientStatuses.set(data.id,{visibility:data.visibility,key:data.key,media:m?{src:m.src,paused:m.paused,time:m.time}:null,received:Date.now(),mismatchSince});renderClientStatus();
  }
  function mediaDescriptor(path,ref=remotePreviewMediaRef||workspace.mediaRef||workspace.ref){return{workspace:workspace.id,ref,revision:String(mergedDoc().revision||''),path};}
  function nextHero(doc,id){
    try{
      const scene=projectScenes[id]||publicStory.scenes[id];
      if(!scene||scene.meetingClosing||isCompanyOverview(id,'brand')||!window.PresenterSlideController?.commonMedia(id))return;
      const frame=brandFrameFor(id,projectScenes[id]||frameFor(scene));
      const src=artworkUrl(frame.artwork||'authored-placeholder');
      const key=JSON.stringify([demoProject,id,'brand','',0,src]),image=doc.scenes[key]?.images?.hero;
      const path=image?.src||src,video=image?.kind==='video'||/\.(?:webm|mp4)$/i.test(path);
      return{path,video,eligible:Boolean(image&&equal(image,published.scenes[key]?.images?.hero)&&!imageCache.has(path)&&!image.dataUrl)};
    }catch{return undefined;}
  }
  function sendWarmMedia(){
    if(!isManager||enabled)return;const packet=window.PresenterSelectedNextMedia?.packet(nextMedia);
    if(packet)channel?.postMessage({type:'selected-next-ready',...packet});
  }
  const sameNext=d=>nextMedia&&['workspace','ref','revision','path','from'].every(k=>d?.[k]===nextMedia[k]);
  function refreshNextMedia(){
    const pool=window.PresenterSelectedNextMedia;if(!pool)return;
    pool.sweep();
    if(isManager){
      const doc=mergedDoc(),nav=window.PresenterSlideController?.navigation();
      const selected=currentEdition==='brand'&&currentProject===demoProject&&!currentLiving?pool.select(nav,id=>nextHero(doc,id)):undefined;
      nextMedia=!enabled&&publicationApplied&&selected?.eligible?{...mediaDescriptor(selected.path),from:nav.current}:undefined;
      channel?.postMessage({type:'selected-next-media',descriptor:nextMedia||null});
    }
    const current=stageEl.querySelector('.scene-frame>video,.scene-frame>img');
    const ready=current?.tagName==='VIDEO'?current.readyState>=2&&(current.dataset.autoReadyAt||current.getAttribute('src')?.startsWith('blob:')||current.buffered.length&&current.buffered.end(current.buffered.length-1)>=current.duration-.1):current?.complete&&current.naturalWidth>0;
    // Scene and editor channels can arrive in either order. Keep the prior warm file
    // until the client has attached its current node and can safely sweep it.
    if(!isManager&&!enabled&&nextMedia&&nextMedia.from!==stageEl.querySelector('[data-scene]')?.dataset.scene)return;
    // Keep an already completed successor across static prologues; pause only its network work.
    const planned=!enabled&&nextMedia&&(!isManager||nextMedia.from===stageEl.querySelector('[data-scene]')?.dataset.scene)?nextMedia:undefined;
    pool.plan(planned,{fetch:isManager&&Boolean(ready)});
    if(!isManager){
      const signature=planned&&JSON.stringify([planned.workspace,planned.ref,planned.revision,planned.path,planned.from]);
      if(signature&&signature!==warmRequest&&!pool.packet(planned)){warmRequest=signature;channel?.postMessage({type:'selected-next-warm-request',descriptor:planned});}
      if(!signature)warmRequest=undefined;
    }
  }
  const orderDefaults = new WeakMap();
  const textBounds = new Map();
  const element = (tag,attrs={},text) => {
    const node = document.createElement(tag);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,String(value));
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const svg = (tag,attrs={}) => {
    const node = document.createElementNS(SVG,tag);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,String(value));
    return node;
  };
  function textValue(value,max=1200) {
    if (typeof value !== 'string' || value.length>max) throw Error('Слишком длинный или некорректный текст.');
    return value;
  }
  const {validateRecord,validateDoc}=window.PresenterEditsModel(imageTools);
  function mergedDoc() {
    if (!isManager && remotePreview) return remotePreview;
    const doc=clone(published);
    if (isManager) for(const group of ['scenes','layout']) for(const [key,entry] of Object.entries(drafts[group])) {
      if(entry.after===null)delete doc[group][key];else doc[group][key]=clone(entry.after);
    }
    return doc;
  }
  const record = () => clone(mergedDoc().scenes[currentKey]||emptyRecord());
  const captions = () => clone(record().captions??baseCaptions);
  function report(text) { if(statusEl)statusEl.textContent=text; }
  function persist() {
    try { savedRevision=published.revision;savedBaseSnapshot=clone(published);localStorage.setItem(storageKey,JSON.stringify({...drafts,baseRevision:savedRevision,baseSnapshot:savedBaseSnapshot,assets:imageTools.forStorage(imageTools.referenced(drafts,imageCache,published))}));report('Сохранено в этом браузере. Для остальных: «Опубликовать».'); }
    catch (_) { report('Браузер не сохранил правки. Скачайте JSON, прежде чем закрывать страницу.'); }
    sendPreview();
  }
  function change(group,key,value,history=true) {
    draftGeneration++;const before=clone(drafts);
    const original=Object.hasOwn(drafts[group],key)?drafts[group][key].before:published[group][key]??null;
    if(equal(value,original))delete drafts[group][key];
    else drafts[group][key]={before:clone(original),after:clone(value)};
    if(history){histories.push(before);if(histories.length>80)histories.shift();redos=[];}
    persist();reconcile();
  }
  function changeMany(operations){
    draftGeneration++;const before=clone(drafts);
    for(const[group,key,value]of operations){const original=Object.hasOwn(drafts[group],key)?drafts[group][key].before:published[group][key]??null;if(equal(value,original))delete drafts[group][key];else drafts[group][key]={before:clone(original),after:clone(value)};}
    histories.push(before);if(histories.length>80)histories.shift();redos=[];persist();reconcile();
  }
  function addAuthoredDefinition(key,value,number,after){
    const doc=mergedDoc();doc.scenes[key]=value;
    const graphKey=window.RouteGraphModel.key(number),model=window.RouteGraphModel.definition(doc,number),old=doc.layout[graphKey];
    const links=old?(value.fields.detached==='yes'?old:window.RouteGraphModel.insert(old,key.split(':')[1],after||model.root,model.exit)):model.links;
    doc.layout[graphKey]=links;validateDoc(doc);
    changeMany([['scenes',key,value],['layout',graphKey,links]]);
  }
  function commit(value) { change('scenes',currentKey,validateRecord(value)); }
  function undo(redo=false) {
    const from=redo?redos:histories,to=redo?histories:redos;if(!from.length)return;
    draftGeneration++;to.push(clone(drafts));drafts=from.pop();selected=undefined;persist();reconcile();
  }
  function sessionId() {
    return isManager?document.getElementById('client-link')?.hash.slice(1):location.hash.slice(1);
  }
  function connectPreview() {
    const id=sessionId();if(!id||channelSession===id||!window.BroadcastChannel)return;
    channel?.close();clientStatuses.clear();warmRequest=undefined;channelSession=id;channel=new BroadcastChannel(`samolet-editor:${workspace.id}:${id}`);
    channel.onmessage=({data})=>{
      if(isManager){if(data?.type==='client-status')receiveClientStatus(data);if(data?.type==='selected-next-warm-request'&&sameNext(data.descriptor))sendWarmMedia();if(data?.type==='editor-ready'||data?.type==='media-ready'&&data.key===currentKey)sendPreview();return;}
      if(data?.type==='media-playback'){PresenterMediaPlayback.apply(stageEl,currentKey,data.state);reportClientStatus();return;}
      if(data?.type==='selected-next-media'){const d=data.descriptor;nextMedia=d&&d.workspace===workspace.id&&d.ref===(remotePreviewMediaRef||workspace.mediaRef||workspace.ref)&&d.revision===String(mergedDoc().revision||'')?d:undefined;refreshNextMedia();return;}
      if(data?.type==='selected-next-ready'){
        const d=data.descriptor;
        if(sameNext(d))window.PresenterSelectedNextMedia?.adopt(nextMedia,data.blob);return;
      }
      if(data?.type==='editor-preview'){
        try{
          const doc=data.doc?imageTools.ingest(validateDoc(data.doc),imageCache):undefined;
          const mediaRef=doc&&(/^[a-f0-9]{40}$/i.test(data.mediaRef)||data.mediaRef===workspace.ref)?data.mediaRef:undefined;
          if(equal(remotePreview,doc)&&remotePreviewMediaRef===mediaRef)return;
          remotePreview=doc;remotePreviewMediaRef=mediaRef;
          imageTools.hydrate(doc||emptyDoc(),imageCache).then(()=>{
            if(remotePreview!==doc)return;
            reconcile();
            if(doc)PresenterPublication.finish(true);
          }).catch(error=>{report('Не удалось загрузить медиа показа. '+error.message);showStartupError();});
        }catch(_){/* Ignore invalid preview messages. */}
      }
    };
    if(!isManager)channel.postMessage({type:'editor-ready'});
  }
  function sendPreview(){connectPreview();if(isManager){channel?.postMessage({type:'editor-preview',doc:previewEnabled?imageTools.withData(mergedDoc(),imageCache,true):null,mediaRef:workspace.mediaRef||workspace.ref});sendMediaState();refreshNextMedia();sendWarmMedia();}}
  function sendMediaState(){if(!isManager)return;for(const video of stageEl.querySelectorAll('video[data-editor-media-src]')){const state=PresenterMediaPlayback.state(stageEl,currentKey,video);if(state)channel?.postMessage({type:'media-playback',state});}}
  function getKey() {
    const story=stageEl.querySelector('[data-scene]');if(!story)return '';
    const hero=story.querySelector('.scene-frame>img,.scene-frame>video');if(hero)hero.dataset.editorOriginalSrc ||= hero.getAttribute('src');
    return JSON.stringify([story.dataset.project,story.dataset.scene,currentEdition,currentLiving,currentAccent,hero?.dataset.editorOriginalSrc||'']);
  }
  function collectFields(fresh=false) {
    const add=(node,key,scope='scene')=>{
      if(!node||node.querySelector('input,select,textarea,button'))return;
      const old=fields.get(key);
      if(fresh||old?.node!==node)fields.set(key,{node,original:node.textContent,scope});
      else if(old.applied!==undefined&&node.textContent!==old.applied)old.original=node.textContent;
      node.dataset.editorField=key;
    };
    add(stageEl.querySelector('h1'),'title');add(stageEl.querySelector('.company-intro'),'intro');add(stageEl.querySelector('[data-scene-context]'),'context');
    stageEl.querySelectorAll('.company-evidence-copy').forEach((card,i)=>{card.dataset.editorCardIndex ||= String(i);const id=card.dataset.editorCardIndex;add(card.querySelector('h2'),`evidence-title-${id}`);add(card.querySelector('p:not(.scene-label)'),`evidence-text-${id}`);add(card.closest('article').querySelector('figcaption'),`evidence-caption-${id}`);});
    if(isManager){
      for(const id of ['cue-title','cue','cue-action','cue-outcome','cue-proof','visual-guide','future-guide','intake-title'])add(document.getElementById(id),`manager-${id}`);
      add(document.getElementById('knowledge-title'),'manager-label-knowledge-card-0');
      document.querySelectorAll('.tools-fields>*').forEach((block,index)=>{
        const blockId=block.id||block.classList[0]||`block-${index}`;
        block.querySelectorAll('h2,legend,summary,label').forEach((node,i)=>{
          if(!node.querySelector('h2,legend,summary,label')&&![...fields.values()].some(desc=>desc.node===node))add(node,`manager-label-${blockId}-${i}`);
        });
      });
      document.querySelectorAll('#chapters .chapter').forEach(button=>{
        add(button.querySelector('b'),`nav-title-${button.dataset.chapter}`,'global');add(button.querySelector('small'),`nav-detail-${button.dataset.chapter}`,'global');
      });
    }
  }
  function fieldRecord(desc){return desc.scope==='global'?clone(mergedDoc().scenes['$global']||emptyRecord()):record();}
  function saveField(key,text){const desc=fields.get(key);if(!desc)return;const value=fieldRecord(desc);value.fields[key]=text.slice(0,1200);change('scenes',desc.scope==='global'?'$global':currentKey,value);}
  function renderCaptions(value){
    const videoFrame=stageEl.querySelector('.scene-frame');
    videoFrame?.classList.toggle('video-captions-below',value.fields['video-caption-placement']==='below'&&value.images?.hero?.kind==='video');
    const groups=[];
    const hero=stageEl.querySelector('.scene-frame .frame-notes');if(hero)groups.push({list:hero,target:undefined});
    stageEl.querySelectorAll('.company-evidence article').forEach((card,i)=>{
      const target=`card-${card.querySelector('.company-evidence-copy')?.dataset.editorCardIndex||i}`,frame=card.querySelector('figure');if(!frame)return;
      let list=frame.querySelector('.frame-notes');if(!list){list=element('ul',{class:'frame-notes','aria-label':'Дополнительные подписи к изображению'});frame.append(list);}
      groups.push({list,target});
    });
    for(const{list,target}of groups){
    const items=(value.captions??baseCaptions).filter(c=>c.target===target);
    const signature=JSON.stringify(items);
    if(list.dataset.editorSignature!==signature&&(value.captions!==undefined||list.dataset.editorSignature!==undefined)){
      const fragment=document.createDocumentFragment();
      for(const c of items){const active=baseCaptions.find(b=>b.id===c.id)?.active;const li=element('li',{class:`frame-note frame-note-free${active?' is-accent':''}`,'data-caption-id':c.id});li.append(element('span',{},c.text));fragment.append(li);}
      list.replaceChildren(fragment);list.dataset.editorSignature=signature;
    }
    for(const li of list.children){li.dataset.captionId ||= `caption-${[...list.children].indexOf(li)}`;const span=li.querySelector(':scope>span');if(span)span.dataset.editorCaption=li.dataset.captionId;}
    }
  }
  function geometry(){
    if(frameEl?.classList.contains('presentation-canvas'))return {box:frameEl.getBoundingClientRect(),width:1200,height:1000,left:0,top:0,presentation:true};
    if(!frameEl||!imageEl?.naturalWidth)return null;
    const box=frameEl.getBoundingClientRect(),fit=getComputedStyle(imageEl).objectFit;
    const scale=(fit==='cover'?Math.max:Math.min)(box.width/imageEl.naturalWidth,box.height/imageEl.naturalHeight);
    return {box,width:imageEl.naturalWidth*scale,height:imageEl.naturalHeight*scale,left:(box.width-imageEl.naturalWidth*scale)/2,top:(box.height-imageEl.naturalHeight*scale)/2};
  }
  function placeCaption(node,p){
    Object.assign(node.style,{position:'absolute',left:`${p.x}%`,top:`${p.y}%`,bottom:'auto',transform:'translate(-50%,-50%)',width:'max-content',maxWidth:'calc(100% - 16px)'});
  }
  function captionCenter(node,frame){
    const b=node.getBoundingClientRect(),f=frame.getBoundingClientRect();return {x:(b.x+b.width/2-f.x)/f.width*100,y:(b.y+b.height/2-f.y)/f.height*100};
  }
  function clampCaption(node,frame,p){
    const b=node.getBoundingClientRect(),f=frame.getBoundingClientRect();const x=Math.min(50,(b.width/2+4)/f.width*100),y=Math.min(50,(b.height/2+4)/f.height*100);
    return {x:bounded(p.x,x,100-x),y:bounded(p.y,y,100-y)};
  }
  function applyCaptionPositions(value){
    placementNodes.clear();
    stageEl.querySelectorAll('.frame-note').forEach(li=>{
      const span=li.querySelector(':scope>span'),frame=li.closest('.scene-frame,.company-evidence-visual');
      if(span&&frame)placementNodes.set(`caption:${li.dataset.captionId}`,{node:li,field:span,frame});
    });
    stageEl.querySelectorAll('.company-evidence article').forEach((card,i)=>{
      const node=card.querySelector('figcaption'),frame=card.querySelector('figure');if(node&&frame)placementNodes.set(`card-${card.querySelector('.company-evidence-copy')?.dataset.editorCardIndex||i}`,{node,field:node,frame});
    });
    stageEl.querySelector('.frame-notes')?.classList.toggle('has-placements',Object.keys(value.positions||{}).some(key=>key.startsWith('caption:')));
    for(const[key,{node,frame}]of placementNodes){
      node.dataset.editorPlacement=key;
      const p=value.positions?.[key];
      if(p)placeCaption(node,clampCaption(node,frame,p));
      else for(const prop of ['position','left','top','bottom','transform','width','max-width'])node.style.removeProperty(prop);
    }
  }
  function point(event){const g=geometry();if(g?.presentation)return[(event.clientX-g.box.left)/g.box.width*1000,(event.clientY-g.box.top)/g.box.height*1000];return g?[(event.clientX-g.box.left-g.left)/g.width*1000,(event.clientY-g.box.top-g.top)/g.height*1000]:[0,0];}
  function bounds(o){
    if(o.kind==='text'&&textBounds.has(o.id))return textBounds.get(o.id);
    if(o.kind==='pencil'){const xs=o.points.map(p=>p[0]),ys=o.points.map(p=>p[1]);return {x:Math.min(...xs),y:Math.min(...ys),w:Math.max(...xs)-Math.min(...xs),h:Math.max(...ys)-Math.min(...ys)};}
    return {x:Math.min(o.x,o.x+o.w),y:Math.min(o.y,o.y+o.h),w:Math.max(Math.abs(o.w),o.kind==='text'?120:2),h:Math.max(Math.abs(o.h),o.kind==='text'?50:2)};
  }
  function renderObjects(value=record()){
    if(!frameEl||(!imageEl&&!frameEl.classList.contains('presentation-canvas')))return;
    if(!canvas||canvas.parentElement!==frameEl){canvas=svg('svg',{'class':'annotation-layer','viewBox':'0 0 1000 1000','preserveAspectRatio':'none','aria-label':'Рисунки и текст на изображении'});frameEl.append(canvas);}
    const g=geometry();if(!g){canvas.replaceChildren();PresenterLayers.split(canvas,[],value);return;}
    Object.assign(canvas.style,{left:`${g.left}px`,top:`${g.top}px`,width:`${g.width}px`,height:`${g.height}px`});
    const children=[];
    for(const object of value.objects){
      const group=svg('g',{'data-object':object.id});
      const attrs={stroke:object.color,'stroke-width':object.stroke,'vector-effect':'non-scaling-stroke',fill:'none','stroke-linecap':'round','stroke-linejoin':'round'};
      const b=bounds(object);
      if(object.kind==='rect')group.append(svg('rect',{...attrs,x:b.x,y:b.y,width:b.w,height:b.h}));
      if(object.kind==='circle')group.append(svg('ellipse',{...attrs,cx:b.x+b.w/2,cy:b.y+b.h/2,rx:b.w/2,ry:b.h/2}));
      if(object.kind==='pencil')group.append(svg('polyline',{...attrs,points:object.points.map(p=>p.join(',')).join(' ')}));
      if(object.kind==='arrow'){
        const x2=object.x+object.w,y2=object.y+object.h,angle=Math.atan2(object.h*g.height,object.w*g.width),size=14;
        group.append(svg('line',{...attrs,x1:object.x,y1:object.y,x2,y2}));
        const a=[x2-size*Math.cos(angle-.45)/g.width*1000,y2-size*Math.sin(angle-.45)/g.height*1000];
        const c=[x2-size*Math.cos(angle+.45)/g.width*1000,y2-size*Math.sin(angle+.45)/g.height*1000];
        group.append(svg('polyline',{...attrs,points:`${a.join(',')} ${x2},${y2} ${c.join(',')}`}));
      }
      if(object.kind==='text'){
        // The outer SVG scales X/Y differently. This inverse compensation keeps glyphs proportional.
        const fontSize=object.fontSize||28;
        const text=svg('text',{x:0,y:0,transform:`translate(${object.x} ${object.y}) scale(1 ${g.width/g.height})`,fill:object.color,'font-size':fontSize,'font-family':'Segoe UI,Arial,sans-serif','paint-order':'stroke',stroke:'#fff','stroke-width':.8});
        object.text.split('\n').forEach((line,i)=>{const span=svg('tspan',{x:0,dy:i?fontSize*1.2:0});span.textContent=line;text.append(span);});group.append(text);
      }
      if(enabled&&selected?.id===object.id&&object.kind!=='text'){
        group.append(svg('rect',{x:b.x-3,y:b.y-3,width:b.w+6,height:b.h+6,fill:'none',stroke:'#007bfc','stroke-width':1,'stroke-dasharray':'5 3','vector-effect':'non-scaling-stroke'}));
        group.append(svg('rect',{x:b.x+b.w-7,y:b.y+b.h-7,width:14,height:14,fill:'#fff',stroke:'#007bfc','stroke-width':2,'vector-effect':'non-scaling-stroke','data-resize':object.id}));
      }
      children.push(group);
    }
    canvas.replaceChildren(...children);
    const objectList=toolbar?.querySelector('#editor-object-list');
    if(objectList){const captionOptions=[...placementNodes].map(([key,item])=>['placement:'+key,'Плашка: '+item.field.textContent.trim().slice(0,55)]),signature=JSON.stringify([value.objects.map(o=>`${o.id}:${o.kind}`),captionOptions]);if(objectList.dataset.signature!==signature){const names={rect:'Квадрат',circle:'Круг',arrow:'Стрелка',pencil:'Карандаш',text:'Текст'};objectList.replaceChildren(new Option('Выбрать объект',''),...value.objects.map((o,i)=>new Option(`${i+1}. ${names[o.kind]}`,o.id)),...captionOptions.map(([id,label])=>new Option(label,id)));objectList.dataset.signature=signature;}objectList.value=selected?.id||(selected?.placement?'placement:'+selected.placement:'');}
    for(const object of value.objects.filter(o=>o.kind==='text')){
      const group=[...canvas.children].find(node=>node.dataset.object===object.id),text=group?.querySelector('text');if(!text)continue;
      const box=text.getBBox(),b={x:object.x+box.x,y:object.y+box.y*g.width/g.height,w:Math.max(10,box.width),h:Math.max(10,box.height*g.width/g.height)};textBounds.set(object.id,b);
      if(enabled&&selected?.id===object.id){group.append(svg('rect',{x:b.x-3,y:b.y-3,width:b.w+6,height:b.h+6,fill:'none',stroke:'#007bfc','stroke-width':1,'stroke-dasharray':'5 3','vector-effect':'non-scaling-stroke'}));group.append(svg('rect',{x:b.x+b.w-7,y:b.y+b.h-7,width:14,height:14,fill:'#fff',stroke:'#007bfc','stroke-width':2,'vector-effect':'non-scaling-stroke','data-resize':object.id}));}
    }
    PresenterLayers.split(canvas,children,value);
  }
  const containerDefinitions=()=>[
    ['navigation',document.getElementById('chapters'),node=>node.querySelector('.chapter')?.dataset.chapter],
    ['manager-blocks',document.querySelector('.tools-fields'),(node,i)=>node.id||node.classList[0]||`manager-${i}`],
    ['client-blocks',stageEl.querySelector('.story'),node=>node.dataset.anchor],
    ['company-cards',stageEl.querySelector('.company-evidence'),(node,i)=>node.dataset.editorBlockId||`card-${i}`]
  ];
  function applyOrders(){
    const layout=mergedDoc().layout;
    for(const [name,parent,idFor] of containerDefinitions()){
      if(!parent)continue;
      const nodes=[...parent.children].filter(node=>!node.classList.contains('editor-block-handle'));
      nodes.forEach((node,i)=>{const id=idFor(node,i);if(!id)return;node.dataset.editorBlock=name;node.dataset.editorBlockId=id;});
      if(!orderDefaults.has(parent))orderDefaults.set(parent,nodes.map(n=>n.dataset.editorBlockId).filter(Boolean));
      const order=layout[name]||orderDefaults.get(parent);
      const sorted=[...nodes].sort((a,b)=>{const ai=order.indexOf(a.dataset.editorBlockId),bi=order.indexOf(b.dataset.editorBlockId);return (ai<0?10000:ai)-(bi<0?10000:bi);});
      sorted.forEach((node,i)=>{if(parent.children[i]!==node)parent.insertBefore(node,parent.children[i]||null);});
    }
    const list=stageEl.querySelector('.frame-notes');
    if(list)for(const li of list.children){li.dataset.editorBlock='captions';li.dataset.editorBlockId=li.dataset.captionId;}
    if(!isManager||!enabled){document.querySelectorAll('.editor-block-handle').forEach(node=>node.remove());return;}
    document.querySelectorAll('[data-editor-block]').forEach(node=>{
      if(!node.querySelector(':scope>.editor-block-handle')){
        const name=(node.querySelector('h1,h2,legend,summary,b,span')?.textContent||node.dataset.editorBlockId).slice(0,70);
        const handle=element('button',{type:'button',class:'editor-block-handle',draggable:'true',title:'Перетащить блок. Или выберите и нажмите ↑ / ↓ на панели.','aria-label':`Выбрать блок: ${name}`},'⠿');node.append(handle);
      }
    });
  }
  function renderManagerSupplement(value){
    const action=document.getElementById('cue-action');if(!action)return;
    let panel=document.getElementById('manager-supplement');
    if(value.fields['manager-cue-action-display']!=='collapsed'){
      if(panel){panel.before(action);panel.remove();}return;
    }
    if(!panel){
      panel=element('details',{id:'manager-supplement',class:'manager-supplement'});
      panel.append(element('summary',{},'Дополнительный текст'));
      action.before(panel);panel.append(action);
    }
    const state=currentKey+'|'+enabled;
    if(panel.dataset.state!==state){panel.open=enabled;panel.dataset.state=state;}
    panel.hidden=!enabled&&!action.textContent.trim();
  }
  function reconcile(){
    if(reconciling||inlineEdit)return;reconciling=true;
    try{
      connectPreview();
      const doc=mergedDoc();syncCustomSlides(doc);
      window.PresenterLiveInk?.settings(doc.scenes.$global?.fields||{});
      if(isManager)window.PresenterSlideController?.apply(doc);
      if(isManager)window.PresenterRouteGraph?.apply(doc);
      const key=getKey();if(!key)return;
      const nextFrame=stageEl.querySelector('.scene-frame,.presentation-canvas'),nextImage=stageEl.querySelector('.scene-frame>img,.scene-frame>video')||nextFrame?.querySelector(':scope>img,:scope>video');
      if(key!==currentKey||nextFrame!==frameEl||nextImage!==imageEl){
        for(const desc of fields.values())if(desc.node.isConnected&&desc.node.textContent===desc.applied)desc.node.textContent=desc.original;
        currentKey=key;frameEl=nextFrame;imageEl=nextImage;canvas=undefined;fields=new Map();selected=undefined;selectedBlock=undefined;textBounds.clear();
        baseCaptions=[...stageEl.querySelectorAll('.scene-frame .frame-note>span')].map((span,i)=>({id:`caption-${i}`,text:span.textContent,active:span.parentElement.classList.contains('is-accent')}));
        if(imageEl)imageEl.addEventListener('load',()=>renderObjects());
      }
      collectFields();const value=record();
      for(const [id,desc] of fields){
        if(!desc.node.isConnected)continue;
        const source=fieldRecord(desc).fields;
        const rawText=Object.hasOwn(source,id)?source[id]:desc.original;
        const text=window.PresenterText?PresenterText.plain(rawText):rawText;
        if(desc.node.textContent!==text)desc.node.textContent=text;
        desc.applied=text;
      }
      PresenterSlideMeta.render(stageEl,value.fields,isManager&&enabled,editSlideMeta);
      if(isManager){
        const knowledge=document.getElementById('knowledge-card'),proof=document.getElementById('cue-proof');
        // Optional source details stay at the relevant point of the working story.
        // The link is manager-only and accepts repository content pages, never executable URLs.
        let contextLink=document.getElementById('manager-context-link');
        const contextUrl=value.fields['manager-context-url']||'';
        const validContext=/^content\/[A-Za-z0-9_./-]+\.html(?:#[A-Za-z0-9_.:-]+)?$/.test(contextUrl)&&!contextUrl.split('/').includes('..');
        if(validContext){
          if(!contextLink){contextLink=document.createElement('a');contextLink.id='manager-context-link';contextLink.className='footnote';contextLink.style.display='block';contextLink.style.marginTop='12px';contextLink.target='_blank';contextLink.rel='noopener';proof.after(contextLink);}
          contextLink.textContent='Материалы к разговору ↗';contextLink.href=contextUrl;
        }else contextLink?.remove();
        knowledge.hidden=!enabled&&!proof.textContent.trim()&&document.getElementById('cue-sources').hidden&&!validContext;
        document.getElementById('knowledge-context').textContent=`К слайду «${stageEl.querySelector('h1')?.textContent||''}»`;
      }
      for(const target of imageTools.targets(stageEl)){
        const media=imageTools.apply(target,value.images[target.id],imageCache,remotePreviewMediaRef||workspace.mediaRef,mediaDescriptor(value.images[target.id]?.src));if(target.id==='hero')imageEl=media;
      }
      const routeReview=value.fields['route-review']==='v1';
      if(routeReview)for(const video of stageEl.querySelectorAll('video[data-editor-media-src]'))video.preload='auto';
      PresenterMediaPlayback.bind(stageEl,{manager:isManager,key:()=>currentKey,review:routeReview,request:()=>{connectPreview();channel?.postMessage({type:'media-ready',key:currentKey});},send:state=>{connectPreview();channel?.postMessage({type:'media-playback',state});renderClientStatus();}});
      document.dispatchEvent(new CustomEvent('presenter:media-policy',{detail:{key:currentKey,review:routeReview,delay:Number(value.fields['video-autostart-delay-ms'])||0,once:value.fields['video-autostart-once']==='meeting',editing:enabled,chapterOverrides:Object.fromEntries(Object.entries(value.fields).filter(([k])=>k.startsWith('media-chapters-')).map(([k,v])=>[k.slice(15),v]))}}));
      renderCaptions(value);applyCaptionPositions(value);renderObjects(value);applyOrders();PresenterLayers.captions(placementNodes,value);
      if(enabled&&selected?.field)fields.get(selected.field)?.node.classList.add('editor-selected');
      if(enabled&&selected?.caption)[...stageEl.querySelectorAll('[data-editor-caption]')].find(n=>n.dataset.editorCaption===selected.caption)?.classList.add('editor-selected');
      if(isManager){window.PresenterSlideController?.refreshTitles(doc,publicationApplied);window.PresenterMeetingUI?.refresh();renderManagerSupplement(value);const remove=toolbar?.querySelector('#editor-delete-slide');if(remove)remove.disabled=!window.PresenterSlideController?.canDelete();}
      refreshNextMedia();
      if(isManager)renderClientStatus();else reportClientStatus();
    }finally{reconciling=false;}
  }
  function schedule(){if(queued||reconciling)return;queued=true;requestAnimationFrame(()=>{queued=false;reconcile();});}
  addEventListener('presenter:frame',()=>{if(isManager)schedule();else reconcile();});
  document.addEventListener('presenter:scene',reconcile);
  document.addEventListener('presenter:next-route',refreshNextMedia);
  addEventListener('presenter:selected-next-ready',sendWarmMedia);
  document.addEventListener('presenter:client-resume',()=>{if(isManager)return;connectPreview();channel?.postMessage({type:'editor-ready'});reportClientStatus();});
  document.addEventListener('visibilitychange',reportClientStatus);
  document.addEventListener('presenter:connection-status',renderClientStatus);
  for(const name of ['play','pause','seeked','ratechange','ended','loadedmetadata'])stageEl.addEventListener(name,reportClientStatus,true);
  addEventListener('pageshow',event=>{if(event.persisted){connectPreview();refreshNextMedia();}});
  for(const name of ['load','loadeddata','progress','canplaythrough','presenter:full-media-ready'])stageEl.addEventListener(name,refreshNextMedia,true);
  new ResizeObserver(()=>renderObjects()).observe(stageEl);
  function chooseTool(value){tool=value;document.body.dataset.editorTool=value;selected=undefined;selectedBlock=undefined;document.querySelectorAll('.editor-selected,.editor-selected-block').forEach(n=>n.classList.remove('editor-selected','editor-selected-block'));toolbar?.querySelectorAll('[data-tool]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tool===tool)));renderObjects();}
  function selectNative(target){
    document.querySelectorAll('.editor-selected').forEach(n=>n.classList.remove('editor-selected'));
    if(target.dataset.editorCaption)selected={caption:target.dataset.editorCaption};else selected={field:target.dataset.editorField};
    selected.placement=target.closest('[data-editor-placement]')?.dataset.editorPlacement;
    target.classList.add('editor-selected');report('Перетащите плашку по изображению. Стрелки перемещают ее, двойной щелчок меняет текст.');renderObjects();
  }
  function editNative(target){
    if(!target)return;
    selectNative(target);const original=target.textContent;
    inlineEdit=target;target.contentEditable='true';target.focus();
    const range=document.createRange();range.selectNodeContents(target);const selection=getSelection();selection.removeAllRanges();selection.addRange(range);
    let cancel=false;
    const keydown=e=>{if(e.key==='Escape'){cancel=true;e.preventDefault();target.blur();}else if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();target.blur();}};
    target.addEventListener('keydown',keydown);
    const paste=e=>{e.preventDefault();document.execCommand('insertText',false,e.clipboardData.getData('text/plain'));};target.addEventListener('paste',paste);
    target.addEventListener('blur',()=>{
      target.removeEventListener('keydown',keydown);target.removeEventListener('paste',paste);target.contentEditable='false';inlineEdit=undefined;
      const text=target.innerText.replace(/\r\n?/g,'\n').replace(/\n$/,'').slice(0,1200);
      if(cancel){target.textContent=original;reconcile();return;}
      target.textContent=original;
      if(target.dataset.editorCaption){const value=record();value.captions=captions().map(c=>c.id===target.dataset.editorCaption?{...c,text:text.slice(0,600)}:c);commit(value);}
      else saveField(target.dataset.editorField,text);
    },{once:true});
  }
  function modal(title,body,accept){
    const dialog=element('dialog',{class:'editor-dialog'});dialog.append(element('h2',{},title));
    const content=element('div');body(content);dialog.append(content);const status=element('p',{role:'status'});dialog.append(status);
    const actions=element('div',{class:'dialog-actions'}),cancel=element('button',{type:'button',class:'secondary'},'Отмена'),save=element('button',{type:'button',class:'primary'},'Продолжить');
    const publication=title.startsWith('Опубликовать:');cancel.onclick=()=>dialog.close();dialog.addEventListener('cancel',event=>{if(publication&&dialog.dataset.pending)event.preventDefault();});save.onclick=async()=>{save.disabled=true;if(publication){cancel.disabled=true;dialog.dataset.pending='true';}try{const result=await accept(content,status);if(result!==false)dialog.close();}catch(e){status.textContent=e.message;if(publication)status.classList.add('publication-error');}finally{save.disabled=false;cancel.disabled=false;delete dialog.dataset.pending;}};
    actions.append(cancel,save);dialog.append(actions);dialog.addEventListener('keydown',event=>{if(event.key==='Enter'&&event.target.tagName==='INPUT'){event.preventDefault();save.click();}});dialog.addEventListener('close',()=>dialog.remove());document.body.append(dialog);dialog.showModal();dialog.querySelector('input')?.focus();return dialog;
  }
  function askText(title,initial,accept){
    const dialog=modal(title,body=>{const label=element('label',{},'Текст');const input=element('textarea',{rows:4,maxlength:600,'aria-label':'Текст объекта'});input.value=initial;body.append(label,input,element('p',{},'Enter переносит текст на новую строку. На самом слайде: Shift+Enter — новая строка, Enter — сохранить.'));},body=>accept(body.querySelector('textarea').value));dialog.querySelector('textarea').focus();
  }
  function editSlideMeta(){
    const key=currentKey;
    PresenterSlideMeta.edit({modal,element,fields:record().fields,save:fields=>{
      if(!enabled||key!==currentKey)throw Error('Слайд изменился. Откройте настройки верхнего блока заново.');
      const value=record();value.fields=fields;
      PresenterSlideMeta.render(stageEl,fields,true,editSlideMeta);
      if(!PresenterSlideMeta.fits(stageEl)){PresenterSlideMeta.render(stageEl,record().fields,true,editSlideMeta);throw Error('Верхний блок не помещается на слайде. Сократите подписи или перенесите часть информации на другой слайд. Текущие правки не изменены.');}
      try{commit(value);}catch(error){PresenterSlideMeta.render(stageEl,record().fields,true,editSlideMeta);throw error;}
    }});
  }
  function addCaption(){
    const targets=imageTools.targets(stageEl),save=(text,target)=>{
      if(!text.trim())throw Error('Введите текст.');const value=record(),id=crypto.randomUUID();value.captions=captions();value.captions.push({id,text,...(target?.startsWith('card-')?{target}:{})});value.positions={...value.positions,[`caption:${id}`]:{x:50,y:30}};commit(value);
    };
    if(!stageEl.querySelector('.scene-frame')&&targets.length){
      const selectedTarget=selected?.placement?.startsWith('card-')?selected.placement:targets[0].id;
      const dialog=modal('Новая плашка',body=>{body.append(element('label',{},'На какой картинке'));const select=element('select',{'aria-label':'Картинка для плашки'});targets.forEach(t=>select.append(new Option(t.label,t.id)));select.value=selectedTarget;body.append(select);body.append(element('label',{},'Текст'));body.append(element('textarea',{rows:3,maxlength:600,'aria-label':'Текст объекта'}));},body=>save(body.querySelector('textarea').value,body.querySelector('select').value));dialog.querySelector('textarea').focus();
    }else askText('Новая плашка','',text=>save(text));
  }
  function editSelected(){
    if(selected?.field)return editNative(fields.get(selected.field)?.node);
    if(selected?.caption)return editNative([...stageEl.querySelectorAll('[data-editor-caption]')].find(n=>n.dataset.editorCaption===selected.caption));
    if(selected?.id){const object=record().objects.find(o=>o.id===selected.id);if(object?.kind==='text')askText('Изменить текст',object.text,text=>{const value=record();value.objects.find(o=>o.id===object.id).text=text;commit(value);});}
  }
  function createSlide(preset={}){
    const controller=window.PresenterSlideController;if(!controller)return report('Дождитесь загрузки презентации.');
    modal('Новый экран',body=>{
      body.append(element('label',{},'Название слайда'),element('input',{maxlength:120,'aria-label':'Название слайда',value:'Новый слайд'}));
      const select=element('select',{id:'new-slide-stage','aria-label':'Этап нового экрана'});brandContent.navigation.forEach(stage=>select.append(new Option(stage.number+'. '+stage.title,String(stage.number))));select.value=String(preset.stage||controller.stage());body.append(element('label',{for:'new-slide-stage'},'Этап нового экрана'),select);const label=element('label',{}),check=element('input',{type:'checkbox','aria-label':'Создать без связей'});check.checked=Boolean(preset.detached);label.append(check,document.createTextNode(' Создать без связей'));body.append(label);
    },body=>{
      const title=body.querySelector('input').value.trim();if(!title)throw Error('Введите название.');
      const number=Number(body.querySelector('select').value),after=preset.after||controller.after();
      const id='C-'+crypto.randomUUID(),value=emptyRecord();value.fields={title,context:'',stage:String(number),after,needsMode:'none',detached:body.querySelector('[aria-label="Создать без связей"]').checked?'yes':'no'};value.images={hero:{src:'media/ui/brand-full.svg',fit:'contain'}};
      addAuthoredDefinition('$slide:'+id,value,number,after);controller.open(id);
    });
  }
  function createChoice(number,after,detached=false){
    modal('Новая развилка',body=>{body.append(element('label',{},'Название развилки'),element('input',{'aria-label':'Название развилки',maxlength:120,value:'Выберите вариант'}));},body=>{
      const title=body.querySelector('input').value.trim();if(!title)throw Error('Введите название развилки.');
      const id='N-'+crypto.randomUUID(),value=emptyRecord();value.fields={title,stage:String(number),after,kind:'choice',detached:detached?'yes':'no'};
      addAuthoredDefinition('$node:'+id,value,number,after);window.PresenterRouteGraph.focus(id);
    });
  }
  function editSlideTexts(){
    const editable=['title','intro','context','manager-cue','manager-cue-action'].filter(key=>fields.get(key)?.node.isConnected);
    const labels={title:'Заголовок для клиента',intro:'Текст под заголовком',context:'Текст под картинкой','manager-cue':'Реплика менеджера','manager-cue-action':'Подсказка менеджеру'};
    const dialog=modal('Тексты слайда',body=>{
      body.append(element('p',{},'Реплику и подсказку видит только менеджер. Клиент видит заголовок и обычный текст. В полях Enter переносит строку. На самом слайде: Shift+Enter — перенос, Enter — сохранить.'));
      for(const key of editable){const label=element('label',{},labels[key]),input=element('textarea',{'data-text-key':key,'aria-label':labels[key],rows:key==='title'?2:3,maxlength:1200});input.value=fields.get(key).node.textContent;label.append(input);body.append(label);}
    },body=>{const value=record();body.querySelectorAll('[data-text-key]').forEach(input=>value.fields[input.dataset.textKey]=input.value);commit(value);});
    dialog.querySelector('.dialog-actions .primary').textContent='Сохранить';
  }
  function removeAuthoredNode(id,number){
    const doc=mergedDoc(),nodeKey=id.startsWith('N-')?'$node:'+id:'$slide:'+id,graphKey=window.RouteGraphModel.key(number);
    const links=doc.layout[graphKey]||window.RouteGraphModel.defaults(doc,number),incoming=links.filter(s=>s.split('|')[1]===id),outgoing=links.filter(s=>s.split('|')[0]===id);
    const next=links.filter(s=>!s.startsWith(id+'|')&&s.split('|')[1]!==id);
    for(const before of incoming)for(const after of outgoing){const[a,,condition]=before.split('|'),[,b]=after.split('|');if(a!==b)next.push(a+'|'+b+'|'+condition);}
    const hidden=[...new Set([...(doc.layout['hidden-slides']||[]),id])];doc.layout['hidden-slides']=hidden;
    if(id.startsWith('N-'))delete doc.scenes[nodeKey];
    const remaining=window.RouteGraphModel.definition(doc,number).root;
    if(remaining)doc.layout[graphKey]=[...new Set(next)];else delete doc.layout[graphKey];
    validateDoc(doc);
    const operations=[['layout','hidden-slides',hidden],['layout',graphKey,remaining?doc.layout[graphKey]:null]];if(id.startsWith('N-'))operations.push(['scenes',nodeKey,null]);changeMany(operations);
  }
  function deleteSlide(){
    const controller=window.PresenterSlideController;if(!controller?.canDelete())return;
    const doc=mergedDoc(),skipped=[...new Set([...(doc.layout['skipped-slides']||[]),currentScene])];change('layout','skipped-slides',skipped);report('Экран удален. Его можно вернуть кнопкой отмены.');
  }
  function configureNeeds(){
    const id=currentScene,custom=Boolean(publicStory.scenes[id]?.custom),definitionKey=(custom?'$slide:':'$screen:')+id,definition=clone(mergedDoc().scenes[definitionKey]||emptyRecord());
    definition.fields ||= {};
    if(!custom&&!mergedDoc().scenes[definitionKey]&&(!document.getElementById('visual-controls').hidden||id==='U07'&&isInfrastructureStory(id)||sourceStoryExperience(id)?.entry===id&&sourceStoryExperience(id).choices.length)){
      definition.fields.needsMode='question';definition.fields.question=id==='U05'?'Как вы обычно добираетесь?':id==='U07'&&isInfrastructureStory(id)?'Что важно в повседневной жизни?':sourceStoryExperience(id)?.entry===id?'Что хотите рассмотреть подробнее?':'Что важнее на этом слайде?';
      (visualContexts[id]||[]).forEach((option,i)=>{if(option){definition.fields['choice-'+(i+1)]=id==='U05'?['Общественный транспорт','Личный автомобиль'][i]||option.control:option.control;if(id==='U05'){definition.fields['next-'+(i+1)]=i===0?'T01.1':'T02.1';definition.fields['transport-'+(i+1)]=i===0?'mt':'auto';}else if(id==='U07'&&isInfrastructureStory(id)){definition.fields['next-'+(i+1)]=brandContent.infrastructure.choices[i]?.first||'';}else if(sourceStoryExperience(id)?.entry===id){definition.fields['next-'+(i+1)]=sourceStoryExperience(id).choices[i]?.first||'';}}});
    }

    const existing=Object.entries(definition.fields).filter(([key])=>key.startsWith('choice-'));
    let nextSlot=Math.max(0,...existing.map(([key])=>Number(key.slice(7))))+1;
    const rows=existing.filter(([,label])=>label.trim()).map(([key,label])=>({slot:Number(key.slice(7)),label,next:definition.fields['next-'+key.slice(7)]||'',transport:definition.fields['transport-'+key.slice(7)]||''})).sort((a,b)=>a.slot-b.slot);
    const saveConfiguration=body=>{
      const value=clone(definition),mode=body.querySelector('[name=needs-mode]').value,question=body.querySelector('[name=needs-question]').value.trim();
      value.fields.needsMode=mode;value.fields.question=question;
      for(const[key]of existing)value.fields[key]='';
      const inputs=[...body.querySelectorAll('[data-answer-slot]')];
      for(const input of inputs){const text=input.value.trim();if(mode==='question'&&!text)throw Error('Заполните ответы или удалите пустую строку.');value.fields['choice-'+input.dataset.answerSlot]=text;value.fields['next-'+input.dataset.answerSlot]=body.querySelector('[data-next-slot="'+input.dataset.answerSlot+'"]').value;value.fields['transport-'+input.dataset.answerSlot]=body.querySelector('[data-transport-slot="'+input.dataset.answerSlot+'"]')?.value||'';}
      const doc=emptyDoc();doc.scenes[definitionKey]=value;const validated=validateDoc(doc).scenes[definitionKey];
      const full=mergedDoc();full.scenes[definitionKey]=validated;const number=window.PresenterSlideController.stage(),key=window.RouteGraphModel.key(number);let links=full.layout[key]||window.RouteGraphModel.defaults(full,number);const formerAnswers=links.filter(line=>line.startsWith(id+'|')&&line.split('|')[2].startsWith('answer'));links=links.filter(line=>!formerAnswers.includes(line));const nextAnswerTargets=new Set(mode==='question'?inputs.map(input=>value.fields['next-'+input.dataset.answerSlot]).filter(Boolean):[]);links.push(...formerAnswers.filter(line=>!nextAnswerTargets.has(line.split('|')[1])).map(line=>line.split('|').slice(0,2).join('|')+'|detail'));if(mode==='question')for(const input of inputs){const slot=input.dataset.answerSlot,target=value.fields['next-'+slot],transport=value.fields['transport-'+slot];if(target){links.push(id+'|'+target+'|answer'+slot);if(id==='U05'&&transport){links=links.filter(line=>!(line.startsWith(id+'|')&&line.endsWith('|'+transport)));links.push(id+'|'+target+'|'+transport);}}}for(const line of [...links]){const target=line.split('|')[1];if(line.split('|')[2].startsWith('answer')&&target!==window.RouteGraphModel.definition(full,number).exit&&!links.some(edge=>edge.startsWith(target+'|')))links.push(target+'|'+(number===4&&target!=='U06'?'U06':window.RouteGraphModel.definition(full,number).exit)+'|any');}links=[...new Set(links)];full.layout[key]=links;validateDoc(full);changeMany([['scenes',definitionKey,validated],['layout',key,links]]);
    };
    const dialog=modal('Тип экрана и варианты показа',body=>{
      body.append(element('p',{},'Вопрос и ответы видит менеджер. Для каждого ответа можно отдельно изменить картинку, тексты и плашки.'));
      const select=element('select',{name:'needs-mode','aria-label':'Тип экрана'});for(const[value,label]of [['none','Обычный'],['question','Интерактивный']])select.append(new Option(label,value));select.value=definition.fields.needsMode==='question'?'question':'none';body.append(select);
      const config=element('section'),label=element('label',{},'Вопрос менеджера'),question=element('input',{name:'needs-question',maxlength:240,'aria-label':'Вопрос менеджера'});question.value=definition.fields.question||'';label.append(question);config.append(label);
      const list=element('div',{'aria-label':'Варианты ответа'});config.append(list);
      const addRow=row=>{
        const wrap=element('div',{class:'editor-choice-row'}),input=element('input',{'data-answer-slot':row.slot,'aria-label':'Ответ '+row.slot,maxlength:120});input.value=row.label;
        const frame=element('button',{type:'button'},'Настроить кадр'),remove=element('button',{type:'button','aria-label':'Удалить ответ '+row.slot},'×');
        remove.onclick=()=>wrap.remove();frame.onclick=()=>{try{saveConfiguration(body);window.PresenterSlideController.selectChoice(row.slot,true);dialog.close();report('Выбран ответ «'+input.value.trim()+'». Меняйте картинку, тексты и плашки обычными инструментами.');}catch(error){dialog.querySelector('[role=status]').textContent=error.message;}};
        const next=element('select',{'data-next-slot':row.slot,'aria-label':'Переход после ответа '+row.slot});next.append(new Option('Продолжить по истории',''));const doc=mergedDoc(),number=window.PresenterSlideController.stage();window.RouteGraphModel.ids(doc,number).filter(target=>target!==id).forEach(target=>next.append(new Option(doc.scenes?.['$node:'+target]?.fields.title||doc.scenes?.['$slide:'+target]?.fields.title||brandContent.scenes[target]?.title||target,target)));next.value=row.next||'';wrap.append(input,next);if(window.PresenterSlideController.stage()===4){const transport=element('select',{'data-transport-slot':row.slot,'aria-label':'Способ поездки для ответа '+row.slot});for(const[v,t]of [['','Не менять способ поездки'],['auto','На машине'],['mt','Общественный транспорт'],['pd','Пешком']])transport.append(new Option(t,v));transport.value=row.transport||'';wrap.append(transport);}wrap.append(frame,remove);list.append(wrap);
      };
      rows.forEach(addRow);
      const add=element('button',{type:'button',class:'secondary'},'+ Ответ');add.onclick=()=>{if(nextSlot>20){dialog.querySelector('[role=status]').textContent='На слайде уже использованы 20 вариантов. Создайте новый слайд для следующего вопроса.';return;}addRow({slot:nextSlot++,label:''});list.lastElementChild.querySelector('input').focus();};config.append(add);
      config.append(element('p',{class:'editor-choice-status'},'«Пока не уточнили» — исходный кадр без выбранного ответа. Удаленные ответы не используют повторно старые изображения.'));
      body.append(config);const update=()=>{config.hidden=select.value!=='question';};select.onchange=update;update();
    },saveConfiguration);
    dialog.querySelector('.dialog-actions .primary').textContent='Сохранить';
  }
  function moveVisualLayer(front){
    const key=selected?.id?'object:'+selected.id:selected?.placement|| (selected?.caption?'caption:'+selected.caption:'');
    if(!key)return report('Выберите рисунок или плашку. Скрытый рисунок можно выбрать в списке объектов.');
    const value=record(),keys=[...value.objects.map(o=>'object:'+o.id),...placementNodes.keys()];
    commit(PresenterLayers.move(value,key,front,keys));report(front?'Объект перенесен на передний план.':'Объект перенесен на задний план.');
  }
  function removeSelected(){
    const value=record();
    if(selected?.id)delete value.fields['overlay-layer-object:'+selected.id];if(selected?.caption)delete value.fields['overlay-layer-caption:'+selected.caption];
    if(selected?.id)value.objects=value.objects.filter(o=>o.id!==selected.id);
    else if(selected?.caption){value.captions=captions().filter(c=>c.id!==selected.caption);if(value.positions)delete value.positions[`caption:${selected.caption}`];}
    else if(selected?.field){saveField(selected.field,'');selected=undefined;return;}
    else return;
    selected=undefined;commit(value);
  }
  function reorder(node,beforeNode){
    if(!node||!beforeNode||node.parentElement!==beforeNode.parentElement||node.dataset.editorBlock!==beforeNode.dataset.editorBlock)return;
    const parent=node.parentElement;parent.insertBefore(node,beforeNode);
    const ids=[...parent.children].map(n=>n.dataset.editorBlockId).filter(Boolean);
    if(node.dataset.editorBlock==='captions'){const byId=new Map(captions().map(c=>[c.id,c]));const value=record();value.captions=ids.map(id=>byId.get(id)).filter(Boolean);commit(value);}
    else change('layout',node.dataset.editorBlock,ids);
  }
  function moveSelected(direction){
    const node=selectedBlock;if(!node?.isConnected)return report('Сначала выберите блок за значок ⠿.');
    const sibling=direction<0?node.previousElementSibling:node.nextElementSibling;if(!sibling)return;
    if(direction<0)reorder(node,sibling);
    else {const parent=node.parentElement;parent.insertBefore(sibling,node);const ids=[...parent.children].map(n=>n.dataset.editorBlockId).filter(Boolean);if(node.dataset.editorBlock==='captions'){const map=new Map(captions().map(c=>[c.id,c]));const value=record();value.captions=ids.map(id=>map.get(id)).filter(Boolean);commit(value);}else change('layout',node.dataset.editorBlock,ids);}
  }
  function pointerDown(event){
    if(!enabled||event.button!==0||inlineEdit)return;
    if(event.target.closest('.slide-meta-edit'))return;
    if(tool==='select'&&event.target.closest('video'))return;
    const native=event.target.closest('[data-editor-field],[data-editor-caption]');
    if(tool==='select'&&native){
      event.preventDefault();event.stopPropagation();selectNative(native);
      const key=native.closest('[data-editor-placement]')?.dataset.editorPlacement,desc=placementNodes.get(key);
      if(desc){captionDrag={...desc,key,capture:native,startX:event.clientX,startY:event.clientY,center:captionCenter(desc.node,desc.frame),moved:false};native.setPointerCapture(event.pointerId);}
      return;
    }
    if(!frameEl?.contains(event.target)||!canvas||tool==='move')return;
    event.preventDefault();event.stopPropagation();const p=point(event),value=record();
    if(tool==='text'){askText('Текст на изображении','',text=>{if(!text.trim())throw Error('Введите текст.');const next=record();next.objects.push({id:crypto.randomUUID(),kind:'text',color,stroke,x:p[0],y:p[1],w:180,h:70,text});commit(next);});return;}
    const hit=event.target.closest('[data-object]')?.dataset.object;
    if(tool==='select'){
      if(!hit){selected=undefined;renderObjects();return;}
      selected={id:hit};drawing={start:p,before:value,id:hit,bounds:bounds(value.objects.find(o=>o.id===hit)),resize:Boolean(event.target.closest('[data-resize]'))};renderObjects();
    }else{
      if(value.objects.length>=150){report('На этом слайде уже 150 рисунков. Удалите ненужные объекты.');return;}
      const object={id:crypto.randomUUID(),kind:tool,color,stroke,x:p[0],y:p[1],w:0,h:0};
      if(tool==='pencil')object.points=[p];value.objects.push(object);drawing={start:p,before:record(),value,id:object.id};selected={id:object.id};renderObjects(value);
    }
    frameEl.setPointerCapture(event.pointerId);
  }
  function pointerMove(event){
    if(captionDrag){
      const d=captionDrag,dx=event.clientX-d.startX,dy=event.clientY-d.startY;if(!d.moved&&Math.hypot(dx,dy)<4)return;
      d.moved=true;const box=d.frame.getBoundingClientRect();d.latest=clampCaption(d.node,d.frame,{x:d.center.x+dx/box.width*100,y:d.center.y+dy/box.height*100});placeCaption(d.node,d.latest);return;
    }
    if(!drawing)return;const p=point(event),value=clone(drawing.value||drawing.before),object=value.objects.find(o=>o.id===drawing.id);if(!object)return;
    const dx=p[0]-drawing.start[0],dy=p[1]-drawing.start[1];
    if(!drawing.value){
      if(drawing.resize){const b=drawing.bounds,sx=Math.max(5,b.w+dx)/Math.max(1,b.w),sy=Math.max(5,b.h+dy)/Math.max(1,b.h);if(object.kind==='text')object.fontSize=bounded((object.fontSize||28)*Math.max(sx,sy),10,160);else if(object.points)object.points=object.points.map(([x,y])=>[b.x+(x-b.x)*sx,b.y+(y-b.y)*sy]);else{object.w*=sx;object.h*=sy;}}
      else if(object.points)object.points=object.points.map(([x,y])=>[x+dx,y+dy]);else{object.x+=dx;object.y+=dy;}
    }else if(object.kind==='pencil'){const points=drawing.value.objects.find(o=>o.id===drawing.id).points;if(points.length<1000)points.push(p);object.points=clone(points);}
    else if(['circle','rect'].includes(object.kind)){const g=geometry(),size=Math.max(Math.abs(dx)*g.width,Math.abs(dy)*g.height);object.w=Math.sign(dx||1)*size/g.width;object.h=Math.sign(dy||1)*size/g.height;}
    else{object.w=dx;object.h=dy;}
    drawing.latest=value;renderObjects(value);
  }
  function pointerUp(event){
    if(captionDrag){
      const d=captionDrag;captionDrag=undefined;if(d.capture.hasPointerCapture(event.pointerId))d.capture.releasePointerCapture(event.pointerId);
      if(d.moved){const value=record();value.positions={...value.positions,[d.key]:d.latest};if(d.key.startsWith('caption:')&&value.fields['video-caption-placement']==='below')delete value.fields['video-caption-placement'];commit(value);}return;
    }
    if(!drawing)return;const value=drawing.latest||drawing.value;const wasCreate=Boolean(drawing.value);drawing=undefined;
    if(frameEl?.hasPointerCapture(event.pointerId))frameEl.releasePointerCapture(event.pointerId);
    if(value){const o=value.objects.find(o=>o.id===selected?.id);if(wasCreate&&o&&((o.kind==='pencil'&&o.points.length<2)||(o.kind!=='pencil'&&Math.abs(o.w)+Math.abs(o.h)<2))){renderObjects();return;}try{commit(value);}catch(error){report(error.message);renderObjects();}}else renderObjects();
  }
  function acknowledge(saved,sentGeneration,mediaRef){
      workspace.mediaRef=/^[a-f0-9]{40}$/i.test(mediaRef)?mediaRef:workspace.ref;
      const current=validateDoc(mergedDoc());published=validateDoc(saved);drafts={scenes:{},layout:{}};
      if(draftGeneration!==sentGeneration)for(const group of ['scenes','layout'])for(const key of new Set([...Object.keys(published[group]),...Object.keys(current[group])])){const before=published[group][key]??null,after=current[group][key]??null;if(!equal(before,after))drafts[group][key]={before:clone(before),after:clone(after)};}
      histories=[];redos=[];persist();reconcile();const message=draftGeneration===sentGeneration?'Текущая версия опубликована. В других окнах она загрузится при обновлении страницы.':'Отправленный снимок опубликован. Более новые правки сохранены в черновике.';report(message);return message;
    }
  function versionHistory(){
    PresenterHistoryDialog({modal,element,report,
      prepareRestore:async()=>{
        if(!enabled||!PresenterEditorSession.held)throw Error('Сначала войдите в редактор этой копии.');
        const generation=draftGeneration,current=validateDoc(mergedDoc()),pending=Object.keys(imageTools.referenced(drafts,imageCache,published));
        await imageTools.hydrate(current,imageCache);await imageTools.storeAll(imageCache);await PresenterRecovery.save(current,pending,true);return generation;
      },
      applyRestore:async(result,generation)=>{
        if(!enabled||!PresenterEditorSession.held)return;
        acknowledge(result.doc,generation,result.commit);
      }
    });
  }
  async function publishGitHub(){
    if(!Object.keys(drafts.scenes).length&&!Object.keys(drafts.layout).length){report('Нет неопубликованных правок.');return;}
    let feedback,completed=false;
    const dialog=modal('Опубликовать: '+workspace.title,body=>{
      body.append(element('p',{},'Сохраним текущие тексты, медиа, плашки и их расположение в копии «'+workspace.title+'». Ответы клиента и заметки встречи не публикуются.'));
      body.append(element('label',{},'GitHub-токен: Contents → Read and write для sales-presenter-demo'));
      body.append(element('input',{type:'password',autocomplete:'off','aria-label':'GitHub-токен',placeholder:'Полное значение токена GitHub'}));
      body.append(element('p',{},'Код 8378 открывает редактор. Для отправки нужен GitHub-токен.'));
      feedback=PresenterPublishFeedback(body);
    },async(body,status)=>{
      if(completed)return;
      const input=body.querySelector('input'),token=input.value.trim();
      if(!token)throw Error('Нужен токен GitHub. Код 8378 только открывает инструменты.');
      if(token==='8378'){input.value='';throw Error('8378 — код редактора. Для публикации нужно полное значение GitHub-токена. Локальные правки сохранены.');}
      feedback.start(status);input.disabled=true;
      try{
        if(!workspace.valid)throw Error('Неизвестная рабочая копия. Откройте ее со страницы рабочих версий.');
        const sentGeneration=draftGeneration,latest=validateDoc(mergedDoc()),url=workspace.apiPath;
        latest.revision=crypto.randomUUID();latest.updatedAt=new Date().toISOString();
        const headers={Accept:'application/vnd.github+json',Authorization:`Bearer ${token}`,'X-GitHub-Api-Version':'2022-11-28'};
        const response=await feedback.request(url+'?ref='+encodeURIComponent(workspace.ref),{headers,cache:'no-store'});
        if(!response.ok)throw Error(response.status===401?'GitHub: 401. Токен не принят. Проверьте полное значение токена. Локальные правки сохранены.':`GitHub: ${response.status}. Проверьте токен и доступ к репозиторию. Локальный черновик сохранен.`);
        const file=await feedback.json(response),remote=validateDoc(PresenterWorkspaceGitHub.decode(file));
        if(!PresenterMerge.equal(PresenterMerge.payload(remote),PresenterMerge.payload(published))){
          if(PresenterMerge.equal(PresenterMerge.payload(remote),PresenterMerge.payload(latest))){const message=acknowledge(remote,sentGeneration);completed=true;feedback.complete('Эти изменения уже сохранены в GitHub. Повторная запись не потребовалась. '+message);return false;}
          throw Error('Эта рабочая копия изменилась после открытия. Локальный черновик сохранен. Скачайте его и загрузите свежую версию перед объединением.');
        }
        const encoded=new TextEncoder().encode(JSON.stringify(latest,null,2));let binary='';for(const byte of encoded)binary+=String.fromCharCode(byte);
        if(encoded.byteLength>900000)throw Error('Файл правок больше 900 КБ. Скачайте JSON и сократите тексты или количество фигур перед публикацией.');
        feedback.stage(1,'Проверяем и сохраняем картинки и видео…');
        await imageTools.publish(latest,imageCache,workspace.contentsRoot,headers,text=>feedback.stage(1,text),workspace.ref,(url,options)=>feedback.request(url,options,90000));
        feedback.stage(2,'Отправляем текущий снимок правок в GitHub…');
        const put=await feedback.request(url,{method:'PUT',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({message:'Publish current presentation snapshot',content:btoa(binary),sha:file.sha,branch:workspace.ref})});
        if(!put.ok)throw Error(put.status===409?'Версия в GitHub изменилась. Повторите публикацию: чужие правки не перезаписаны. Загруженные картинки останутся в репозитории.':put.status===401?'GitHub: 401. Токен не принят. Локальные правки сохранены.':`GitHub: ${put.status}. Публикация не подтверждена. Локальный черновик сохранен.`);
        feedback.stage(3,'Получаем подтверждение сохранения от GitHub…');
        const confirmation=await feedback.json(put);if(!confirmation.commit?.sha)throw Error('GitHub не вернул подтверждение версии. Результат отправки пока не подтвержден. Локальный черновик сохранен.');
        const message=acknowledge(latest,sentGeneration,confirmation.commit.sha);completed=true;feedback.complete(message,confirmation.commit.sha);return false;
      }catch(error){feedback.fail(error);throw error;}finally{input.value='';input.disabled=false;}
    });
    dialog.classList.add('editor-publication-dialog');dialog.addEventListener('close',()=>{feedback.close();const input=dialog.querySelector('input');if(input)input.value='';});
  }
  function exportJSON(){const pending=new Map(Object.entries(imageTools.referenced(drafts,imageCache,published)));const blob=new Blob([JSON.stringify(imageTools.withData(mergedDoc(),pending),null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),link=element('a',{href:url,download:'presentation-edits.json'});link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  async function exportPreviousDraft(){
    try{const saved=localStorage.getItem(storageKey+'.previous');if(!saved)return report('Предыдущего черновика нет.');const doc=JSON.parse(saved);await imageTools.hydrate(doc,imageCache);for(const src of doc.recovery?.pending||[])if(!imageCache.has(src))throw Error('Файл архива отсутствует в этом браузере: '+src+'. Загрузите его заново.');const portable=imageTools.withData(doc,imageCache),url=URL.createObjectURL(new Blob([JSON.stringify(portable,null,2)],{type:'application/json'}));element('a',{href:url,download:'presentation-previous-draft.json'}).click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(error){report(error.message);}
  }
  async function recoveryHistory(){
    try{const archives=await PresenterRecovery.list();if(!archives.length)return report('История восстановления пока пуста.');modal('История восстановления',body=>{body.append(element('p',{},'Скачайте нужный снимок, затем загрузите JSON для подтверждаемого восстановления. Снимки хранятся только в этом браузере.'));const select=element('select',{'aria-label':'Снимок восстановления'});for(const archive of archives)select.append(new Option(new Date(archive.at).toLocaleString('ru-RU'),archive.id));body.append(select);},async body=>{const archive=await PresenterRecovery.get(body.querySelector('select').value);if(!archive)throw Error('Снимок не найден.');await imageTools.hydrate(archive.doc,imageCache);for(const src of archive.pending)if(!imageCache.has(src))throw Error('Медиа снимка отсутствует: '+src);const doc=imageTools.withData(archive.doc,imageCache);doc.recovery={kind:'full-snapshot',completeBase:archive.completeBase!==false,pending:archive.pending};const url=URL.createObjectURL(new Blob([JSON.stringify(doc,null,2)],{type:'application/json'}));element('a',{href:url,download:'presentation-recovery.json'}).click();setTimeout(()=>URL.revokeObjectURL(url),1000);});}catch(error){report(error.message);}
  }
  function importJSON(){
    const input=element('input',{type:'file',accept:'.json,application/json'});
    input.onchange=async()=>{try{
      const file=input.files[0];if(!file)return;if(file.size>40_000_000)throw Error('Файл больше 40 МБ.');
      const raw=JSON.parse(await file.text()),isRecovery=raw.recovery?.kind==='full-snapshot'&&raw.recovery?.completeBase!==false,doc=imageTools.ingest(validateDoc(raw),imageCache);
      await imageTools.hydrate(doc,imageCache);await imageTools.storeAll(imageCache);
      const apply=async()=>{
        const before=clone(drafts),current=mergedDoc(),future=clone(drafts),operations=[];
        if(isRecovery){await imageTools.hydrate(current,imageCache);await imageTools.storeAll(imageCache);await PresenterRecovery.save(current);}
        for(const group of ['scenes','layout'])for(const key of new Set([...Object.keys(doc[group]),...(isRecovery?Object.keys(current[group]):[])])){
          const value=doc[group][key]??null;operations.push([group,key,value]);if(group==='scenes')future.scenes[key]={before:published.scenes[key]||null,after:value};
        }
        imageTools.checkPending(imageTools.referenced(future,imageCache,published));changeMany(operations);report(isRecovery?'Снимок восстановлен локально, включая удаленные слайды. Текущая версия сохранена в истории восстановления. Для команды: «Опубликовать».':'JSON импортирован в локальный черновик. Для всех: «Опубликовать».');
      };
      if(isRecovery)modal('Восстановить снимок?',body=>body.append(element('p',{},'Локальная копия будет заменена снимком, включая порядок, удаленные слайды и медиа. Текущая копия сохранится в истории восстановления. Общая публикация не изменится до отдельного сохранения.')),apply);
      else await apply();
    }catch(error){report(error.message);}};input.click();
  }
  function replaceImage(){
    const targets=imageTools.targets(stageEl);if(!targets.length){report('На этом кадре нет медиа для замены.');return;}
    const editingKey=currentKey;let picked,preparing=false,reset=false,preparationError=false;
    const dialog=modal('Картинка или видео',body=>{
      const target=element('select',{'aria-label':'Медиа на слайде'});targets.forEach(t=>target.append(new Option(t.label,t.id)));body.append(element('label',{},'Что изменить'),target);
      let preview=element('img',{class:'editor-image-preview',alt:'Предпросмотр медиа'});body.append(preview);
      const library=element('select',{'aria-label':'Библиотека медиа'});library.append(new Option('Выберите медиа',''));imageTools.library(mergedDoc()).forEach(item=>library.append(new Option(item.label,item.src)));body.append(element('label',{},'Из библиотеки презентации'),library);
      const file=element('input',{type:'file',accept:'image/jpeg,image/png,image/webp,video/webm','aria-label':'Загрузить медиа'});body.append(element('label',{},'Или загрузить изображение / WebM с компьютера'),file);
      const fit=element('select',{'aria-label':'Размещение медиа'});fit.append(new Option('Заполнить кадр','cover'),new Option('Показать целиком','contain'));body.append(element('label',{},'Размещение'),fit);
      const videoOptions=element('div',{class:'editor-video-options'}),muted=element('input',{type:'checkbox','aria-label':'Без звука'}),loop=element('input',{type:'checkbox','aria-label':'Повторять видео'});muted.checked=true;
      for(const[input,text]of [[muted,'Без звука'],[loop,'Повторять видео']]){const label=element('label');label.append(input,document.createTextNode(text));videoOptions.append(label);}body.append(videoOptions);
      const keepLabel=element('label',{class:'editor-keep-drawings'}),keep=element('input',{type:'checkbox','aria-label':'Сохранить рисунки'});keepLabel.append(keep,document.createTextNode('Сохранить фигуры, стрелки и свободный текст'));body.append(keepLabel);
      body.append(element('p',{},'Изображения сохраняются в WebP. Видео WebM: до 20 МБ; до публикации не больше 24 МБ новых файлов. Плашки останутся; проверьте, подходят ли они новому содержанию.'));
      const progress=element('p',{role:'status'}),restore=element('button',{type:'button',class:'secondary'},'Вернуть исходное медиа');body.append(progress,restore);
      const current=()=>targets.find(t=>t.id===target.value);
      const display=(src,video=false)=>{const tag=video?'VIDEO':'IMG';if(preview.tagName!==tag){const next=element(tag.toLowerCase(),{class:'editor-image-preview'});if(preview.tagName==='VIDEO')preview.pause();preview.replaceWith(next);preview=next;}if(video){preview.controls=true;preview.muted=muted.checked;preview.loop=loop.checked;preview.playsInline=true;}preview.src=src;preview.style.objectFit=fit.value;videoOptions.hidden=!video;};
      const show=()=>{const image=record().images[target.value];fit.value=image?.fit||getComputedStyle(current().node).objectFit||'cover';muted.checked=image?.muted!==false;loop.checked=Boolean(image?.loop);display(imageCache.get(image?.src)||image?.src||current().node.dataset.editorOriginalSrc,image?.kind==='video');picked=undefined;reset=false;preparationError=false;library.value='';file.value='';};
      target.onchange=()=>{show();dialog.querySelector('.dialog-actions .primary').disabled=false;progress.textContent='';};
      library.onchange=()=>{if(!library.value)return;picked=imageTools.validate({src:library.value,fit:fit.value});reset=false;preparationError=false;dialog.querySelector('.dialog-actions .primary').disabled=false;muted.checked=true;loop.checked=false;display(imageCache.get(picked.src)||picked.src,picked.kind==='video');file.value='';progress.textContent='';};
      fit.onchange=()=>preview.style.objectFit=fit.value;muted.onchange=()=>{if(preview.tagName==='VIDEO')preview.muted=muted.checked;};loop.onchange=()=>{if(preview.tagName==='VIDEO')preview.loop=loop.checked;};
      file.onchange=async()=>{if(!file.files[0])return;preparing=true;preparationError=false;target.disabled=library.disabled=file.disabled=true;progress.textContent='Подготавливаем медиа…';dialog.querySelector('.dialog-actions .primary').disabled=true;
        try{picked=await imageTools.prepare(file.files[0]);reset=false;muted.checked=true;loop.checked=false;display(picked.dataUrl,picked.kind==='video');library.value='';progress.textContent='Медиа подготовлено. Нажмите «Заменить».';}
        catch(error){picked=undefined;preparationError=true;progress.textContent=error.message;}finally{preparing=false;target.disabled=library.disabled=file.disabled=false;dialog.querySelector('.dialog-actions .primary').disabled=preparationError;}};
      restore.onclick=()=>{if(preparing)return;reset=true;picked=undefined;preparationError=false;dialog.querySelector('.dialog-actions .primary').disabled=false;display(current().node.dataset.editorOriginalSrc);progress.textContent='Исходное медиа будет восстановлено после подтверждения.';};show();
    },body=>{
      if(editingKey!==currentKey)throw Error('Кадр изменился. Откройте медиа заново.');if(preparing)throw Error('Дождитесь подготовки медиа.');
      const target=body.querySelector('[aria-label="Медиа на слайде"]').value,value=record();
      if(reset)delete value.images[target];else{const image=picked||value.images[target];if(!image)throw Error('Выберите медиа из библиотеки или файл.');if(image.dataUrl)imageCache.set(image.src,image.dataUrl);const media={src:image.src,fit:body.querySelector('[aria-label="Размещение медиа"]').value};if(/\.(?:webm|mp4)$/i.test(image.src))Object.assign(media,{kind:'video',muted:body.querySelector('[aria-label="Без звука"]').checked,loop:body.querySelector('[aria-label="Повторять видео"]').checked});value.images[target]=media;
        const future=clone(drafts);future.scenes[currentKey]={before:published.scenes[currentKey]||null,after:value};imageTools.checkPending(imageTools.referenced(future,imageCache,published));}
      if(target==='hero'&&!body.querySelector('[aria-label="Сохранить рисунки"]').checked)value.objects=[];commit(value);report('Медиа изменено в черновике. Для коллег: «Опубликовать».');
    });dialog.classList.add('editor-image-dialog');dialog.querySelector('.dialog-actions .primary').textContent='Заменить';dialog.addEventListener('close',()=>dialog.querySelectorAll('video').forEach(video=>video.pause()));
  }
  async function enable(){if(!await PresenterEditorSession.acquire())throw Error('Эта рабочая копия уже редактируется в другой вкладке. Нажмите там «Готово» или закройте вкладку, затем повторите вход.');try{readLocalDraft();if(!await loadPublished())throw Error('Актуальная публикация недоступна. Повторите вход позже; черновик сохранен.');}catch(error){PresenterEditorSession.close();throw error;}enabled=true;document.body.classList.add('editor-on');const knowledge=document.getElementById('knowledge-card');if(knowledge?.hidden)knowledge.open=true;toolbar.hidden=false;chooseTool('select');reconcile();report('Режим правок. Двойной щелчок по тексту; рисунки создаются на изображении. Код 8378 — переключатель прототипа, не защита доступа.');}
  function buildUI(){
    const entry=element('button',{id:'editor-entry',disabled:true,type:'button',class:'editor-entry',title:'Редактировать прототип','aria-label':'Открыть режим редактирования'},'✎');
    entry.onclick=()=>{if(enabled)return;modal('Режим редактирования',body=>{body.append(element('label',{},'Код прототипа'));body.append(element('input',{type:'password',inputmode:'numeric',maxlength:4,autocomplete:'off','aria-label':'Код редактирования'}));body.append(element('p',{},'Правки сначала сохраняются в этом браузере. Общая публикация требует доступа к GitHub.'));const details=element('details'),summary=element('summary',{},'GitHub ограничил загрузку?');details.append(summary,element('p',{},'Укажите токен только при ошибке API. Он остается в памяти вкладки до выхода из редактора.'),element('input',{type:'password',autocomplete:'off','aria-label':'Токен для загрузки'}));body.append(details);},body=>{if(body.querySelector('input').value!=='8378')throw Error('Неверный код.');readToken=body.querySelector('[aria-label="Токен для загрузки"]').value.trim();return enable();});};document.body.append(entry);
    toolbar=element('section',{class:'editor-toolbar',hidden:true,'aria-label':'Инструменты редактирования'});
    const tools=element('div',{class:'editor-tools',role:'group','aria-label':'Инструмент'});
    for(const [id,label]of [['select','↖ Выбрать'],['move','⠿ Блоки'],['circle','○ Круг'],['rect','□ Квадрат'],['pencil','✎ Карандаш'],['arrow','↗ Стрелка'],['text','Т Текст']]){const b=element('button',{type:'button','data-tool':id,'aria-pressed':false},label);b.onclick=()=>chooseTool(id);tools.append(b);}toolbar.append(tools);
    const objectList=element('select',{id:'editor-object-list','aria-label':'Выбрать рисунок или текст'});objectList.onchange=()=>{const id=objectList.value;chooseTool('select');if(id.startsWith('placement:')){const item=placementNodes.get(id.slice(10));if(item)selectNative(item.field);}else if(id)selected={id};renderObjects();};toolbar.append(objectList);
    const action=(label,fn,attrs={})=>{const b=element('button',{type:'button',...attrs},label);b.onclick=fn;toolbar.append(b);return b;};
    if(window.PresenterLiveInk?.enabled())action('Указатель клиента',()=>PresenterLiveInk.configure(mergedDoc().scenes.$global?.fields||{},fields=>{if(!enabled)return;const value=clone(mergedDoc().scenes.$global||emptyRecord());Object.assign(value.fields,fields);change('scenes','$global',validateRecord(value));}));
    action('+ Слайд',createSlide);action('Удалить слайд',deleteSlide,{id:'editor-delete-slide'});action('Тексты',editSlideTexts);action('Верхний блок',editSlideMeta);action('Тип экрана',configureNeeds);action('Медиа',replaceImage);action('+ Плашка',addCaption);action('Изменить текст',editSelected);action('Удалить',removeSelected);action('На передний план',()=>moveVisualLayer(true));action('На задний план',()=>moveVisualLayer(false));action('↶',()=>undo(),{'aria-label':'Отменить'});action('↷',()=>undo(true),{'aria-label':'Повторить'});action('↑',()=>moveSelected(-1),{'aria-label':'Переместить блок раньше'});action('↓',()=>moveSelected(1),{'aria-label':'Переместить блок позже'});
    const label=element('label',{},'Цвет'),picker=element('input',{type:'color',value:color,'aria-label':'Цвет объекта'});picker.oninput=()=>{color=picker.value;if(selected?.id){const value=record(),o=value.objects.find(o=>o.id===selected.id);if(o){o.color=color;commit(value);}}};label.append(picker);toolbar.append(label);
    const widthLabel=element('label',{},'Линия'),width=element('input',{type:'number',min:1,max:12,value:3,'aria-label':'Толщина линии'});width.onchange=()=>{stroke=bounded(Number(width.value)||3,1,12);width.value=stroke;if(selected?.id){const value=record(),o=value.objects.find(o=>o.id===selected.id);if(o){o.stroke=stroke;commit(value);}}};widthLabel.append(width);toolbar.append(widthLabel);
    const extra=element('details'),summary=element('summary',{},'Файл и сброс'),extraBody=element('div',{class:'editor-extra'});extra.append(summary,extraBody);
    for(const [label,fn]of [['Скачать JSON',exportJSON],['Загрузить JSON',importJSON],['Очистить правки слайда',()=>{selected=undefined;commit(emptyRecord());}],['Отбросить локальный черновик',()=>modal('Отбросить локальные правки?',body=>body.append(element('p',{},'Общая версия в GitHub останется без изменений. Сначала скачайте свой JSON, если правки еще нужны. После сброса можно обновить страницу для получения общей версии.')),()=>{draftGeneration++;histories.push(clone(drafts));redos=[];drafts={scenes:{},layout:{}};selected=undefined;persist();reconcile();report('Локальный черновик отброшен. Обновите страницу, чтобы получить последнюю общую версию.');})],['Показ правок клиенту: вкл.',()=>{previewEnabled=!previewEnabled;toggle.textContent=`Показ правок клиенту: ${previewEnabled?'вкл.':'выкл.'}`;sendPreview();}]]){const b=element('button',{type:'button'},label);b.onclick=fn;extraBody.append(b);if(label.startsWith('Показ'))var toggle=b;}const previous=element('button',{id:'editor-previous',type:'button',hidden:!localStorage.getItem(storageKey+'.previous')},'Скачать предыдущий черновик');previous.onclick=exportPreviousDraft;extraBody.append(previous);const recovery=element('button',{type:'button'},'История восстановления');recovery.onclick=recoveryHistory;extraBody.append(recovery);toolbar.append(extra);
    const scope=element('span',{class:'workspace-badge'},workspace.title);toolbar.append(scope);const copies=element('a',{href:'workspaces.html',target:'_blank',rel:'noopener noreferrer',class:'workspace-link'},'Рабочие копии ↗');toolbar.append(copies);action('Ветка и история',versionHistory);action('Опубликовать',publishGitHub,{class:'editor-publish'});action('Готово',()=>{inlineEdit?.blur();readToken='';PresenterEditorSession.close();enabled=false;toolbar.hidden=true;document.body.classList.remove('editor-on');selected=undefined;reconcile();});
    statusEl=element('div',{class:'editor-status',role:'status','aria-live':'polite'});toolbar.append(statusEl);document.body.append(toolbar);
    document.addEventListener('pointerdown',pointerDown,true);document.addEventListener('pointermove',pointerMove);document.addEventListener('pointerup',pointerUp);document.addEventListener('pointercancel',event=>{drawing=undefined;captionDrag=undefined;reconcile();renderObjects();});
    document.addEventListener('dblclick',event=>{if(!enabled||tool!=='select')return;const native=event.target.closest('[data-editor-field],[data-editor-caption]');if(native){event.preventDefault();event.stopPropagation();editNative(native);}else if(event.target.closest('[data-object]'))editSelected();},true);
    document.addEventListener('click',event=>{if(!enabled)return;if(tool==='select'&&event.target.closest('[data-editor-field],[data-editor-caption]')&&!inlineEdit){event.preventDefault();event.stopImmediatePropagation();return;}const handle=event.target.closest('.editor-block-handle');if(handle){event.preventDefault();event.stopPropagation();document.querySelectorAll('.editor-selected-block').forEach(n=>n.classList.remove('editor-selected-block'));selectedBlock=handle.parentElement;selectedBlock.classList.add('editor-selected-block');}},true);
    document.addEventListener('dragstart',event=>{if(!enabled||tool!=='move'||!event.target.closest('.editor-block-handle'))return;dragBlock=event.target.closest('[data-editor-block]');event.dataTransfer.setData('text/plain',dragBlock.dataset.editorBlockId);event.dataTransfer.effectAllowed='move';});
    document.addEventListener('dragover',event=>{const target=event.target.closest('[data-editor-block]');if(dragBlock&&target&&target!==dragBlock&&target.parentElement===dragBlock.parentElement){event.preventDefault();target.classList.add('editor-drop-target');}});
    document.addEventListener('dragleave',event=>event.target.closest('[data-editor-block]')?.classList.remove('editor-drop-target'));
    document.addEventListener('drop',event=>{if(!dragBlock)return;const target=event.target.closest('[data-editor-block]');event.preventDefault();reorder(dragBlock,target);document.querySelectorAll('.editor-drop-target').forEach(n=>n.classList.remove('editor-drop-target'));dragBlock=undefined;});
    document.addEventListener('dragend',()=>{dragBlock=undefined;document.querySelectorAll('.editor-drop-target').forEach(n=>n.classList.remove('editor-drop-target'));});
    document.addEventListener('keydown',event=>{if(!enabled||event.target.closest('input,textarea,[contenteditable=true]')||document.querySelector('dialog[open]'))return;
      const desc=placementNodes.get(selected?.placement);
      if(desc&&['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)){
        event.preventDefault();const p=record(),center=captionCenter(desc.node,desc.frame),step=event.shiftKey?5:1;
        const x=center.x+({ArrowLeft:-step,ArrowRight:step}[event.key]||0),y=center.y+({ArrowUp:-step,ArrowDown:step}[event.key]||0);
        p.positions={...p.positions,[selected.placement]:clampCaption(desc.node,desc.frame,{x,y})};commit(p);return;
      }
      if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='z'){event.preventDefault();undo(event.shiftKey);}if(['Delete','Backspace'].includes(event.key)){event.preventDefault();removeSelected();}if(event.key==='Escape'){selected=undefined;selectedBlock=undefined;chooseTool('select');}});
  }
  document.addEventListener('presenter:media-error',event=>report(event.detail));
  function readLocalDraft(){
    drafts={scenes:{},layout:{}};savedRevision=undefined;savedBaseSnapshot=undefined;
    try{const saved=JSON.parse(localStorage.getItem(storageKey)||(workspace.id==='final'?localStorage.getItem('samolet.presenter.edits.v1'):null)||'null');if(saved){savedRevision=saved.baseRevision;savedBaseSnapshot=saved.baseSnapshot?imageTools.ingest(validateDoc(saved.baseSnapshot),imageCache):undefined;for(const [src,dataUrl]of Object.entries(saved.assets||{}))imageCache.set(src,imageTools.validate({src,dataUrl}).dataUrl);for(const group of ['scenes','layout'])for(const [key,entry]of Object.entries(saved[group]||{})){const normalized={};for(const side of ['before','after']){if(entry[side]===null)normalized[side]=null;else{const doc=emptyDoc();doc[group][key]=entry[side];normalized[side]=imageTools.ingest(validateDoc(doc,{deferGraph:true}),imageCache)[group][key];}}drafts[group][key]=normalized;}}}catch(_){drafts={scenes:{},layout:{}};imageCache.clear();}
  }
  if(isManager){
    readLocalDraft();
    buildUI();
    document.getElementById('knowledge-add')?.addEventListener('click',()=>{
      if(!enabled)return;
      chooseTool('select');
      editNative(document.getElementById('cue-proof'));
    });
    document.getElementById('configure-needs')?.addEventListener('click',()=>{if(enabled)configureNeeds();});
    // Manager controllers update cues after changing the public frame.
    const cueObserver=new MutationObserver(()=>schedule());
    document.querySelectorAll('#cue,#cue-action,#cue-title,#cue-proof').forEach(node=>cueObserver.observe(node,{childList:true,characterData:true,subtree:true}));
  }
  let publicationRequest;
  function loadPublished(){
    if(publicationRequest)return publicationRequest;
    publicationRequest=readPublished().finally(()=>{publicationRequest=undefined;});
    return publicationRequest;
  }
  async function readPublished(){
    try{
      if(!workspace.valid)throw Error(workspace.error||'Рабочая копия отсутствует в реестре.');
      const local=await fetch(`${workspace.path}?v=${showRelease}`,{cache:'no-store',signal:AbortSignal.timeout(10000)});
      if(!local.ok&&workspace.ref==='main')throw Error('Нет опубликованной презентации.');
      let doc=local.ok?await local.json():emptyDoc();
      let publicationSource='site';
      if(!local.headers.get('X-Presenter-Test-Fixture')&&!( !isManager&&remotePreview)){
        try{
          const readHeaders={Accept:'application/vnd.github+json',...(readToken?{Authorization:'Bearer '+readToken}:{})};
          let mediaRef=workspace.ref;
          if(workspace.ref!=='main'){const refResponse=await fetch(workspace.apiRoot+'/git/ref/heads/'+workspace.ref,{cache:'no-store',headers:readHeaders,signal:AbortSignal.timeout(10000)});if(!refResponse.ok)throw Error('GitHub не отдал рабочую ветку ('+refResponse.status+').');mediaRef=(await refResponse.json()).object.sha;}
          const response=await fetch(workspace.apiPath+'?ref='+encodeURIComponent(mediaRef),{cache:'no-store',headers:readHeaders,signal:AbortSignal.timeout(10000)});
          if(!response.ok)throw Error('GitHub не отдал публикацию ('+response.status+').');
          const file=await response.json(),bytes=Uint8Array.from(atob(file.content.replace(/\s/g,'')),c=>c.charCodeAt(0));
          doc=validateDoc(JSON.parse(new TextDecoder().decode(bytes)));workspace.mediaRef=mediaRef;publicationSource='github';
        }catch(error){
          // Public raw reads do not share the anonymous Contents API limit. Never send a token here.
          try{
            const raw=await fetch('https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/'+workspace.ref+'/'+workspace.path+'?v='+Date.now(),{cache:'no-store',signal:AbortSignal.timeout(10000)});
            if(!raw.ok)throw Error('Снимок ветки недоступен.');
            doc=validateDoc(await raw.json());workspace.mediaRef=workspace.ref;publicationSource='raw';
          }catch{
            if(!local.ok)throw Error('Не удалось загрузить рабочую копию. Повторите позже или укажите токен при входе.');
            // This is the deployed snapshot of THIS workspace, never the final or an empty template.
            workspace.mediaRef='main';report('Показан сохраненный снимок этой рабочей копии с сайта. При публикации проверим актуальную ветку GitHub.');
          }
        }
      }
      const next=imageTools.ingest(validateDoc(doc),imageCache);let archived=false;
      workspace.publicationSource=publicationSource;stageEl.dataset.publicationSource=publicationSource;
      const changedBase=savedBaseSnapshot?!PresenterMerge.equal(PresenterMerge.payload(savedBaseSnapshot),PresenterMerge.payload(next)):savedRevision&&savedRevision!==next.revision;
      if(isManager&&changedBase&&(Object.keys(drafts.scenes).length||Object.keys(drafts.layout).length)&&PresenterEditorSession.held){
        const old=clone(savedBaseSnapshot||emptyDoc());for(const group of ['scenes','layout'])for(const[key,entry]of Object.entries(drafts[group])){if(entry.after===null)delete old[group][key];else old[group][key]=clone(entry.after);}
        await imageTools.hydrate(old,imageCache);await imageTools.storeAll(imageCache);
        const known=new Set(Object.values((savedBaseSnapshot||emptyDoc()).scenes).flatMap(scene=>Object.values(scene.images||{}).map(image=>image.src))),pending=[...new Set(Object.values(old.scenes).flatMap(scene=>Object.values(scene.images||{}).map(image=>image.src)).filter(src=>/^media\/editor\//.test(src)&&!known.has(src)))];
        const archive=await PresenterRecovery.save(old,pending,Boolean(savedBaseSnapshot));old.recovery={kind:'full-snapshot',id:archive.id,pending,completeBase:Boolean(savedBaseSnapshot)};localStorage.setItem(storageKey+'.previous',JSON.stringify(old));
        drafts={scenes:{},layout:{}};histories=[];redos=[];archived=true;
      }
      if(isManager&&changedBase&&!PresenterEditorSession.held){drafts={scenes:{},layout:{}};report('Локальный черновик сохранен. Для сверки войдите в редактор после закрытия другой редактирующей вкладки.');}published=next;publicationApplied=true;savedBaseSnapshot=clone(next);await imageTools.hydrate(mergedDoc(),imageCache);if(archived){document.getElementById('editor-previous').hidden=false;persist();report('Загружена последняя публикация. Предыдущий черновик можно скачать в меню «Файл и сброс».');}reconcile();sendPreview();return true;
    }catch(error){report('Публикация не загрузилась. '+error.message+' Локальный черновик сохранен.');reconcile();return false;}
    finally{publicationReady=true;const entry=document.getElementById('editor-entry');if(entry)entry.disabled=!workspace.valid;PresenterPublication.finish(publicationApplied);}
  }
  if(isManager)window.PresenterMediaChapterEditor={enabled:()=>enabled,save:(target,text)=>{if(!enabled)throw Error('Войдите в редактор.');const media=imageTools.targets(stageEl).find(t=>t.id===target)?.node;if(media?.tagName!=='VIDEO')throw Error('Видео больше нет на слайде.');PresenterVideoChapters.parse(text,Number.isFinite(media.duration)?media.duration:Infinity);const value=record();value.fields['media-chapters-'+target]=text;change('scenes',currentKey,value);}};
  if(isManager)window.PresenterGraphEditor={
    enabled:()=>enabled,
    hasGraph:number=>Boolean(mergedDoc().layout[window.RouteGraphModel.key(number)]),
    save:(links,number=4)=>change('layout',window.RouteGraphModel.key(number),window.RouteGraphModel.validate(links,mergedDoc(),number)),
    create:(kind,number,after,options={})=>kind==='choice'?createChoice(number,after,Boolean(options.detached)):createSlide({stage:number,after,...options}),
    configure(id){window.PresenterSlideController.open(id);configureNeeds();},
    rename(id,title){
      title=String(title).trim();if(!title)throw Error('Введите название узла.');
      const key=(id.startsWith('N-')?'$node:':id.startsWith('C-')?'$slide:':'$label:')+id,value=clone(mergedDoc().scenes[key]||emptyRecord());value.fields.title=title.slice(0,120);change('scenes',key,value);
    },
    remove:removeAuthoredNode
  };
  if(isManager)PresenterEditorSession.acquire().then(()=>loadPublished()).catch(error=>{report(error.message);publicationReady=true;PresenterPublication.finish(false);}).finally(()=>{if(!enabled)PresenterEditorSession.close();});else loadPublished();
  reconcile();
  addEventListener('pagehide',()=>{if(isManager){readToken='';enabled=false;if(toolbar)toolbar.hidden=true;document.body.classList.remove('editor-on');PresenterEditorSession.close();}channel?.close();channel=undefined;channelSession=undefined;});
  addEventListener('pageshow',()=>{connectPreview();sendPreview();});
})();
