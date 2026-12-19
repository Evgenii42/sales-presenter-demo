/* Private manager navigation: a projection of the same plan used by Next. */
(()=>{
 'use strict';
 const host=document.getElementById('block-navigation');if(!host)return;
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
   button.textContent=(i+1)+'. '+slide.title;button.title=(slide.id===model.next?.id?'Следующий: ':'')+slide.title;button.setAttribute('aria-label',(i+1)+'. '+slide.title);if(slide.id===model.current)button.setAttribute('aria-current','step');
   if(slide.id===model.next?.id)button.dataset.nextSlide='true';
   button.addEventListener('click',()=>window.PresenterSlideController.open(slide.id));list.append(button);
  }
  const footer=document.createElement('span');footer.className='block-navigation-next';footer.id='block-navigation-next';host.setAttribute('aria-describedby',footer.id);
  footer.textContent=model.next?'Следующий слайд: '+model.next.title:model.needsChoice?'Выберите историю для продолжения':'Блок завершен';
  const scrollButton=(label,glyph,direction)=>{const button=document.createElement('button');button.type='button';button.className='block-navigation-scroll';button.textContent=glyph;button.title=label;button.setAttribute('aria-label',label);button.hidden=true;button.onclick=()=>list.scrollBy({left:direction*Math.max(120,list.clientWidth*.75),behavior:'smooth'});return button};
  const left=scrollButton('Прокрутить слайды влево','‹',-1),right=scrollButton('Прокрутить слайды вправо','›',1);
  host.replaceChildren(left,list,right,progress,footer);
  if(model.needsChoice){const choose=document.createElement('button');choose.type='button';choose.className='block-navigation-choose secondary';choose.textContent='Выбрать историю';choose.onclick=()=>window.PresenterSlideController.chooseBranch();host.append(choose);}
  const overflow=()=>{const reserved=left.hidden?0:left.offsetWidth+right.offsetWidth+12,needed=list.scrollWidth>list.clientWidth+reserved+1;left.hidden=right.hidden=!needed;left.disabled=list.scrollLeft<1;right.disabled=list.scrollLeft+list.clientWidth>=list.scrollWidth-1;};
  const reveal=()=>{const current=list.querySelector('[aria-current=step]');if(!current)return;const start=current.offsetLeft,end=start+current.offsetWidth;if(start<list.scrollLeft)list.scrollLeft=start;else if(end>list.scrollLeft+list.clientWidth)list.scrollLeft=end-list.clientWidth;};
  list.scrollLeft=previousScroll;overflow();reveal();overflow();list.addEventListener('scroll',overflow,{passive:true});
  resize=new ResizeObserver(()=>{overflow();reveal();overflow()});resize.observe(host);
  if(focused)host.querySelector('[data-block-slide="'+CSS.escape(focused)+'"]')?.focus({preventScroll:true});
 }
 window.PresenterBlockNavigation={refresh};document.addEventListener('presenter:scene',refresh);refresh();
})();
