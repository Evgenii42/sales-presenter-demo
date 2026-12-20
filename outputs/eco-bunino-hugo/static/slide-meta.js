/* Optional per-frame header. Values use existing validated fields and merge/history. */
(() => {
  'use strict';
  const prefix='slide-meta-',limit=12;
  const paths={pin:'M12 21s7-6.1 7-12a7 7 0 1 0-14 0c0 5.9 7 12 7 12Z M15 9a3 3 0 1 1-6 0 3 3 0 0 1 6 0',car:'M5 11l2-6h10l2 6 M3 11h18v7H3z M6 18v3 M18 18v3 M6 14h1 M17 14h1',walk:'M14 4h.01 M13 8l-3 5 4 3 1 5 M10 13l-4 7 M13 8l3 5h4 M13 8l-5 1-3 4',metro:'M5 19l3-14 4 8 4-8 3 14 M3 19h6 M15 19h6',bus:'M5 3h14v15H5z M5 10h14 M8 14h.01 M16 14h.01 M7 18v3 M17 18v3',clock:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M12 6v6l4 2',school:'M2 9l10-6 10 6-10 6z M6 12v6l6 3 6-3v-6 M22 9v8',park:'M12 2l-7 9h3l-5 7h8v4h2v-4h8l-5-7h3z',home:'M3 11l9-8 9 8 M5 10v11h14V10 M10 21v-7h4v7',check:'M4 12l5 5L20 6'};
  const labels={none:'Без иконки',pin:'Метка на карте',car:'Автомобиль',walk:'Пешком',metro:'Метро',bus:'Автобус',clock:'Время',school:'Образование',park:'Парк',home:'Дом',check:'Преимущество'};
  Object.assign(paths,{
    map:'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z M9 3v16 M15 5v16',
    bike:'M10 16a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M22 16a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M6 16l4-9 4 9 M9 7h5 M10 7L8 4 M7 4h3 M18 16l-3-12h3',
    plane:'M2 13l8-2V4l2-2 2 2v7l8 2v3l-8-1v5l3 1v1l-5-1-5 1v-1l3-1v-5l-8 1z',
    road:'M7 2L3 22 M17 2l4 20 M12 2v4 M12 10v4 M12 18v4',
    kindergarten:'M3 10l5-5 4 5 4-5 5 5v11H3z M6 14h2v3H6z M16 14h2v3h-2z M11 17h2v4',
    clinic:'M5 3h14v18H5z M3 21h18 M9 8h6 M12 5v6 M9 21v-6h6v6',
    pharmacy:'M8 3h8v5h5v8h-5v5H8v-5H3V8h5z',
    shop:'M3 4h18l1 6-2 3-3-2-3 2-3-2-3 2-3-3z M4 13v8h16v-8 M8 21v-5h8v5',
    cafe:'M4 4h12v10a6 6 0 0 1-12 0z M16 5h2a3 3 0 0 1 0 6h-2 M2 22h18',
    sport:'M6 3v18 M3 7v10 M18 3v18 M21 7v10 M6 12h12',
    playground:'M3 21h18 M5 21V4h9v17 M5 4l-3 4 M14 4l7 17 M8 7v7 M6 14h4 M15 12h3',
    office:'M4 3h16v18H4z M8 7h2 M14 7h2 M8 11h2 M14 11h2 M8 15h2 M14 15h2 M10 21v-3h4v3',
    building:'M3 21h18 M5 21V3h10v18 M15 9h4v12 M8 6h4 M8 10h4 M8 14h4 M9 21v-3h2v3',
    entrance:'M5 21V3h14v18 M9 21V7l6-2v16z M12 13h.01 M2 21h20',
    lift:'M4 7h16v15H4z M12 7v15 M7 4l2-2 2 2 M15 2l2 2 2-2 M7 12l2-2 2 2 M13 16l2 2 2-2',
    parking:'M4 3h16v18H4z M9 17V7h4a3 3 0 0 1 0 6H9',
    stroller:'M3 9h15a7 7 0 0 1-14 0 M11 9V2a7 7 0 0 1 7 7 M3 9L1 5 M8 20a1 1 0 1 1-2 0 1 1 0 0 1 2 0 M17 20a1 1 0 1 1-2 0 1 1 0 0 1 2 0',
    security:'M12 2l8 4v6c0 5-8 10-8 10S4 17 4 12V6z M8 12l3 3 5-6',
    access:'M12 4h.01 M4 8l8 2 8-2 M12 10v5 M12 15l-4 7 M12 15l4 7',
    storage:'M3 7l9-4 9 4v13l-9 3-9-3z M3 7l9 4 9-4 M12 11v12 M7 5l10 4',
    finish:'M4 3h13v6H4z M17 6h3v7h-8v4 M10 17h4v6h-4z',
    floor:'M3 21h18 M4 17h4v-4h4V9h4V5h4 M8 4l3-3 3 3 M11 1v7',
    area:'M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6 M3 3l6 6 M21 3l-6 6 M21 21l-6-6 M3 21l6-6',
    balcony:'M4 3h16v18H4z M4 13h16 M8 13v8 M12 13v8 M16 13v8 M12 3v10',
    sun:'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M12 1v3 M12 20v3 M1 12h3 M20 12h3 M4 4l2 2 M18 18l2 2 M4 20l2-2 M18 6l2-2',
    wifi:'M2 8a16 16 0 0 1 20 0 M5 12a11 11 0 0 1 14 0 M8 16a6 6 0 0 1 8 0 M12 20h.01',
    quiet:'M4 9h4l5-5v16l-5-5H4z M17 9l5 6 M22 9l-5 6',
    key:'M13 8a5 5 0 1 1-10 0 5 5 0 0 1 10 0 M12 12l9 9 M16 16l3-3 M19 19l3-3',
    document:'M5 2h10l4 4v16H5z M15 2v5h4 M8 11h8 M8 15h8 M8 19h5',
    payment:'M3 5h18v14H3z M3 9h18 M6 15h4',
    star:'M12 2l3 6 7 1-5 5 1 8-6-4-6 4 1-8-5-5 7-1z',
    heart:'M12 21S2 15 2 8a5 5 0 0 1 10-2 5 5 0 0 1 10 2c0 7-10 13-10 13Z',
    family:'M9 5a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M19 5a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M3 13v-2a4 4 0 0 1 8 0v2 M13 13v-2a4 4 0 0 1 8 0v2 M12 14h.01 M8 21v-2a4 4 0 0 1 8 0v2',
    pet:'M8 6a2 3 0 1 1-4 0 2 3 0 0 1 4 0 M20 6a2 3 0 1 1-4 0 2 3 0 0 1 4 0 M5 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M23 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M6 20c-2-3 3-8 6-8s8 5 6 8c-2 3-4-1-6-1s-4 4-6 1Z'
  });
  Object.assign(labels,{map:'Карта / район',bike:'Велосипед',plane:'Аэропорт',road:'Дорога / выезд',kindergarten:'Детский сад',clinic:'Поликлиника',pharmacy:'Аптека',shop:'Магазин / торговый центр',cafe:'Кафе / ресторан',sport:'Спорт',playground:'Детская площадка',office:'Работа / офис',building:'Корпус / здание',entrance:'Вход / подъезд',lift:'Лифт',parking:'Парковка',stroller:'Коляска / колясочная',security:'Безопасность',access:'Доступность / безбарьерная среда',storage:'Кладовая / хранение',finish:'Отделка',floor:'Этаж',area:'Площадь / пространство',balcony:'Балкон / лоджия',sun:'Свет / солнце',wifi:'Интернет / связь',quiet:'Тишина',key:'Ключи / заселение',document:'Документы / условия',payment:'Оплата',star:'Важная особенность',heart:'Комфорт / забота',family:'Семья / близкие',pet:'Домашние животные'});
  Object.assign(paths,{
    important:'M12 3l10 18H2z M12 9v5 M12 18h.01',
    info:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M12 7h.01 M11 11h1v6h1',
    question:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M9 8a3 3 0 1 1 4 3c-1 .5-1 1-1 3 M12 18h.01',
    flag:'M5 22V3h7l2 2h6v10h-6l-2-2H5',
    target:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M18 12a6 6 0 1 1-12 0 6 6 0 0 1 12 0 M14 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
    plus:'M12 4v16 M4 12h16',minus:'M4 12h16',cross:'M5 5l14 14 M19 5L5 19',
    idea:'M9 18c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9z M9 21h6 M10 23h4',
    bolt:'M13 2L4 14h7l-1 8 10-13h-7z',
    calendar:'M3 5h18v16H3z M7 2v6 M17 2v6 M3 10h18 M7 14h3 M14 14h3 M7 18h3',
    percent:'M5 20L19 4 M9 6a3 3 0 1 1-6 0 3 3 0 0 1 6 0 M21 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0'
  });
  Object.assign(labels,{important:'Важно / внимание',info:'Информация',question:'Вопрос',flag:'Флажок / отметить',target:'Цель',plus:'Плюс',minus:'Минус',cross:'Крестик',idea:'Идея',bolt:'Молния / быстро',calendar:'Дата / календарь',percent:'Процент',check:'Галочка',star:'Звезда'});
  const groups=[['Без иконки',['none']],['Общие обозначения',['important','info','question','check','star','flag','target','plus','minus','cross','idea','bolt','calendar','percent']],['Места и инфраструктура',['pin','map','school','kindergarten','clinic','pharmacy','shop','cafe','sport','park','playground','office']],['Транспорт и маршруты',['car','walk','metro','bus','bike','plane','road']],['Дом и квартира',['home','building','entrance','lift','parking','stroller','storage','finish','floor','area','balcony']],['Удобства и важные особенности',['security','access','sun','wifi','quiet','clock','heart','family','pet']],['Покупка и заселение',['key','document','payment']]];
  function read(fields={}){
    const ids=[...new Set(String(fields[prefix+'order']||'').split(','))].filter(id=>/^[a-f0-9-]{36}$/i.test(id)).slice(0,limit);
    return{title:fields[prefix+'title']||'',location:fields[prefix+'location']||'',items:ids.map(id=>({id,icon:Object.hasOwn(labels,fields[prefix+id+'-icon'])?fields[prefix+id+'-icon']:'none',text:fields[prefix+id+'-text']||'',detail:fields[prefix+id+'-detail']||''}))};
  }
  function write(fields,value){
    const next=Object.fromEntries(Object.entries(fields).filter(([key])=>!key.startsWith(prefix)));
    next[prefix+'title']=value.title.trim().slice(0,120);next[prefix+'location']=value.location.trim().slice(0,180);
    next[prefix+'order']=value.items.map(item=>item.id).join(',');
    for(const item of value.items){next[prefix+item.id+'-icon']=item.icon;next[prefix+item.id+'-text']=item.text.trim().slice(0,120);next[prefix+item.id+'-detail']=item.detail.trim().slice(0,60);}
    return next;
  }
  function icon(name){
    if(!Object.hasOwn(paths,name))return null;
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg'),path=document.createElementNS(svg.namespaceURI,'path');
    for(const[key,value]of Object.entries({viewBox:'0 0 24 24',fill:'none',stroke:'currentColor','stroke-width':'1.8','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'}))svg.setAttribute(key,value);
    path.setAttribute('d',paths[name]);svg.append(path);return svg;
  }
  function render(stage,fields,editing,open){
    const heading=stage.querySelector('.scene-heading');if(!heading)return;
    let node=heading.querySelector('.slide-meta');if(!node){node=document.createElement('section');node.className='slide-meta';node.setAttribute('aria-label','Информация над заголовком');heading.insertBefore(node,heading.querySelector('h1'));}
    const videoNotes=fields['video-caption-placement']==='below'&&Boolean(stage.querySelector('.scene-frame>video'))&&!editing;
    const value=read(fields),signature=JSON.stringify([value,editing,videoNotes,heading.querySelector('h1')?.textContent,heading.querySelector('[data-scene-intro]')?.textContent]);
    if(node.dataset.signature===signature)return;node.dataset.signature=signature;node.replaceChildren();
    const line=document.createElement('div');line.className='slide-meta-address';
    for(const[key,tag]of [['title','strong'],['location','span']])if(value[key].trim()){const text=document.createElement(tag);text.textContent=value[key];line.append(text);}
    if(line.children.length)node.append(line);
    const items=document.createElement('ul');items.className='slide-meta-facts';
    for(const item of value.items){if(!item.text.trim()&&!item.detail.trim())continue;const li=document.createElement('li'),symbol=icon(item.icon);if(symbol)li.append(symbol);const text=document.createElement('span');text.textContent=item.text;li.append(text);if(item.detail.trim()){const detail=document.createElement('small');detail.textContent=item.detail;li.append(detail);}items.append(li);}
    if(items.children.length)node.append(items);
    const hasContent=Boolean(line.children.length||items.children.length);node.hidden=!hasContent&&!editing;node.classList.toggle('is-empty',!hasContent);
    if(editing){const button=document.createElement('button');button.type='button';button.className='slide-meta-edit';button.textContent=hasContent?'Иконки и подписи · изменить':'+ Верхний блок: иконки и подписи';button.onclick=open;node.append(button);}
    // Keep the shared 1200x1000 canvas: added header consumes image height, not slide height.
    const canvas=heading.closest('.presentation-canvas'),frame=stage.querySelector('.scene-frame');
    if(canvas){canvas.style.setProperty('--slide-meta-height',(hasContent?node.offsetHeight+12:0)+'px');canvas.classList.toggle('has-slide-meta',hasContent);}
    if(canvas&&frame){frame.style.removeProperty('height');if(hasContent&&!videoNotes){const height=parseFloat(getComputedStyle(frame).height),extra=node.offsetHeight+12;frame.style.setProperty('height',Math.max(180,height-extra)+'px','important');}}
  }
  function edit({modal,element,fields,save}){
    const value=read(fields);let rows,title,location;
    const dialog=modal('Верхний блок: иконки и подписи',body=>{
      body.append(element('p',{},'Необязательная информация над заголовком. Заполните название, адрес или нужные подписи. Пустые строки клиенту не показываются.'));
      title=element('input',{'aria-label':'Название в верхнем блоке',maxlength:120,placeholder:'Название'});title.value=value.title;
      location=element('input',{'aria-label':'Адрес или пояснение',maxlength:180,placeholder:'Адрес или пояснение'});location.value=value.location;
      body.append(element('label',{},'Название'),title,element('label',{},'Адрес или пояснение'),location);
      rows=element('div',{class:'slide-meta-rows'});body.append(rows);
      const add=element('button',{type:'button'},'+ Иконка и подпись');const updateLimit=()=>{add.disabled=rows.children.length>=limit;};add.onclick=()=>{if(rows.children.length>=limit)return;append({id:crypto.randomUUID(),icon:'none',text:'',detail:''});updateLimit();};body.append(add,element('p',{},'До 12 строк. Иконка выбирается из встроенной библиотеки.'));
      function append(item){
        const row=element('fieldset',{'data-meta-id':item.id});row.append(element('legend',{},'Иконка и подпись'));
        const select=element('select',{'aria-label':'Иконка'});for(const[group,ids]of groups){const options=element('optgroup',{label:group});for(const id of ids)options.append(new Option(labels[id],id));select.append(options);}select.value=item.icon;
        const picker=element('div',{class:'slide-meta-icon-picker'}),preview=element('span',{class:'slide-meta-icon-preview','aria-hidden':'true'});const updateIcon=()=>{preview.replaceChildren();const symbol=icon(select.value);if(symbol)preview.append(symbol);};select.onchange=updateIcon;updateIcon();picker.append(preview,select);
        const text=element('input',{'aria-label':'Подпись',maxlength:120,placeholder:'Подпись'});text.value=item.text;
        const detail=element('input',{'aria-label':'Дополнение к подписи',maxlength:60,placeholder:'Дополнение (необязательно)'});detail.value=item.detail;
        const actions=element('div',{class:'slide-meta-row-actions'});
        for(const[label,fn]of [['Раньше',()=>{if(row.previousElementSibling)rows.insertBefore(row,row.previousElementSibling);}],['Позже',()=>{if(row.nextElementSibling)rows.insertBefore(row.nextElementSibling,row);}],['Удалить строку',()=>{row.remove();updateLimit();}]]){const button=element('button',{type:'button'},label);button.onclick=fn;actions.append(button);}
        row.append(picker,text,detail,actions);rows.append(row);
      }
      value.items.forEach(append);updateLimit();
      const clear=element('button',{type:'button'},'Очистить верхний блок');clear.onclick=()=>{title.value='';location.value='';rows.replaceChildren();updateLimit();};body.append(clear);
    },()=>save(write(fields,{title:title.value,location:location.value,items:[...rows.children].map(row=>({id:row.dataset.metaId,icon:row.querySelector('select').value,text:row.querySelector('[aria-label="Подпись"]').value,detail:row.querySelector('[aria-label="Дополнение к подписи"]').value}))})));
    dialog.classList.add('slide-meta-dialog');dialog.querySelector('.primary').textContent='Сохранить';return dialog;
  }
  function fits(stage){
    const canvas=stage.querySelector('.presentation-canvas');if(!canvas)return true;
    const box=canvas.getBoundingClientRect(),scale=box.width/canvas.offsetWidth;if(!scale)return true;
    return [...canvas.querySelectorAll(':scope>.scene-heading,:scope>.company-evidence,:scope>.scene-frame,:scope>.detail')].every(node=>(node.getBoundingClientRect().bottom-box.top)/scale<=canvas.clientHeight+1);
  }
  window.PresenterSlideMeta={read,write,render,edit,fits};
})();
