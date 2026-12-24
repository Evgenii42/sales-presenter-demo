/* Manager-only authored transitions. JSON contains identifiers, never executable code. */
(() => {
  'use strict';
  const originalNavigation=JSON.parse(JSON.stringify(brandManagerContent.navigation));
  const words=['one','two','three','four','five','six','seven','eight','nine','ten'];
  const graphKey=n=>n===4?'route-links':'story-links-'+words[n-1];
  function definition(doc={},number=4){
    const hidden=new Set(doc.layout?.['hidden-slides']||[]),defs=Object.entries(doc.scenes||{});
    const mainFor=n=>{const stage=originalNavigation.find(s=>s.number===n);if(!stage)return[];const main=stage.scenes.filter(id=>!hidden.has(id));for(const[key,value]of defs.filter(([k,v])=>k.startsWith('$slide:')&&Number(v.fields.stage)===n)){const id=key.slice(7);if(hidden.has(id)||value.fields.detached==='yes')continue;if(value.fields.position==='first')main.unshift(id);else{const i=main.indexOf(value.fields.after);main.splice(i>=0?i+1:main.length,0,id);}}return main;};
    const main=mainFor(number),root=main[0],exit=number===10?'U20':mainFor(number+1)[0]||'U20';
    const topics=[];for(const[gate,branches]of Object.entries(managerStory.gates))if(main.includes(gate))for(const branch of branches)for(const id of branch.scenes)topics.push({scene:id,title:brandManagerContent.branchOutlines[branch.id]?.find(n=>n.scene===id)?.title||brandContent.scenes[id]?.title||id,gate});
    const choiceNodes=defs.filter(([key,value])=>key.startsWith('$node:')&&Number(value.fields.stage)===number&&!hidden.has(key.slice(6))).map(([key,value])=>({id:key.slice(6),title:value.fields.title||'Развилка',after:value.fields.after,detached:value.fields.detached==='yes'}));
    const addedIds=defs.filter(([key,value])=>key.startsWith('$slide:')&&Number(value.fields.stage)===number&&!hidden.has(key.slice(7))).map(([key])=>key.slice(7));
    const experience=number===5?brandContent.infrastructure:brandContent.experiences?.[number];
    const legacy=experience?experience.legacyBranches.flatMap(b=>Array.from({length:brandContent.branchLengths[b]||0},(_,i)=>b+'.'+(i+1))):[];
    const ids=[...new Set([...legacy,...main,...addedIds,...topics.map(n=>n.scene),...choiceNodes.map(n=>n.id),exit])];
    let links=[];
    if(number===4){const o=brandManagerContent.branchOutlines;links=['U05|T02.1|auto','U05|T01.1|mt',...o.T02.map((n,i)=>`${n.scene}|${o.T02[i+1]?.scene||'U06'}|any`),...o.T01.map((n,i)=>`${n.scene}|${o.T01[i+1]?.scene||'U06'}|any`),`U06|${exit}|any`];}
    else if(experience?.choices.length){const infra=experience;links=[...infra.choices.map(choice=>`${root}|${choice.first}|answer${choice.index}`),...infra.choices.flatMap(choice=>brandManagerContent.branchOutlines[choice.branch].map((n,i,list)=>`${n.scene}|${list[i+1]?.scene||infra.merge}|any`)),`${infra.merge}|${exit}|any`];}
    else{
      links=main.map((id,i)=>`${id}|${main[i+1]||exit}|any`);
      for(const[gate,branches]of Object.entries(managerStory.gates))if(main.includes(gate))for(const branch of branches){links.push(`${gate}|${branch.scenes[0]}|detail`);branch.scenes.forEach((id,i)=>links.push(`${id}|${branch.scenes[i+1]||main[main.indexOf(gate)+1]||exit}|any`));}
    }
    const additions=defs.filter(([key,value])=>key.startsWith('$slide:')&&Number(value.fields.stage)===number).map(([key,value])=>({id:key.slice(7),after:value.fields.after}));
    if(number===4||experience?.choices.length)for(const n of additions.filter(n=>doc.scenes['$slide:'+n.id]?.fields.detached!=='yes'))links=insert(links,n.id,n.after||root,exit);
    for(const n of choiceNodes.filter(n=>!n.detached))links=insert(links,n.id,n.after||root,exit);
    for(const[id,record]of defs.filter(([key])=>key.startsWith('$slide:')||key.startsWith('$screen:')).map(([key,value])=>[key.split(':')[1],value]))if(ids.includes(id)&&record.fields.needsMode==='question')for(let i=1;i<=20;i++)if(record.fields['choice-'+i]?.trim()&&record.fields['next-'+i])links.push(`${id}|${record.fields['next-'+i]}|answer${i}`);
    return{number,root,exit,ids,topics,choiceNodes,links:[...new Set(links)]};
  }
  function insert(links,id,after,exit){if(after===exit){const incoming=links.filter(line=>line.split('|')[1]===exit);if(incoming.length)return[...links.filter(line=>!incoming.includes(line)),...incoming.map(line=>{const[from,,condition]=line.split('|');return`${from}|${id}|${condition}`;}),`${id}|${exit}|any`];}if(!links.some(line=>line.split('|')[0]===after||line.split('|')[1]===after))after=links[0]?.split('|')[0]||after;const outgoing=links.filter(line=>line.startsWith(after+'|')&&line.endsWith('|any'));if(outgoing.length===1){const target=outgoing[0].split('|')[1];return[...links.filter(line=>line!==outgoing[0]),`${after}|${id}|any`,`${id}|${target}|any`];}return[...links,`${after}|${id}|detail`,`${id}|${exit}|any`];}
  const parse=links=>links.map(s=>{const[from,to,mode]=s.split('|');return{from,to,mode};});
  function validate(input,doc={},number=4){
    const {ids,root,exit}=definition(doc,number),allowed=new Set(ids);
    if(!Array.isArray(input)||!input.length||input.length>80)throw Error('В схеме должно быть от 1 до 80 связей.');
    const links=[...new Set(input)];
    for(const link of links){
      if(typeof link!=='string'||link.split('|').length!==3)throw Error('Некорректная запись перехода.');
      const[from,to,mode]=link.split('|');
      if(!allowed.has(from)||!allowed.has(to)||!['any','auto','mt','pd','detail'].includes(mode)&&!/^answer([1-9]|1[0-9]|20)$/.test(mode))throw Error('В переходе неизвестный слайд или способ поездки.');
      if(from===to||to===root||from===exit)throw Error('Связь возвращает в начало или выходит из завершенного этапа.');
    }
    const edges=parse(links),visiting=new Set(),visited=new Set();
    function cycle(id){if(visiting.has(id))throw Error('Уберите цикл: история должна вести к следующему этапу.');if(visited.has(id))return;visiting.add(id);for(const edge of edges.filter(e=>e.from===id))cycle(edge.to);visiting.delete(id);visited.add(id);}
    cycle(root);
    const used=new Set(edges.flatMap(e=>[e.from,e.to]));
    if([...used].some(id=>!visited.has(id)))throw Error('Есть слайд, до которого нельзя дойти от начала этапа.');
    for(const mode of ['auto','mt','all']){
      const reachable=new Set(),good=new Map();
      function walk(id){reachable.add(id);if(id===exit)return true;if(good.has(id))return good.get(id);const next=edges.filter(e=>e.from===id&&(mode==='all'||e.mode==='any'||e.mode===mode||e.mode==='detail'||e.mode.startsWith('answer')));let valid=next.length>0;for(const e of next)if(!walk(e.to))valid=false;good.set(id,valid);return valid;}
      if(!walk(root))throw Error(`Для ${mode==='auto'?'автомобиля':'общественного транспорта'} есть тупик. Добавьте путь к следующему этапу.`);
    }
    return links;
  }
  window.RouteGraphModel={defaults:(doc,n)=>definition(doc,n).links,validate,ids:(doc,n)=>definition(doc,n).ids,key:graphKey,definition,insert,stageFromKey:key=>key==='route-links'?4:words.indexOf(key.replace('story-links-',''))+1};
  window.createRouteGraph=context=>{
    let doc={scenes:{},layout:{}},links=definition(doc,4).links,signature='',selectedChoice='',linkStage=4;const selectedBranches=new Map();
    const number=()=>context.stage?.()||4,model=()=>definition(doc,number()),ids=()=>model().ids;
    const title=id=>{
      if(doc.scenes?.['$label:'+id]?.fields.title)return doc.scenes['$label:'+id].fields.title;
      for(const[key,record]of Object.entries(doc.scenes||{})){
        try{const p=JSON.parse(key);if(p[0]===demoProject&&p[1]===id&&p[2]==='brand'&&(!p[4])&&Object.hasOwn(record.fields||{},'title'))return record.fields.title||'Без названия';}catch(_){}
      }
      if(skipped(id))return 'Переходы после удаленного слайда';
      return model().choiceNodes.find(n=>n.id===id)?.title||model().topics.find(n=>n.scene===id)?.title||doc.scenes?.['$slide:'+id]?.fields.title||brandContent.scenes[id]?.title||id;
    };
    function ensureStage(){if(linkStage!==number()){links=validate(doc.layout?.[graphKey(number())]||definition(doc,number()).links,doc,number());linkStage=number();signature=JSON.stringify([number(),links,doc.layout?.['skipped-slides']]);selectedChoice='';}}
    function conditionLabel(value,from){
      if(value==='any')return'Всегда';if(value==='auto')return'Автомобиль';if(value==='mt')return'Общественный транспорт';if(value==='pd')return'Пешком';if(value==='detail')return'По выбору менеджера';
      const n=value.replace('answer',''),fields=doc.scenes?.[(from?.startsWith('C-')?'$slide:':'$screen:')+from]?.fields||{},source=from==='U07'?brandContent.infrastructure:sourceStoryExperience(from),label=fields['choice-'+n]||(source?.entry===from?source.choices.find(c=>c.index===Number(n))?.title:'');return'Ответ '+n+(label?' · '+label:'');
    }
    const edges=()=>{ensureStage();return parse(links);};
    const mode=()=>context.mode()||'';
    const selectedTarget=id=>{if(context.hasMultiple?.(id))return;const selected=selectedBranches.get(id);return selected&&selected.mode===mode()&&selected.answer===(context.answer?.(id)||0)&&edges().some(e=>e.from===id&&e.to===selected.target)?selected.target:undefined;};
    function selectBranch(from,target,notify=false,record=true){
      const link=edges().find(e=>e.from===from&&e.to===target);if(!link)return;
      const outgoing=edges().filter(e=>e.from===target),travel=['auto','mt','pd'].includes(link.mode)?link.mode:outgoing.length&&outgoing.every(e=>e.mode===outgoing[0].mode)&&['auto','mt','pd'].includes(outgoing[0].mode)?outgoing[0].mode:'';
      if(travel)context.selectMode(travel);
      if(record&&edges().filter(e=>e.from===from).length>1)context.recordTarget?.(from,target,link.mode);
      selectedBranches.set(from,{target,mode:mode(),answer:context.answer?.(from)||0});if(notify)context.changed();
    }
    const targets=id=>{const selected=selectedTarget(id);if(selected)return[selected];const all=edges().filter(e=>e.from===id),answers=context.answers?.(id)||[context.answer?.(id)||0],modes=id==='U05'?(context.modes?.()||[mode()]):[mode()];const answerEdges=answers.flatMap(a=>all.filter(e=>e.mode==='answer'+a)),modeEdges=modes.flatMap(m=>all.filter(e=>e.mode===m));const found=answerEdges.length?answerEdges:modeEdges.length?modeEdges:all.filter(e=>e.mode==='any');const extra=(context.extraTargets?.(id)||[]).filter(to=>all.some(e=>e.to===to)).sort((a,b)=>all.findIndex(e=>e.to===a)-all.findIndex(e=>e.to===b));return [...new Set([...(found.length>1&&!answerEdges.length&&!modeEdges.length?[]:found.map(e=>e.to)),...extra])];};
    const skipped=id=>(doc.layout?.['skipped-slides']||[]).includes(id);
    const isChoice=id=>skipped(id)||model().choiceNodes.some(n=>n.id===id);
    const itinerary=()=>PresenterStorySequence.plan(model().root,model().exit,edges(),targets);
    const next=(id,seen=new Set())=>{if(selectedChoice&&skipped(selectedChoice)&&id===context.scene())id=selectedChoice;const full=itinerary(),at=full.indexOf(id);if(at>=0){const target=full.slice(at+1).find(n=>!isChoice(n));if(target)return target;}const sequence=full.filter(n=>!isChoice(n)),index=sequence.indexOf(id);if(index>=0)return sequence[index+1];const found=targets(id);if(found.length!==1)return;const target=found[0];if(!isChoice(target))return target;if(seen.has(target))return;seen.add(target);return next(target,seen);};
    function openNode(id,preserveMode=false,advancing=false){
      if(typeof id!=="string"||!ids().includes(id)){render();return;}
      const from=selectedChoice||context.scene(),outgoing=edges().filter(e=>e.from===from),alternative=outgoing.some(e=>e.to===id)&&outgoing.length>1;
      // Selecting a need plans the itinerary. Only Next advances through a choice.
      if(!advancing&&isChoice(id)){if(alternative&&!targets(from).includes(id))api.toggle(from,id);selectedChoice=id;context.changed();document.getElementById('scene-menu').open=true;render();return;}
      if(!advancing&&alternative){api.toggle(from,id);document.getElementById('scene-menu').open=true;render();return;}
      if(!advancing)selectBranch(selectedChoice||context.scene(),id);
      if(isChoice(id)){selectedChoice=id;const target=next(id);if(target)return openNode(target,preserveMode,advancing);render();return;}selectedChoice='';
      const start=edges().find(e=>e.from==='U05'&&e.to===id&&['auto','mt','pd'].includes(e.mode));
      if(start&&(!preserveMode||!context.mode()))context.selectMode(start.mode);else if((!preserveMode||!context.mode())&&id.startsWith('T02.'))context.selectMode('auto');else if((!preserveMode||!context.mode())&&id.startsWith('T01.'))context.selectMode('mt');
      context.navigate(id);
    }
    function render(){
      const outline=document.getElementById('stage-outline'),active=context.active();
      outline.classList.toggle('route-graph-open',active);
      if(!active)return;
      const available=id=>window.PresenterGraphEditor?.enabled()||context.available?.(id)!==false;
      const nav=outline.querySelector('nav');nav.replaceChildren();
      const head=document.createElement('div');head.className='route-graph-heading';
      const hint=document.createElement('p');hint.textContent='Выберите тему на схеме. Стрелки показывают следующий шаг.';head.append(hint);
      const clear=document.createElement('button');clear.type='button';clear.className='secondary clear-story-choice';clear.textContent='Очистить выбор';clear.onclick=()=>{let fork=selectedChoice||model().root;const seen=new Set();while(!seen.has(fork)){seen.add(fork);const outgoing=edges().filter(e=>e.from===fork);if(outgoing.length!==1||outgoing[0].mode!=='any'||outgoing[0].to===model().exit)break;fork=outgoing[0].to;}context.clearFork?.(fork);selectedBranches.clear();context.changed();document.getElementById('scene-menu').open=true;render();};head.append(clear);
      if(selectedChoice&&isChoice(selectedChoice)){
        const choices=document.createElement('div');choices.className='authored-answers';
        for(const target of [...new Set(edges().filter(e=>e.from===selectedChoice&&available(e.to)).map(e=>e.to))]){
          const button=document.createElement('button');button.type='button';button.className='route-choice-option';button.textContent=title(target);button.setAttribute('aria-pressed',String((context.extraTargets?.(selectedChoice)||[]).includes(target)));button.onclick=()=>api.toggle(selectedChoice,target);choices.append(button);
        }
        head.append(choices);
      }
      if(window.PresenterGraphEditor?.enabled()){
        const edit=document.createElement('button');edit.type='button';edit.className='secondary';edit.textContent='Изменить переходы';edit.id='edit-route-graph';edit.onclick=editGraph;head.append(edit);for(const[label,kind]of [['+ Экран','screen'],['+ Развилка','choice']]){const add=document.createElement('button');add.type='button';add.className='secondary';add.textContent=label;add.onclick=()=>window.PresenterGraphEditor.create(kind,number(),selectedChoice||context.scene());head.append(add);}
      }
      nav.append(head);
      let data=edges().filter(e=>available(e.from)&&available(e.to));for(const id of doc.layout?.['skipped-slides']||[]){const outgoing=data.filter(e=>e.from===id),incoming=data.filter(e=>e.to===id);if(outgoing.length<=1){data=data.filter(e=>e.from!==id&&e.to!==id);if(outgoing[0])for(const e of incoming)data.push({...e,to:outgoing[0].to});}}const planned=new Set(itinerary()),completion=context.completion?.(),target=next(context.scene()),upNext=!completion&&available(target)?target:undefined,used=new Set(data.flatMap(e=>[e.from,e.to]));for(const id of ids())if(available(id)&&/^[CN]-/.test(id)&&!skipped(id))used.add(id);const levels=new Map([[model().root,0]]);
      for(let i=0;i<ids().length;i++)for(const e of data)if(levels.has(e.from))levels.set(e.to,Math.max(levels.get(e.to)||0,levels.get(e.from)+1));
      const orphanLevel=Math.max(...levels.values(),0)+1;for(const id of used)if(!levels.has(id))levels.set(id,orphanLevel);
      const columns=[];for(const id of ids().filter(id=>used.has(id))){const level=levels.get(id)||0;(columns[level]||=[]).push(id);}
      const height=Math.max(340,...columns.map(col=>(col?.length||0)*94+30)),width=Math.max(860,columns.length*220);
      const scroll=document.createElement('div');scroll.className='route-graph-scroll';scroll.tabIndex=0;scroll.setAttribute('aria-label','Схема переходов этапа '+number());
      const canvas=document.createElement('div');canvas.className='route-graph-canvas';canvas.style.width=width+'px';canvas.style.height=height+'px';scroll.append(canvas);nav.append(scroll);
      const coordinates=new Map();columns.forEach((col,x)=>col.forEach((id,y)=>coordinates.set(id,{x:x*220+12,y:(height-col.length*94)/2+y*94})));
      const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.setAttribute('aria-hidden','true');svg.innerHTML='<defs><marker id="route-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#83a8d5"/></marker></defs>';
      for(const e of data){const a=coordinates.get(e.from),b=coordinates.get(e.to),path=document.createElementNS(ns,'path');if(!a||!b)continue;path.setAttribute('d',`M${a.x+180} ${a.y+34}C${a.x+204} ${a.y+34},${b.x-24} ${b.y+34},${b.x} ${b.y+34}`);path.setAttribute('marker-end','url(#route-arrow)');path.setAttribute('data-route-edge',`${e.from}|${e.to}|${e.mode}`);if(planned.has(e.from)&&planned.has(e.to)&&targets(e.from).includes(e.to))path.classList.add('route-edge-selected');svg.append(path);}canvas.append(svg);
      for(const[id,point]of coordinates){
        const button=document.createElement('button');button.type='button';button.className='route-graph-node';button.dataset.stageScene=id;button.style.left=point.x+'px';button.style.top=point.y+'px';button.setAttribute('aria-current',id===(selectedChoice||context.scene())?'step':'false');if(!data.some(e=>e.from===id||e.to===id))button.dataset.unconnected='true';
        button.classList.toggle('route-node-selected',planned.has(id));if(id===upNext)button.dataset.nextSlide='true';
        const label=document.createElement('b');label.textContent=id===model().exit?'Далее: '+title(id):title(id);button.append(label);
        const kinds=[...new Set(data.filter(e=>e.to===id&&e.mode!=='any').map(e=>e.mode))];if(kinds.length){const tag=document.createElement('small');tag.textContent=kinds.map(v=>conditionLabel(v,data.find(e=>e.to===id&&e.mode===v)?.from)).join(' · ');button.append(tag);}
        if(button.dataset.unconnected){const tag=document.createElement('small');tag.textContent='Пока без связей';button.append(tag);}button.onclick=()=>openNode(id);canvas.append(button);
      }
      const preview=document.createElement('p');preview.className='graph-next-slide';preview.textContent=completion||(upNext?'Следующий слайд: '+title(upNext):'Выберите истории для продолжения');nav.append(preview);
    }
    function editGraph(){
      if(!window.PresenterGraphEditor?.enabled())return;
      let draft=[...links];const dialog=document.createElement('dialog');dialog.className='editor-dialog route-graph-dialog';
      const heading=document.createElement('h2');heading.textContent='Переходы этапа '+number();dialog.append(heading);
      const help=document.createElement('p');help.textContent='Изменения сразу управляют показом. Для остальных менеджеров нажмите «Опубликовать» после сохранения схемы.';dialog.append(help);
      const form=document.createElement('div');form.className='route-link-form';
      function chooser(label,options){const node=document.createElement('label');node.textContent=label;const select=document.createElement('select');select.setAttribute('aria-label',label);options.forEach(([id,text])=>select.append(new Option(text,id)));node.append(select);form.append(node);return select;}
      const from=chooser('Откуда',ids().filter(id=>id!==model().exit).map(id=>[id,title(id)])),to=chooser('Куда',ids().filter(id=>id!==model().root).map(id=>[id,title(id)])),condition=chooser('Когда', [['any','Всегда'],['auto','На машине'],['mt','Общественный транспорт'],['pd','Пешком'],['detail','По выбору менеджера'],...Array.from({length:20},(_,i)=>['answer'+(i+1),'Ответ '+(i+1)])]);to.value=model().exit;const updateConditions=()=>{const fields=doc.scenes?.[(from.value.startsWith('C-')?'$slide:':'$screen:')+from.value]?.fields||{};for(const option of condition.options)if(option.value.startsWith('answer')){const n=option.value.slice(6),label=fields['choice-'+n];option.textContent='Ответ '+n+(label?' · '+label:'');}};from.onchange=updateConditions;updateConditions();
      const add=document.createElement('button');add.type='button';add.textContent='Добавить связь';form.append(add);dialog.append(form);
      const createTools=document.createElement('div');createTools.className='route-node-tools';for(const[label,kind]of [['+ Пустой экран','screen'],['+ Пустая развилка','choice']]){const add=document.createElement('button');add.type='button';add.textContent=label;add.onclick=()=>{try{window.PresenterGraphEditor.save(validate(draft,doc,number()),number());const stage=number(),after=selectedChoice||context.scene();dialog.close();window.PresenterGraphEditor.create(kind,stage,after,{detached:true});}catch(e){status.textContent=e.message;}};createTools.append(add);}const config=document.createElement('button');config.type='button';config.textContent='Настроить вопрос и ответы';config.onclick=()=>{if(isChoice(from.value)){status.textContent='У плашки-развилки варианты задаются исходящими связями. Выберите экран для настройки вопроса.';return;}const target=from.value;dialog.close();window.PresenterGraphEditor.configure(target);};createTools.append(config);dialog.append(createTools);
      const list=document.createElement('div');list.className='route-link-list';dialog.append(list);const status=document.createElement('p');status.setAttribute('role','status');dialog.append(status);
      const nodeTools=document.createElement('div');nodeTools.className='route-node-tools';const pick=document.createElement('select');pick.setAttribute('aria-label','Узел для изменения');ids().filter(id=>id!==model().exit).forEach(id=>pick.append(new Option(title(id),id)));const name=document.createElement('input');name.setAttribute('aria-label','Новое название узла');name.maxLength=120;const syncName=()=>{name.value=title(pick.value);removeNode.disabled=!/^[CN]-/.test(pick.value);};const rename=document.createElement('button');rename.type='button';rename.textContent='Переименовать узел';rename.onclick=()=>{try{window.PresenterGraphEditor.rename(pick.value,name.value);dialog.close();}catch(e){status.textContent=e.message;}};const removeNode=document.createElement('button');removeNode.type='button';removeNode.textContent='Удалить добавленный узел';removeNode.onclick=()=>{try{window.PresenterGraphEditor.remove(pick.value,number());dialog.close();}catch(e){status.textContent=e.message;}};pick.onchange=syncName;syncName();nodeTools.append(pick,name,rename,removeNode);dialog.append(nodeTools);
      function draw(){status.textContent='';list.replaceChildren();draft.forEach((line,i)=>{const[a,b,c]=line.split('|'),row=document.createElement('div'),text=document.createElement('span');row.dataset.routeLink=line;text.textContent=`${title(a)} → ${title(b)} · ${conditionLabel(c,a)}`;row.append(text);const remove=document.createElement('button');remove.type='button';remove.textContent='Удалить';remove.setAttribute('aria-label',`Удалить связь ${i+1}`);remove.onclick=()=>{draft.splice(i,1);draw();};row.append(remove);list.append(row);});}
      add.onclick=()=>{const line=[from.value,to.value,condition.value].join('|');if(!draft.includes(line))draft.push(line);draw();};draw();
      const actions=document.createElement('div');actions.className='dialog-actions';
      for(const[label,fn]of [['Сбросить к исходной схеме',()=>{draft=definition(doc,number()).links;draw();}],['Отмена',()=>dialog.close()],['Сохранить схему',()=>{try{window.PresenterGraphEditor.save(validate(draft,doc,number()),number());dialog.close();}catch(e){status.textContent=e.message;}}]]){const button=document.createElement('button');button.type='button';button.textContent=label;button.onclick=fn;actions.append(button);}dialog.append(actions);
      dialog.addEventListener('close',()=>dialog.remove());document.body.append(dialog);dialog.showModal();
    }
    const api={sequence:()=>itinerary().filter(id=>!isChoice(id)),next,targets,render,label:title,selection:id=>selectedTarget(id)||(mode()&&targets(id).length===1&&(/^[CN]-/.test(targets(id)[0])||edges().some(e=>e.from===id&&e.to===targets(id)[0]&&e.mode==='pd'))?targets(id)[0]:undefined),clearChoice(id){if(id)selectedBranches.delete(id);else selectedBranches.clear();},select:(from,target)=>selectBranch(from,target,true),toggle(from,target){const link=edges().find(e=>e.from===from&&e.to===target);if(!link)return;selectedBranches.delete(from);context.toggleTarget?.(from,target,link.mode);context.changed();if(selectedChoice){document.getElementById('scene-menu').open=true;render();}},selections:id=>context.extraTargets?.(id)||[],extraChoices:id=>{const found=new Map();for(const edge of edges().filter(e=>e.from===id&&(/^[CN]-/.test(e.to)||e.mode==='pd')))if(!found.has(edge.to))found.set(edge.to,{id:edge.to,title:title(edge.to)});return[...found.values()];},focus(id){selectedChoice=id;document.getElementById('scene-menu').open=true;render();document.querySelector('[data-stage-scene="'+id+'"]')?.scrollIntoView({block:'nearest',inline:'nearest'});},open:id=>openNode(id,true),advance:id=>openNode(id,true,true),edit:editGraph,visible:()=>context.active(),handles:id=>context.inStage?.(id)&&Boolean(number()===4||number()===5&&brandContent.infrastructure||brandContent.experiences?.[number()]?.choices.length||doc.layout?.[graphKey(number())]||(doc.layout?.['skipped-slides']||[]).some(n=>ids().includes(n))||edges().some(e=>e.mode.startsWith('answer'))),
      apply(value){doc=value;let nextLinks;try{nextLinks=validate(doc.layout?.[graphKey(number())]||definition(doc,number()).links,doc,number());}catch(_){return;}const nextSignature=JSON.stringify([number(),nextLinks,doc.layout?.['skipped-slides']]);if(nextSignature!==signature){links=nextLinks;linkStage=number();signature=nextSignature;context.changed();}else render();},
      choose(){const id=context.scene(),choices=targets(id);selectedChoice=choices.find(isChoice)||'';document.getElementById('scene-menu').open=true;render();document.querySelector('.route-graph-node[aria-current=step]')?.focus();}
    };
    const observer=new MutationObserver(()=>render());observer.observe(document.body,{attributes:true,attributeFilter:['class']});
    api.close=()=>{observer.disconnect();document.querySelectorAll('.route-graph-dialog').forEach(node=>node.remove());};
    return api;
  };
})();
