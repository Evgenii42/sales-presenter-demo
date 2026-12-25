/* Temporary presentation marks. Exact workspace/local-demo gate; no authored drawing writes. */
((root)=>{
 'use strict';
 const MAX_SHAPES=40,MAX_POINTS=1200,STROKE_POINTS=400,HISTORY=20;
 const pointerTypes=[['arrow','Стрелка'],['ring','Кольцо'],['dot','Точка'],['crosshair','Перекрестие'],['hidden','Скрыт']];
 const types=pointerTypes.map(([id])=>id),tools=['cursor','pen','circle','rect'];
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),round=n=>Math.round(n*10000)/10000;
 const color=v=>typeof v==='string'&&/^#[a-f\d]{6}$/i.test(v);
 const prefs=f=>({type:types.includes(f?.['presenter-pointer-type'])?f['presenter-pointer-type']:'ring',color:color(f?.['presenter-pointer-color'])?f['presenter-pointer-color']:'#007bfc',size:clamp(Number(f?.['presenter-pointer-size'])||16,8,48)});
 const scope=s=>JSON.stringify([s.scene,s.project||'',s.living||'',s.accent||0,s.edition||'']);
 function validShape(s){
  return s&&['pen','circle','rect'].includes(s.kind)&&color(s.color)&&Number.isFinite(s.width)&&s.width>=1&&s.width<=12&&Array.isArray(s.points)&&s.points.length>0&&s.points.length<=STROKE_POINTS&&s.points.every(p=>Array.isArray(p)&&p.length===2&&p.every(n=>Number.isFinite(n)&&n>=0&&n<=1))&&(s.kind==='pen'||s.points.length===2);
 }
 function validPacket(p,s){
  return p?.version===1&&p.scope===scope(s)&&typeof p.epoch==='string'&&p.epoch.length<=64&&Number.isSafeInteger(p.seq)&&p.seq>=0&&typeof p.frame==='string'&&p.frame.length<=4096&&Array.isArray(p.shapes)&&p.shapes.length<=MAX_SHAPES&&p.shapes.every(validShape)&&p.shapes.reduce((n,x)=>n+x.points.length,0)<=MAX_POINTS&&typeof p.drawing==='boolean'&&types.includes(p.pointer?.type)&&color(p.pointer?.color)&&Number.isFinite(p.pointer?.size)&&p.pointer.size>=8&&p.pointer.size<=48;
 }
 function history(){
  let value=[],undo=[],redo=[];
  return {get value(){return value},get canUndo(){return undo.length>0},get canRedo(){return redo.length>0},
   set(next){undo.push(value);if(undo.length>HISTORY)undo.shift();value=next;redo=[]},
   undo(){if(!undo.length)return false;redo.push(value);value=undo.pop();return true},
   redo(){if(!redo.length)return false;undo.push(value);value=redo.pop();return true},
   reset(){value=[];undo=[];redo=[]}
  };
 }
 if(typeof module==='object'&&module.exports)module.exports={validPacket,validShape,prefs,history,scope,MAX_SHAPES,MAX_POINTS,STROKE_POINTS};
 if(!root.document)return;
 const enabled=()=>['final','evgeniiz'].includes(root.PresenterWorkspace?.id)&&!root.presenterConfig;
 const svgNS='http://www.w3.org/2000/svg';
 const node=(name,attrs={},text)=>{const n=document.createElement(name);for(const[k,v]of Object.entries(attrs))n.setAttribute(k,String(v));if(text!==undefined)n.textContent=text;return n};
 const svg=(name,attrs)=>{const n=document.createElementNS(svgNS,name);for(const[k,v]of Object.entries(attrs))n.setAttribute(k,String(v));return n};
 const host=stage=>stage.querySelector('.presentation-canvas')||stage.querySelector('[data-scene]');
 let settings=prefs({}),manager,client={frame:'',packet:null,state:null,host:null,seq:-1,epoch:''};
 function decorate(stage,p,hide){
  const el=stage.querySelector('.pointer');if(!el)return;
  el.dataset.livePointer=hide?'hidden':p.type;el.style.setProperty('--live-pointer-color',p.color);el.style.setProperty('--live-pointer-size',p.size+'px');
 }
 function paint(stage,shapes){
  const target=host(stage);if(!target)return;target.classList.add('live-ink-host');
  let layer=target.querySelector(':scope > .live-ink-layer');
  if(!layer){layer=svg('svg',{class:'live-ink-layer',viewBox:'0 0 1000 1000',preserveAspectRatio:'none','aria-hidden':'true'});target.append(layer)}
  const nodes=shapes.map(s=>{
   const common={fill:'none',stroke:s.color,'stroke-width':s.width,'stroke-linecap':'round','stroke-linejoin':'round','vector-effect':'non-scaling-stroke'};
   const [a,b]=s.points;
   if(s.kind==='pen')return svg('path',{...common,d:s.points.length===1?`M${a[0]*1000} ${a[1]*1000}l.1 .1`:s.points.map((p,i)=>(i?'L':'M')+p[0]*1000+' '+p[1]*1000).join(' ')});
   if(s.kind==='circle')return svg('ellipse',{...common,cx:(a[0]+b[0])*500,cy:(a[1]+b[1])*500,rx:Math.abs(b[0]-a[0])*500,ry:Math.abs(b[1]-a[1])*500});
   return svg('rect',{...common,x:Math.min(a[0],b[0])*1000,y:Math.min(a[1],b[1])*1000,width:Math.abs(b[0]-a[0])*1000,height:Math.abs(b[1]-a[1])*1000});
  });
  layer.replaceChildren(...nodes);
 }
 function renderClient(force=false){
  const p=client.packet,stage=document.getElementById('stage');if(!p||!stage)return;
  decorate(stage,p.pointer,p.drawing);
  const target=host(stage);
  if(client.frame&&p.frame!==client.frame){target?.querySelector(':scope > .live-ink-layer')?.remove();return;}
  if(!force&&client.host===target&&client.seq===p.seq&&client.epoch===p.epoch)return;
  paint(stage,p.shapes);client.host=target;client.seq=p.seq;client.epoch=p.epoch;
 }
 function configure(fields,save){
  if(!enabled())return;
  const p=prefs(fields),dialog=node('dialog',{class:'live-pointer-dialog','aria-labelledby':'live-pointer-title'});if(manager){p.type=manager.pointerType();p.size=manager.pointerSize()}
  dialog.append(node('h2',{id:'live-pointer-title'},'Указатель на экране клиента'));
  const form=node('form'),type=node('select',{'aria-label':'Тип указателя клиента'});
  for(const[v,t]of pointerTypes)type.append(new Option(t,v));type.value=p.type;
  const picker=node('input',{type:'color',value:p.color,'aria-label':'Цвет указателя клиента'}),size=node('input',{type:'range',min:8,max:48,step:1,value:p.size,'aria-label':'Размер указателя клиента'}),preview=node('span',{class:'live-pointer-sample pointer','aria-hidden':'true'});
  for(const[label,input]of [['Тип',type],['Цвет',picker],['Размер',size]]){const wrap=node('label',{},label);wrap.append(input);form.append(wrap)}
  const update=()=>{preview.dataset.livePointer=type.value;preview.style.setProperty('--live-pointer-color',picker.value);preview.style.setProperty('--live-pointer-size',size.value+'px')};
  for(const input of[type,picker,size])input.addEventListener('input',update);update();form.append(preview);
  form.append(node('p',{},'Настройка сохраняется с этой версией презентации. Рисунки во время показа остаются временными.'));
  const actions=node('div',{class:'live-pointer-actions'}),cancel=node('button',{type:'button',class:'secondary'},'Отмена'),submit=node('button',{type:'submit'},'Сохранить');
  cancel.onclick=()=>dialog.close();actions.append(cancel,submit);form.append(actions);dialog.append(form);document.body.append(dialog);
  form.onsubmit=e=>{e.preventDefault();save({'presenter-pointer-type':type.value,'presenter-pointer-color':picker.value,'presenter-pointer-size':size.value});manager?.settings();dialog.close()};
  dialog.addEventListener('close',()=>dialog.remove(),{once:true});dialog.showModal();
 }
 function createManager(stage,notify){
  if(!enabled())return null;
  let closed=false,tool='cursor',draft=null,pointerId=null,frame='',currentScope='',seq=0,timer=null,lastHost=null,suppressClick=false,liveType=null,liveSize=null;
  const epoch=crypto.randomUUID(),model=history(),abort=new AbortController(),signal=abort.signal;
  const toolbar=node('details',{class:'live-ink-tools',id:'live-ink-tools'}),summary=node('summary',{},'Курсор и отметки на слайде'),body=node('div',{class:'live-ink-controls'});
  const status=node('span',{class:'live-ink-status',role:'status'}),buttons=new Map();
  toolbar.append(summary,body);stage.before(toolbar);
  const changed=()=>{seq++;render();if(timer===null)timer=setTimeout(()=>{timer=null;if(!closed)notify()},40)};
  const choose=value=>{cancelDraft();tool=value;render();changed()};
  const pointerType=node('select',{'aria-label':'Вид указателя клиента',title:'Вид указателя в текущем показе. Сохранить для версии можно в редакторе.'}),pointerLabel=node('label',{},'Указатель');
  for(const[value,label]of pointerTypes)pointerType.append(new Option(label,value));pointerLabel.append(pointerType);body.append(pointerLabel);
  pointerType.onchange=()=>{if(!types.includes(pointerType.value))return;liveType=pointerType.value;choose('cursor')};
  const pointerSize=node('input',{id:'live-pointer-size',type:'range',min:8,max:48,step:1,value:settings.size,'aria-label':'Размер указателя в показе'}),sizeOutput=node('output',{for:'live-pointer-size'}),sizeLabel=node('label',{},'Размер');
  sizeLabel.append(pointerSize,sizeOutput);body.append(sizeLabel);
  pointerSize.oninput=()=>{liveSize=clamp(Number(pointerSize.value)||16,8,48);choose('cursor')};
  for(const[value,label]of [['cursor','Курсор'],['pen','Карандаш'],['circle','Круг'],['rect','Прямоугольник']]){
   const b=node('button',{type:'button','data-ink-tool':value,'aria-pressed':value===tool},label);b.onclick=()=>choose(value);buttons.set(value,b);body.append(b);
  }
  const picker=node('input',{type:'color',value:'#007bfc','aria-label':'Цвет линии'}),width=node('select',{'aria-label':'Толщина линии показа'});
  for(const w of[2,4,6,10])width.append(new Option(w+' px',String(w)));width.value='4';
  for(const[label,input]of [['Цвет',picker],['Линия',width]]){const wrap=node('label',{},label);wrap.append(input);body.append(wrap)}
  const back=node('button',{type:'button','aria-label':'Отменить рисунок'},'Отменить'),forward=node('button',{type:'button','aria-label':'Повторить рисунок'},'Повторить'),clear=node('button',{type:'button',id:'live-ink-clear'},'Очистить все');
  const restore=redo=>{cancelDraft();if(model[redo?'redo':'undo']())changed()};back.onclick=()=>restore(false);forward.onclick=()=>restore(true);clear.onclick=()=>{cancelDraft();if(model.value.length){model.set([]);changed()}};
  body.append(back,forward,clear,status,node('p',{class:'live-ink-help'},'Временные отметки до смены слайда или входа в редактор.'));
  toolbar.addEventListener('toggle',()=>{if(!toolbar.open&&tool!=='cursor')choose('cursor')},{signal});
  function shapes(){return draft?[...model.value,draft.shape]:model.value}
  function render(){
   if(closed)return;paint(stage,shapes());lastHost=host(stage);
   stage.classList.toggle('live-ink-drawing',tool!=='cursor');
   for(const[value,b]of buttons)b.setAttribute('aria-pressed',String(value===tool));
   pointerType.value=liveType||settings.type;
   pointerSize.value=liveSize||settings.size;sizeOutput.value=(liveSize||settings.size)+' px';
   back.disabled=!model.canUndo;forward.disabled=!model.canRedo;clear.disabled=!model.value.length;
   const editing=document.body.classList.contains('editor-on');toolbar.hidden=editing||!host(stage);
  }
  function cancelDraft(){if(!draft)return;const id=pointerId;draft=null;pointerId=null;if(id!==null&&stage.hasPointerCapture(id))stage.releasePointerCapture(id);changed()}
  function reset(){cancelDraft();model.reset();status.textContent='';changed()}
  function point(e,rect){return[round(clamp((e.clientX-rect.left)/rect.width,0,1)),round(clamp((e.clientY-rect.top)/rect.height,0,1))]}
  function available(){return tool!=='cursor'&&!document.body.classList.contains('editor-on')&&host(stage)&&!document.getElementById('catalog-live')?.matches(':not([hidden])')}
  stage.addEventListener('pointerdown',e=>{
   if(!available()){suppressClick=false;return}if(e.button!==0||!e.isPrimary||draft)return;const target=host(stage);if(!target.contains(e.target))return;
   suppressClick=true;
   e.preventDefault();e.stopImmediatePropagation();
   if(model.value.length>=MAX_SHAPES||model.value.reduce((n,s)=>n+s.points.length,0)>=MAX_POINTS-2){status.textContent='Лимит отметок на слайде. Очистите их или отмените рисунок.';return;}
   const rect=target.getBoundingClientRect(),p=point(e,rect);draft={shape:{kind:tool,color:picker.value,width:Number(width.value),points:tool==='pen'?[p]:[p,p]},start:p,rect};pointerId=e.pointerId;stage.setPointerCapture(pointerId);changed();
  },{signal,capture:true});
  stage.addEventListener('pointermove',e=>{
   if(!draft||e.pointerId!==pointerId)return;e.preventDefault();e.stopImmediatePropagation();const p=point(e,draft.rect),s=draft.shape;
   if(s.kind==='pen'){
    const last=s.points.at(-1),distance=Math.hypot((p[0]-last[0])*draft.rect.width,(p[1]-last[1])*draft.rect.height);
    if(distance<2)return;
    if(s.points.length>=STROKE_POINTS||model.value.reduce((n,x)=>n+x.points.length,0)+s.points.length>=MAX_POINTS){status.textContent='Достигнут лимит линии. Отпустите кнопку.';return;}
    s.points.push(p);
   }else if(s.kind==='rect')s.points=[draft.start,p];
   else{
    const a=draft.start,cx=(a[0]+p[0])/2,cy=(a[1]+p[1])/2,r=Math.min(Math.abs(p[0]-a[0])*draft.rect.width,Math.abs(p[1]-a[1])*draft.rect.height)/2;
    s.points=[[round(cx-r/draft.rect.width),round(cy-r/draft.rect.height)],[round(cx+r/draft.rect.width),round(cy+r/draft.rect.height)]];
   }
   changed();
  },{signal,capture:true});
  stage.addEventListener('pointerup',e=>{
   if(suppressClick)setTimeout(()=>{suppressClick=false},0);
   if(!draft||e.pointerId!==pointerId)return;e.preventDefault();e.stopImmediatePropagation();const s=draft.shape;draft=null;pointerId=null;if(stage.hasPointerCapture(e.pointerId))stage.releasePointerCapture(e.pointerId);
   if(s.kind==='pen'||Math.hypot(s.points[1][0]-s.points[0][0],s.points[1][1]-s.points[0][1])>.002)model.set([...model.value,s]);changed();
  },{signal,capture:true});
  for(const name of['pointercancel','lostpointercapture'])stage.addEventListener(name,()=>cancelDraft(),{signal});
  stage.addEventListener('click',e=>{if(suppressClick||(available()&&host(stage)?.contains(e.target))){e.preventDefault();e.stopImmediatePropagation();suppressClick=false}},{signal,capture:true});
  root.addEventListener('blur',cancelDraft,{signal});root.addEventListener('pagehide',cancelDraft,{signal});
  document.addEventListener('keydown',e=>{
   if(document.body.classList.contains('editor-on')||e.target.closest?.('input,textarea,select,[contenteditable=true]'))return;
   if(e.key==='Escape'){choose('cursor');return}
   if(toolbar.open&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'){e.preventDefault();restore(e.shiftKey)}
   if(toolbar.open&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='y'){e.preventDefault();restore(true)}
  },{signal});
  let wasEditing=document.body.classList.contains('editor-on');
  const observer=new MutationObserver(()=>{const editing=document.body.classList.contains('editor-on');if(editing&&!wasEditing){choose('cursor');reset()}wasEditing=editing;render()});observer.observe(document.body,{attributes:true,attributeFilter:['class']});
  const api={
   snapshot(state){const next=scope(state);if(next!==currentScope){currentScope=next;reset()}else if(lastHost!==host(stage))render();return{version:1,scope:currentScope,epoch,seq,frame,shapes:shapes(),pointer:{...settings,type:liveType||settings.type,size:liveSize||settings.size},drawing:tool!=='cursor'}},
   frame(key){if(frame!==key){frame=key;reset()}else if(lastHost!==host(stage))render()},
   pointerType(){return liveType||settings.type},
   pointerSize(){return liveSize||settings.size},
   settings(){liveType=null;liveSize=null;changed()},
   close(){closed=true;cancelDraft();abort.abort();observer.disconnect();clearTimeout(timer);toolbar.remove();stage.classList.remove('live-ink-drawing');stage.querySelectorAll('.live-ink-layer').forEach(n=>n.remove());if(manager===api)manager=null}
  };
  manager=api;render();return api;
 }
 root.PresenterLiveInk={enabled,configure,createManager,
  settings(fields){if(!enabled())return;const next=prefs(fields);if(JSON.stringify(next)!==JSON.stringify(settings)){settings=next;manager?.settings()}},
  receive(packet,state){if(!enabled()||!validPacket(packet,state))return false;if(client.packet?.epoch===packet.epoch&&packet.seq<client.packet.seq)return false;client.packet=packet;client.state=state;renderClient();return true}
 };
 document.addEventListener('presenter:media-policy',e=>{if(!enabled())return;const key=String(e.detail?.key||'');if(document.body.dataset.role==='manager')manager?.frame(key);else{client.frame=key;renderClient(true)}});
})(globalThis);
