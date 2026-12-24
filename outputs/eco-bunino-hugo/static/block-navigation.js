/* Private manager navigation: a projection of the same plan used by Next. */
(()=>{
 'use strict';
 const host=document.getElementById('block-navigation');if(!host)return;
 const normalize=value=>String(value).toLocaleLowerCase('ru').replace(/ё/g,'е').replace(/[^\p{L}\p{N}]/gu,'');
 const shortNames=new Map([
  ['У дома есть место для вашего отдыха','Итог'],
  ['У дома есть свой характер','Облик дома'],['Что скрывается за фасадом','Устройство'],['Общие пространства тоже становятся частью дома','Общие зоны'],['Примерить квартиру к вашей мебели и привычкам','Параметры'],['Продумать удобство кухни и ванной заранее','Инженерия'],['Закрыть дверь и оставить время для себя','Акустика'],['Понимать расходы на дом до покупки','Расходы'],['Подниматься домой с тем, что нужно каждый день','Лифт'],['Комфорт начинается по дороге к своей двери','Проверка'],
  ['Двор для вашего обычного дня','Двор'],['Во дворе найдется место вашему отдыху','Двор'],['Двор, где всем хорошо','Двор'],
  ['Семейный вечер: играть, гулять, быть рядом','С детьми'],['Движение в своем ритме','Спорт'],['Прогулка, разговор и время для себя','Отдых'],['Прогулка с питомцем и привычные дела','С питомцем'],
  ['Выйти во двор — оказаться в парке','Двор-парк'],['У каждого — свое любимое место','Игровые зоны'],['Папа, мама, я – спортивная семья','Спорт с семьей'],['После ужина — на семейную прогулку','Семейная прогулка'],['Ваш семейный парк приключений','Зоополис'],['Безопасность на каждом шагу','Безопасность'],
  ['Заряжайтесь энергией во дворе','Разминка'],['Аллея для спокойных прогулок и встреч','Аллея'],['За теплыми разговорами — в беседку во дворе','Беседка'],['Площадка для собак — место встречи хвостатых друзей','Площадка для собак'],['На прогулку — с лучшим компаньоном','Прогулка с собакой'],['Все для любимого хвостика','Зоотовары'],
  ['Дорога в будни','Маршруты'],['Свобода выбирать свой путь','На машине'],['Жить у леса, встречаться в центре','Поездки в город'],['Парковка без лишних кругов','Парковка'],['Удобные маршруты начинаются у дома','Транспорт'],['От дома к метро и любимым местам','Метро'],['От «Новомосковской» без пересадок','На метро в город'],['Впереди — новые маршруты','Новые станции'],
  ['Жить рядом с тем, что важно','Инфраструктура'],['Школа № 338 в Эко Бунино','Школа'],['Маленькими шагами — к большим открытиям','Детский сад'],['Прогулка, которая начинается у дома','Прогулки'],['Тренировка и встречи после работы','Тренировки'],['Кофе и покупки между делами','Кофе и покупки'],['Покупки в своем ритме','Магазины'],['Аптечные дела рядом с домом','Аптеки'],['Плановый прием: знать адрес и путь','Поликлиника'],['У выходного может быть свой маршрут','Выходной']
 ].map(([full,short])=>[normalize(full),short]));
 const trailing=new Set(['в','и','с','к','от','по','для','на','без','у','о','об','до','из','после','перед','за','это','как','где','что','ваш','ваша','ваше','вашего','вашему','вашем','свой','своей','своем']);
 function shortTitle(value){
  const text=String(value).replace(/\s+/g,' ').trim(),known=shortNames.get(normalize(text));if(known)return known;if(text.length<=18)return text;
  const words=text.split(/[:.!?]\s|\s[—–]\s/)[0].split(' '),short=[];
  for(const word of words){if([...short,word].join(' ').length>18)break;short.push(word)}
  while(short.length>1&&trailing.has(short.at(-1).toLocaleLowerCase('ru')))short.pop();return short.length?short.join(' '):text;
 }
 let signature='',resize;
 function refresh(){
  const controller=window.PresenterSlideController,model=controller?.navigation();
  host.hidden=!model;if(!model)return;
  const nextSignature=JSON.stringify(model);if(signature===nextSignature)return;signature=nextSignature;
  const focused=host.contains(document.activeElement)?document.activeElement.dataset.blockSlide:null;
  const previousScroll=host.querySelector('nav')?.scrollLeft||0;resize?.disconnect();
  const progress=document.createElement('span');progress.className='block-navigation-progress';progress.textContent=(model.index+1)+'/'+model.slides.length;progress.setAttribute('aria-label','Слайд '+(model.index+1)+' из '+model.slides.length);
  const list=document.createElement('nav');list.setAttribute('aria-label','Слайды выбранной истории');
  for(const [i,slide]of model.slides.entries()){
   const button=document.createElement('button');button.type='button';button.dataset.blockSlide=slide.id;button.className='block-slide';
   button.textContent=(i+1)+'. '+shortTitle(slide.title);button.title=(slide.id===model.next?.id?'Следующий: ':'')+slide.title;button.setAttribute('aria-label',(i+1)+'. '+slide.title);if(slide.id===model.current)button.setAttribute('aria-current','step');
   if(slide.id===model.next?.id)button.dataset.nextSlide='true';
   button.addEventListener('click',()=>window.PresenterSlideController.open(slide.id));list.append(button);
  }
  const footer=document.createElement('span');footer.className='block-navigation-next';footer.id='block-navigation-next';host.setAttribute('aria-describedby',footer.id);
  footer.textContent=model.endLabel||(model.next?'Следующий слайд: '+model.next.title:model.needsChoice?'Выберите историю для продолжения':'Блок завершен');
  const scrollButton=(label,glyph,direction)=>{const button=document.createElement('button');button.type='button';button.className='block-navigation-scroll';button.textContent=glyph;button.title=label;button.setAttribute('aria-label',label);button.hidden=true;button.onclick=()=>list.scrollBy({left:direction*Math.max(120,list.clientWidth*.75),behavior:'smooth'});return button};
  const left=scrollButton('Прокрутить слайды влево','‹',-1),right=scrollButton('Прокрутить слайды вправо','›',1);
  host.replaceChildren(left,list,right,progress,footer);
  if(model.needsChoice){const choose=document.createElement('button');choose.type='button';choose.className='block-navigation-choose secondary';choose.textContent='Выбрать историю';choose.onclick=()=>window.PresenterSlideController.chooseBranch();host.append(choose);}
  const overflow=()=>{const reserved=left.hidden?0:left.offsetWidth+right.offsetWidth+12,needed=list.scrollWidth>list.clientWidth+reserved+1;left.hidden=right.hidden=!needed;left.disabled=list.scrollLeft<1;right.disabled=list.scrollLeft+list.clientWidth>=list.scrollWidth-1;};
  const reveal=()=>{const current=list.querySelector('[aria-current=step]');if(!current)return;const previous=current.previousElementSibling||current,next=current.nextElementSibling||current,start=previous.offsetLeft,end=next.offsetLeft+next.offsetWidth;
   if(end-start<=list.clientWidth){if(start<list.scrollLeft)list.scrollLeft=start;else if(end>list.scrollLeft+list.clientWidth)list.scrollLeft=end-list.clientWidth;}
   else list.scrollLeft=current.offsetLeft-(list.clientWidth-current.offsetWidth)/2;
  };
  list.scrollLeft=previousScroll;overflow();reveal();overflow();list.addEventListener('scroll',overflow,{passive:true});
  resize=new ResizeObserver(()=>{overflow();reveal();overflow()});resize.observe(host);
  if(focused)host.querySelector('[data-block-slide="'+CSS.escape(focused)+'"]')?.focus({preventScroll:true});
 }
 window.PresenterBlockNavigation={refresh};document.addEventListener('presenter:scene',refresh);refresh();
})();
