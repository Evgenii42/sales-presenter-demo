/* Conservative interpretation of a selected answer, not of its numeric slot or import tag. */
((root,factory)=>{if(typeof module==='object'&&module.exports)module.exports=factory();else root.PresenterNeedAutofill=factory();})(globalThis,()=>{
 const norm=s=>String(s||'').toLowerCase().replace(/ё/g,'е').replace(/\s+/g,' ').trim();
 function propose({question='',label='',topic='',transport=''}){
  const q=norm(question),a=norm(label),topics=new Set(),fields={},extra={};
  const add=(...values)=>values.forEach(v=>topics.add(v));
  if(/^не /.test(a)||/ (не важен|не важна|не нужно|не нужны|не нужна|не нужен)(?:$|[.!])/.test(a)||(/^без /.test(a)&&!['без детей','без отделки','без ступеней','без барьеров'].includes(a)))return{topics:[],fields,extra};
  if(/^(нет|не важно|не нужно|не нужны|пока не знаю|пока не уточнили|общий сценарий|другое)$/.test(a)){if(a==='нет'&&/кто.*жить|дети.*жить|будут.*дети|состав.*сем/.test(q))fields.children='no';return{topics:[],fields,extra};}
  if(topic==='infrastructure-children')add('school','daycare');
  if(topic==='infrastructure-active')add('sport');
  if(topic==='infrastructure-parents')add('health');
  if(['school','daycare','outdoors','health','shops','sport','commute','parking','access','storage','work','finish'].includes(topic))add(topic);
  if(/(^|[^а-яa-z])школ/.test(a)||/школ|дети.*класс/.test(q)&&/^(1-4 класс|5-9|10-11)$/.test(a))add('school');
  if(/детск.*сад|^сад$|^сады$|школа и сады/.test(a))add('daycare');
  if(/магазин|супермаркет|торгов.*центр|кафе/.test(a))add('shops');
  if(/поликлин|аптек|медицин/.test(a))add('health');
  if(/(^|[^а-яa-z])спорт|активн.*(образ|выходн)/.test(a)||/(^|[^а-яa-z])спорт/.test(q)&&/^да(?:,|$)/.test(a))add('sport');
  if(/прогул|^у леса$|(^|[^а-яa-z])парк(?:и|ах|ов|ам|ом)?($|[^а-яa-z])/.test(a))add('outdoors');
  if(/паркинг|парковк/.test(a))add('parking');
  if(/кладов|хранени|гардероб|колясочн/.test(a))add('storage');
  if(/вход|лифт|^с коляской$|^без ступеней$|^без барьеров$/.test(a))add('access');
  if(/крупн.*вещ|нужно.*убрать/.test(q))add('storage');
  if(/работа на удален|место для работы|рабочий созвон/.test(a)||/отдельн.*место.*работ|нужно.*работ.*дома/.test(q)&&/^да$/.test(a)){add('work');extra['plan-feature']='Место для работы';}
  if(/утро/.test(q)&&a==='работа'||['mt','auto','pd'].includes(transport))add('commute');
  const family=/кто.*жить|дети.*жить|будут.*дети|состав.*сем/.test(q);
  if(family){if(a==='с детьми'||a==='да')fields.children='yes';if(a==='без детей'||a==='нет')fields.children='no';if(a==='родители')fields.purpose='relative';}
  const goal=/для кого|для чего|цель.*покуп|кто.*жить/.test(q);
  if(goal){if(/^(для себя|для жизни)$/.test(a))fields.purpose='self';if(/^(для родителей|родители)$/.test(a))fields.purpose='relative';if(/^(сдавать в аренду|сдача в аренду|для сдачи в аренду)$/.test(a))fields.purpose='rent';if(/перепродаж/.test(a))fields.purpose='resale';}
  // Source goal cards have a title rather than a question; these labels state the goal explicitly.
  if(/^для жизни$/.test(a))fields.purpose='self';
  if(/^сдача в аренду$/.test(a))fields.purpose='rent';
  if(/^цель: перепродажа$/.test(a))fields.purpose='resale';
  if(/сколько комнат|количество комнат/.test(q)){if(a==='студия')fields.rooms='0';if(/^[123](?: комнат[аы]?)?$/.test(a))fields.rooms=a[0];}
  if(/когда.*переезд|когда.*въезд|срок.*переезд/.test(q)){if(a==='сейчас')fields.when='ready';if(a==='через год'||a==='в течение года')fields.when='year';if(/гибк/.test(a))fields.when='flexible';}
  if(/цен/.test(q)&&/квартир|верхн/.test(q)&&!(/платеж/.test(q))){const m=a.match(/^до (\d+(?:[.,]\d+)?)\s*(?:млн)?$/);if(m){const value=Number(m[1].replace(',','.'))*1000000;if(value>=1&&value<=1000000000&&Number.isInteger(value))fields.budget=String(value);}}
  const finish={'готовая отделка':'Готовая отделка','white box':'White box','без отделки':'Без отделки','улучшенная отделка':'Улучшенная отделка'}[a];
  if(finish){extra.finish=finish;add('finish');}
  const payment={'ипотека':'Ипотека','собственные средства':'Собственные средства','рассрочка':'Рассрочка'}[a];if(payment&&/оплат|покупк|средств/.test(q))extra.payment=payment;
  if(a==='гардеробная')extra['plan-feature']='Гардеробная';
  if(a==='кухня-гостиная')extra['plan-feature']='Кухня-гостиная';
  if(a==='изолированные комнаты')extra['plan-feature']='Изолированные комнаты';
  if(/вид|окна/.test(q)){const view={'на парк или лес':'На парк или лес','во двор':'Во двор','на город':'На город'}[a];if(view)extra.view=view;}
  return{topics:[...topics],fields,extra};
 }
 // A small deterministic vocabulary for suggested stories, separate from household facts.
 function signals(option){
  const p=propose(option),a=norm(option.label),values=new Set(p.topics);
  if(p.fields.children==='yes'||/^(для детей|с детьми|семья с детьми)$/.test(a)||p.topics.includes('school')&&p.topics.includes('daycare'))values.add('family');
  if(/^(для родителей|родители)$/.test(a))values.add('parents');
  if(/^(есть собака|с собакой|для собаки)$/.test(a))values.add('dog');
  if(/^(тишина и уединение|тишина|уединение)$/.test(a))values.add('quiet');
  if(p.fields.purpose)values.add('purpose:'+p.fields.purpose);
  if(/предчист|white box/.test(a))values.add('finish:prefinish');
  else if(/без отделк/.test(a))values.add('finish:none');
  else if(/чистов|готовая отделка/.test(a))values.add('finish:finished');
  return [...values];
 }
 function defaults({options=[],sources=[],topics=[],blockedTopics=[],children='',purpose='',finish=''}){
  const blocked=new Set(blockedTopics),known=new Set(topics.filter(t=>!blocked.has(t)));
  for(const source of sources){const p=propose(source);for(const s of signals(source)){
   if(p.fields.children&&children&&p.fields.children!==children&&s==='family')continue;
   if(p.fields.purpose&&purpose&&p.fields.purpose!==purpose&&(s==='parents'||s.startsWith('purpose:')))continue;
   if(!blocked.has(s))known.add(s);
  }}
  if(children==='yes'||known.has('school')||known.has('daycare'))known.add('family');
  if(purpose){known.add('purpose:'+purpose);if(purpose==='relative'){known.add('parents');if(!blocked.has('health'))known.add('health');}}
  if(finish)for(const s of signals({label:finish}))if(s.startsWith('finish:'))known.add(s);
  return options.filter(o=>signals(o).some(s=>known.has(s)&&!blocked.has(s))).map(o=>o.value);
 }
 return{propose,defaults};
});
