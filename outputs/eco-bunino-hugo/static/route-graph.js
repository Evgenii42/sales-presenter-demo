/* Manager-only authored transitions. JSON contains identifiers, never executable code. */
(() => {
  'use strict';
  const outlines=brandManagerContent.branchOutlines;
  const topics=[...outlines.T02,...outlines.T01];
  const ids=['U05',...topics.map(n=>n.scene),'U06','U07'];
  const allowed=new Set(ids);
  const defaults=[
    'U05|T02.1|auto','U05|T01.1|mt',
    ...outlines.T02.map((node,i)=>`${node.scene}|${outlines.T02[i+1]?.scene||'U06'}|any`),
    ...outlines.T01.map((node,i)=>`${node.scene}|${outlines.T01[i+1]?.scene||'U06'}|any`),
    'U06|U07|any'
  ];
  const parse=links=>links.map(s=>{const[from,to,mode]=s.split('|');return{from,to,mode};});
  function validate(input){
    if(!Array.isArray(input)||!input.length||input.length>80)throw Error('В схеме должно быть от 1 до 80 связей.');
    const links=[...new Set(input)];
    for(const link of links){
      if(typeof link!=='string'||link.split('|').length!==3)throw Error('Некорректная запись перехода.');
      const[from,to,mode]=link.split('|');
      if(!allowed.has(from)||!allowed.has(to)||!['any','auto','mt'].includes(mode))throw Error('В переходе неизвестный слайд или способ поездки.');
      if(from===to||to==='U05'||from==='U07')throw Error('Связь возвращает в начало или выходит из завершенного этапа.');
    }
    const edges=parse(links),visiting=new Set(),visited=new Set();
    function cycle(id){if(visiting.has(id))throw Error('Уберите цикл: история должна вести к следующему этапу.');if(visited.has(id))return;visiting.add(id);for(const edge of edges.filter(e=>e.from===id))cycle(edge.to);visiting.delete(id);visited.add(id);}
    cycle('U05');
    const used=new Set(edges.flatMap(e=>[e.from,e.to]));
    if([...used].some(id=>!visited.has(id)))throw Error('Есть слайд, до которого нельзя дойти от начала этапа.');
    for(const mode of ['auto','mt']){
      const reachable=new Set(),good=new Map();
      function walk(id){reachable.add(id);if(id==='U07')return true;if(good.has(id))return good.get(id);const next=edges.filter(e=>e.from===id&&(e.mode==='any'||e.mode===mode));let valid=next.length>0;for(const e of next)if(!walk(e.to))valid=false;good.set(id,valid);return valid;}
      if(!walk('U05'))throw Error(`Для ${mode==='auto'?'автомобиля':'общественного транспорта'} есть тупик. Добавьте путь к этапу «Инфраструктура».`);
    }
    return links;
  }
  window.RouteGraphModel={defaults:()=>[...defaults],validate,ids:()=>[...ids]};
  window.createRouteGraph=context=>{
    let links=[...defaults],doc={scenes:{},layout:{}},signature=JSON.stringify(links);
    const title=id=>{
      for(const[key,record]of Object.entries(doc.scenes||{})){
        try{const p=JSON.parse(key);if(p[0]===demoProject&&p[1]===id&&p[2]==='brand'&&(!p[4])&&Object.hasOwn(record.fields||{},'title'))return record.fields.title||'Без названия';}catch(_){}
      }
      return topics.find(n=>n.scene===id)?.title||brandContent.scenes[id]?.title||id;
    };
    const edges=()=>parse(links);
    const mode=()=>context.mode()==='auto'?'auto':context.mode()?'mt':'';
    const targets=id=>edges().filter(e=>e.from===id&&(e.mode==='any'||e.mode===mode())).map(e=>e.to);
    const next=id=>{if(id==='U05'&&!mode())return;const found=targets(id);return found.length===1?found[0]:undefined;};
    function openNode(id){
      const start=edges().find(e=>e.from==='U05'&&e.to===id&&e.mode!=='any');
      if(start)context.selectMode(start.mode);
      context.navigate(id);
    }
    function render(){
      const outline=document.getElementById('stage-outline'),active=context.active();
      outline.classList.toggle('route-graph-open',active);
      if(!active)return;
      const nav=outline.querySelector('nav');nav.replaceChildren();
      const head=document.createElement('div');head.className='route-graph-heading';
      const hint=document.createElement('p');hint.textContent='Выберите тему на схеме. Стрелки показывают следующий шаг.';head.append(hint);
      if(window.PresenterGraphEditor?.enabled()){
        const edit=document.createElement('button');edit.type='button';edit.className='secondary';edit.textContent='Изменить переходы';edit.id='edit-route-graph';edit.onclick=editGraph;head.append(edit);
      }
      nav.append(head);
      const data=edges(),used=new Set(data.flatMap(e=>[e.from,e.to])),levels=new Map([['U05',0]]);
      for(let i=0;i<ids.length;i++)for(const e of data)if(levels.has(e.from))levels.set(e.to,Math.max(levels.get(e.to)||0,levels.get(e.from)+1));
      const columns=[];for(const id of ids.filter(id=>used.has(id))){const level=levels.get(id)||0;(columns[level]||=[]).push(id);}
      const height=Math.max(340,...columns.map(col=>(col?.length||0)*94+30)),width=Math.max(860,columns.length*220);
      const scroll=document.createElement('div');scroll.className='route-graph-scroll';scroll.tabIndex=0;scroll.setAttribute('aria-label','Схема переходов четвертого этапа');
      const canvas=document.createElement('div');canvas.className='route-graph-canvas';canvas.style.width=width+'px';canvas.style.height=height+'px';scroll.append(canvas);nav.append(scroll);
      const coordinates=new Map();columns.forEach((col,x)=>col.forEach((id,y)=>coordinates.set(id,{x:x*220+12,y:(height-col.length*94)/2+y*94})));
      const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.setAttribute('aria-hidden','true');svg.innerHTML='<defs><marker id="route-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#83a8d5"/></marker></defs>';
      for(const e of data){const a=coordinates.get(e.from),b=coordinates.get(e.to),path=document.createElementNS(ns,'path');path.setAttribute('d',`M${a.x+180} ${a.y+34}C${a.x+204} ${a.y+34},${b.x-24} ${b.y+34},${b.x} ${b.y+34}`);path.setAttribute('marker-end','url(#route-arrow)');path.setAttribute('data-route-edge',`${e.from}|${e.to}|${e.mode}`);svg.append(path);}canvas.append(svg);
      for(const[id,point]of coordinates){
        const button=document.createElement('button');button.type='button';button.className='route-graph-node';button.dataset.stageScene=id;button.style.left=point.x+'px';button.style.top=point.y+'px';button.setAttribute('aria-current',id===context.scene()?'step':'false');
        const label=document.createElement('b');label.textContent=id==='U07'?'Далее: инфраструктура':title(id);button.append(label);
        const kinds=[...new Set(data.filter(e=>e.to===id&&e.mode!=='any').map(e=>e.mode))];if(kinds.length){const tag=document.createElement('small');tag.textContent=kinds.map(v=>v==='auto'?'Автомобиль':'Общественный транспорт').join(' · ');button.append(tag);}
        button.onclick=()=>openNode(id);canvas.append(button);
      }
    }
    function editGraph(){
      if(!window.PresenterGraphEditor?.enabled())return;
      let draft=[...links];const dialog=document.createElement('dialog');dialog.className='editor-dialog route-graph-dialog';
      const heading=document.createElement('h2');heading.textContent='Переходы четвертого этапа';dialog.append(heading);
      const help=document.createElement('p');help.textContent='Изменения сразу управляют показом. Для остальных менеджеров нажмите «Опубликовать» после сохранения схемы.';dialog.append(help);
      const form=document.createElement('div');form.className='route-link-form';
      function chooser(label,options){const node=document.createElement('label');node.textContent=label;const select=document.createElement('select');select.setAttribute('aria-label',label);options.forEach(([id,text])=>select.append(new Option(text,id)));node.append(select);form.append(node);return select;}
      const from=chooser('Откуда',ids.filter(id=>id!=='U07').map(id=>[id,title(id)])),to=chooser('Куда',ids.filter(id=>id!=='U05').map(id=>[id,title(id)])),condition=chooser('Когда', [['any','Любой способ'],['auto','На машине'],['mt','Общественный транспорт / пешком']]);to.value='U06';
      const add=document.createElement('button');add.type='button';add.textContent='Добавить связь';form.append(add);dialog.append(form);
      const list=document.createElement('div');list.className='route-link-list';dialog.append(list);const status=document.createElement('p');status.setAttribute('role','status');dialog.append(status);
      function draw(){status.textContent='';list.replaceChildren();draft.forEach((line,i)=>{const[a,b,c]=line.split('|'),row=document.createElement('div'),text=document.createElement('span');row.dataset.routeLink=line;text.textContent=`${title(a)} → ${title(b)} · ${c==='auto'?'авто':c==='mt'?'общественный транспорт':'всегда'}`;row.append(text);const remove=document.createElement('button');remove.type='button';remove.textContent='Удалить';remove.setAttribute('aria-label',`Удалить связь ${i+1}`);remove.onclick=()=>{draft.splice(i,1);draw();};row.append(remove);list.append(row);});}
      add.onclick=()=>{const line=[from.value,to.value,condition.value].join('|');if(!draft.includes(line))draft.push(line);draw();};draw();
      const actions=document.createElement('div');actions.className='dialog-actions';
      for(const[label,fn]of [['Сбросить к исходной схеме',()=>{draft=[...defaults];draw();}],['Отмена',()=>dialog.close()],['Сохранить схему',()=>{try{window.PresenterGraphEditor.save(validate(draft));dialog.close();}catch(e){status.textContent=e.message;}}]]){const button=document.createElement('button');button.type='button';button.textContent=label;button.onclick=fn;actions.append(button);}dialog.append(actions);
      dialog.addEventListener('close',()=>dialog.remove());document.body.append(dialog);dialog.showModal();
    }
    const api={next,targets,render,edit:editGraph,
      apply(value){doc=value;let nextLinks;try{nextLinks=validate(doc.layout?.['route-links']||defaults);}catch(_){return;}const nextSignature=JSON.stringify(nextLinks);if(nextSignature!==signature){links=nextLinks;signature=nextSignature;context.changed();}else render();},
      choose(){document.getElementById('scene-menu').open=true;render();document.querySelector('.route-graph-node[aria-current=step]')?.focus();}
    };
    const observer=new MutationObserver(()=>render());observer.observe(document.body,{attributes:true,attributeFilter:['class']});
    api.close=()=>{observer.disconnect();document.querySelectorAll('.route-graph-dialog').forEach(node=>node.remove());};
    return api;
  };
})();
