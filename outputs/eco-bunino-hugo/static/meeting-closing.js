/* Safe, opt-in closing slide. Meeting state stays private; only an explicit projection travels. */
((root,factory)=>{if(typeof module==='object'&&module.exports)module.exports=factory();else root.PresenterMeetingClosing=factory();})(globalThis,()=>{
 'use strict';
 const topicLabels={school:'Школа',daycare:'Детский сад',outdoors:'Парки и прогулки',shops:'Магазины и сервисы',sport:'Спорт',health:'Поликлиники и аптеки',commute:'Удобная дорога',parking:'Паркинг',access:'Удобный вход',storage:'Места для хранения',work:'Место для работы дома',finish:'Отделка и готовность к въезду'};
 const transportLabels={mt:'Общественный транспорт',auto:'Личный автомобиль',pd:'Пешком'};
 const roomLabels={'0':'Студия','1':'1 комната','2':'2 комнаты','3':'3 комнаты'};
 const enumLabels={purpose:{self:'Для себя',relative:'Для родителей',upgrade:'Квартира побольше','child-home':'Жилье для ребенка',rent:'Для аренды',resale:'Для перепродажи',independent:'Жить отдельно',investment:'Инвестиции'},when:{ready:'Нужна готовая квартира',year:'Переезд в течение года',flexible:'Срок переезда гибкий'},payment:Object.fromEntries(['Ипотека','Собственные средства','Рассрочка','С использованием материнского капитала'].map(x=>[x,x])),finish:Object.fromEntries(['Готовая отделка','White box','Без отделки','Улучшенная отделка'].map(x=>[x,x])),planFeature:Object.fromEntries(['Кухня-гостиная','Изолированные комнаты','Место для работы','Гардеробная'].map(x=>[x,x])),view:Object.fromEntries(['На парк или лес','Во двор','На город'].map(x=>[x,x]))};
 const preferenceLabels={'Важна скидка':'Важна скидка','Готовность к въезду':'Готовность к въезду','Квартира с мебелью':'Квартира с мебелью','Паркинг':'Паркинг'};
 const goalLabels={rent:'Доход от аренды',resale:'Перепродажа в будущем'};
 const plans=[{id:333994,rooms:'0',area:23.5,title:'Студия',image:'media/editor/closing-plan-333994.webp'}, {id:322558,rooms:'1',area:32.8,title:'1-комнатная',image:'media/editor/closing-plan-322558.webp'}, {id:334093,rooms:'2',area:53.8,title:'2-комнатная',image:'media/editor/closing-plan-334093.webp'}, {id:334720,rooms:'3',area:78.8,title:'3-комнатная',image:'media/editor/closing-plan-334720.webp'}];
 const signatures=new WeakMap();
 function project(raw={}){
  if(!raw||typeof raw!=='object')raw={};
  const rooms=typeof raw.rooms==='string'&&Object.hasOwn(roomLabels,raw.rooms)?raw.rooms:'';
  const kids=['yes','no'].includes(raw.kids)?raw.kids:'';
  const budget=typeof raw.budget==='number'&&Number.isSafeInteger(raw.budget)&&raw.budget>0&&raw.budget<=1e9?raw.budget:0;
  const keys=(value,allow)=>Array.isArray(value)?[...new Set(value.filter(x=>typeof x==='string'&&Object.hasOwn(allow,x)))]:[];
  const extra={};for(const[key,labels]of Object.entries(enumLabels))if(typeof raw[key]==='string'&&Object.hasOwn(labels,raw[key]))extra[key]=raw[key];
  if(Number.isInteger(raw.area)&&raw.area>=14&&raw.area<150)extra.area=raw.area;
  if(Number.isInteger(raw.floor)&&raw.floor>=1&&raw.floor<=30)extra.floor=raw.floor;
  if(typeof raw.moveDate==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(raw.moveDate)&&Number.isFinite(Date.parse(raw.moveDate))&&new Date(raw.moveDate).toISOString().slice(0,10)===raw.moveDate)extra.moveDate=raw.moveDate;
  const preferences=keys(raw.preferences,preferenceLabels);if(preferences.length)extra.preferences=preferences;
  const investmentGoals=keys(raw.investmentGoals,goalLabels);if(investmentGoals.length)extra.investmentGoals=investmentGoals;
  return{rooms,kids,budget,topics:keys(raw.topics,topicLabels),transport:keys(raw.transport,transportLabels),...extra};
 }
 function catalog(raw){const p=project(raw),url=new URL('https://samolet.ru/flats/mkdjekobunino/');if(p.rooms!=='')url.searchParams.set('rooms',p.rooms);if(p.budget)url.searchParams.set('price_max',p.budget);return url.href;}
 function chips(raw){const p=project(raw);return[p.rooms!==''&&roomLabels[p.rooms],p.kids&&({yes:'С детьми',no:'Без детей'})[p.kids],p.budget&&'Бюджет до '+p.budget.toLocaleString('ru-RU')+' ₽',...Object.entries(enumLabels).map(([key,labels])=>p[key]&&labels[p[key]]),p.moveDate&&'Въезд до '+p.moveDate.split('-').reverse().join('.'),p.area&&'Площадь до '+p.area+' м²',p.floor&&'Этаж '+p.floor,...p.topics.map(k=>topicLabels[k]),...p.transport.map(k=>transportLabels[k]),...(p.preferences||[]),...(p.investmentGoals||[]).map(k=>goalLabels[k])].filter(Boolean);}
 function parameters(raw){const p=project(raw);return[
  ['budget','Бюджет',p.budget?'До '+p.budget.toLocaleString('ru-RU')+' ₽':'Уточнить'],
  ['rooms','Количество комнат',p.rooms!==''?roomLabels[p.rooms]:'Уточнить'],
  ['area','Площадь',p.area?'До '+p.area+' м²':'Уточнить'],
  ['move','Срок переезда',p.moveDate?'До '+p.moveDate.split('-').reverse().join('.'):p.when?enumLabels.when[p.when]:'Уточнить'],
  ['payment','Способ оплаты',p.payment||'Уточнить'],
  ['kids','Состав семьи',p.kids?({yes:'С детьми',no:'Без детей'})[p.kids]:'Уточнить']];}
 function matches(raw){const p=project(raw);return plans.map(x=>({...x,match:p.rooms!==''&&x.rooms===p.rooms,comparison:p.rooms!==''&&x.rooms!==p.rooms,url:'https://samolet.ru/project/eko-bunino/flats/'+x.id+'/'})).sort((a,b)=>Number(b.match)-Number(a.match));}
 function enabled(doc,id){return doc?.scenes?.$global?.fields?.['meeting-closing-enabled']==='yes'&&doc?.scenes?.['$slide:'+id]?.fields?.role==='meeting-closing';}
 function render(host,raw,options={}){
  if(!host)return;const p=project(raw),manager=options.manager===true,signature=JSON.stringify([p,manager]);if(signatures.get(host)===signature)return;signatures.set(host,signature);
  const d=host.ownerDocument,el=(tag,text,className)=>{const n=d.createElement(tag);if(text)n.textContent=text;if(className)n.className=className;return n;};host.replaceChildren();host.classList.add('meeting-closing');
  const summary=el('section',null,'closing-summary'),heading=el('h2','Параметры подбора и ваши пожелания'),list=el('div',null,'closing-needs');list.setAttribute('aria-label','Согласованные потребности');
  const values=el('dl',null,'closing-values');for(const[key,label,value]of parameters(p)){const item=el('div',null,'closing-value');item.dataset.closingParam=key;item.append(el('dt',label),el('dd',value));values.append(item);}list.append(values);
  const labels=chips(p).filter(x=>!([roomLabels[p.rooms],({yes:'С детьми',no:'Без детей'})[p.kids],'Бюджет до '+p.budget.toLocaleString('ru-RU')+' ₽','Площадь до '+p.area+' м²',p.payment,p.when&&!p.moveDate&&enumLabels.when[p.when],p.moveDate&&'Въезд до '+p.moveDate.split('-').reverse().join('.')].includes(x)));for(const label of labels)list.append(el('span',label,'closing-chip'));
  summary.append(heading,list);host.append(summary);
  const title=el('h2','Планировки для следующего шага');host.append(title,el('p','Ниже — примеры по официальным планам. Наличие и стоимость проверим в каталоге.','closing-intro'));
  const grid=el('div',null,'closing-plans');grid.setAttribute('aria-label','Примеры планировок');
  for(const plan of matches(p)){
   const card=el('article',null,'closing-plan'+(plan.match?' closing-match':''));card.dataset.closingLot=String(plan.id);card.dataset.match=String(plan.match);
   const badge=el('p',plan.match?'Выбранная комнатность':plan.comparison?'Для сравнения':'Пример планировки','closing-badge');card.append(badge);
   const image=el('img');image.src=plan.image;image.alt='Официальный план: '+plan.title+', '+plan.area.toLocaleString('ru-RU')+' м²';image.width=260;image.height=230;card.append(image,el('h3',plan.title),el('p',plan.area.toLocaleString('ru-RU')+' м²','closing-area'));
   const link=el('a','Проверить квартиру ↗','closing-lot-link');link.href=plan.url;link.target='_blank';link.rel='noopener noreferrer';card.append(link);grid.append(card);
  }
  host.append(grid,el('p','Архивные планы от 19.12.2026 · Эко Бунино · Без отделки. Примеры не подтверждают наличие или соответствие бюджету.','closing-source'));
  const actions=el('div',null,'closing-actions');if(manager){const edit=el('button','Дополнить потребности','secondary closing-edit');edit.type='button';edit.addEventListener('click',()=>options.onEdit?.());actions.append(edit);}
  const open=el('a','Открыть подбор на сайте Самолета ↗','closing-catalog');open.href=catalog(p);open.target='_blank';open.rel='noopener noreferrer';actions.append(open);host.append(actions);
 }
 return{project,catalog,chips,parameters,matches,enabled,render};
});
