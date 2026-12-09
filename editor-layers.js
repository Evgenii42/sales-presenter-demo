/* One shared stack for HTML captions and SVG drawings in both windows. */
(() => {
  'use strict';
  const prefix='overlay-layer-';
  const rank=(record,key)=>Number(record.fields?.[prefix+key])||(key.startsWith('object:')?20:30);
  function move(record,key,front,keys){
    const value=structuredClone(record),active=[...new Set(keys)];if(!active.includes(key))throw Error('Выберите рисунок или плашку.');
    let layers=Object.fromEntries(active.map(id=>[id,rank(value,id)])),values=Object.values(layers);value.fields||={};
    if(Math.min(...values)<=1||Math.max(...values)>=9999){active.sort((a,b)=>layers[a]-layers[b]).forEach((id,index)=>{layers[id]=10+index*10;value.fields[prefix+id]=String(layers[id]);});values=Object.values(layers);}
    value.fields[prefix+key]=String(front?Math.max(...values)+1:Math.min(...values)-1);return value;
  }
  function split(canvas,groups,value){
    for(const node of canvas.parentElement.querySelectorAll(':scope>.annotation-object-layer'))node.remove();
    canvas.classList.add('annotation-hit-surface');canvas.setAttribute('aria-hidden','true');
    for(const group of groups){
      const wrapper=document.createElementNS(canvas.namespaceURI,'svg');
      for(const[name,content]of Object.entries({class:'annotation-layer annotation-object-layer',viewBox:'0 0 1000 1000',preserveAspectRatio:'none','data-layer-object':group.dataset.object,'aria-label':'Рисунок на слайде'}))wrapper.setAttribute(name,content);
      for(const prop of ['left','top','width','height'])wrapper.style[prop]=canvas.style[prop];
      wrapper.style.zIndex=rank(value,'object:'+group.dataset.object);wrapper.append(group);canvas.parentElement.append(wrapper);
    }
  }
  function captions(placements,value){
    for(const[key,{node}]of placements){node.style.zIndex=rank(value,key);if(!value.positions?.[key]&&(node.matches('.frame-note')||getComputedStyle(node).position==='static'))Object.assign(node.style,{position:'relative',left:'0px',top:'0px',right:'auto',bottom:'auto'});}
  }
  window.PresenterLayers={rank,move,split,captions};
})();
