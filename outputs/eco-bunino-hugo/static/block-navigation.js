/* Private manager navigation: a projection of the same plan used by Next. */
(()=>{
 'use strict';
 const host=document.getElementById('block-navigation');if(!host)return;
 let signature='';
 function refresh(){
  const controller=window.PresenterSlideController,model=controller?.navigation();
  host.hidden=!model;if(!model)return;
  const nextSignature=JSON.stringify(model);if(signature===nextSignature)return;signature=nextSignature;
  const focused=host.contains(document.activeElement)?document.activeElement.dataset.blockSlide:null;
  const header=document.createElement('div');header.className='block-navigation-heading';
  const title=document.createElement('strong');title.textContent='Слайды блока';
  const progress=document.createElement('span');progress.textContent=(model.index+1)+' из '+model.slides.length;header.append(title,progress);
  const list=document.createElement('nav');list.setAttribute('aria-label','Слайды выбранной истории');
  for(const [i,slide]of model.slides.entries()){
   const button=document.createElement('button');button.type='button';button.dataset.blockSlide=slide.id;button.className='block-slide';
   button.textContent=(i+1)+'. '+slide.title;button.title=slide.title;if(slide.id===model.current)button.setAttribute('aria-current','step');
   if(slide.id===model.next?.id)button.dataset.nextSlide='true';
   button.addEventListener('click',()=>controller.open(slide.id));list.append(button);
  }
  const footer=document.createElement('div');footer.className='block-navigation-next';
  footer.textContent=model.next?'Следующий слайд: '+model.next.title:model.needsChoice?'Выберите историю для продолжения':'Блок завершен';
  if(model.needsChoice){const choose=document.createElement('button');choose.type='button';choose.className='secondary';choose.textContent='Выбрать историю';choose.onclick=()=>controller.chooseBranch();footer.append(choose);}
  host.replaceChildren(header,list,footer);
  if(focused)host.querySelector('[data-block-slide="'+CSS.escape(focused)+'"]')?.focus({preventScroll:true});
 }
 window.PresenterBlockNavigation={refresh};document.addEventListener('presenter:scene',refresh);refresh();
})();
