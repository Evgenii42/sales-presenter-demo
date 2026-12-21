/* Local manager-only disclosure state. Never changes authored content, needs or playback. */
(async()=>{
 if(document.body.dataset.role!=='manager')return;
 await window.PresenterWorkspace?.ready;
 const host=document.querySelector('.tools-fields');if(!host)return;
 const storageKey=window.PresenterWorkspace?.key('samolet.manager.panels.v1')||'samolet.manager.panels.v1';let saved={};try{saved=JSON.parse(localStorage.getItem(storageKey)||'{}');if(!saved||typeof saved!=='object'||Array.isArray(saved))saved={}}catch{saved={}}
 const store=(key,value)=>{saved[key]=Boolean(value);try{localStorage.setItem(storageKey,JSON.stringify(saved))}catch{/* Disclosure remains usable without local storage. */}};
 const names={'media-controls':'Видео','needs-card':'Потребности клиента','intake-fields':'Запрос клиента','company-map-controls':'Карта проектов','catalog-filters':'Параметры подбора','selection-fields':'Сравнение квартир','meeting-selection':'Кандидаты и следующий шаг'};
 function title(card){if(card.classList.contains('cue-card'))return'Реплика менеджера';return names[card.id]||card.querySelector('h2,h3,legend,summary')?.textContent.trim()||card.getAttribute('aria-label')||'Параметры';}
 const initialized=new WeakSet();
 function scan(){for(const[index,card]of [...host.children].entries()){
  if(initialized.has(card)||!card.matches('div,section,fieldset,details,form,article'))continue;initialized.add(card);const key=card.id||'manager-card-'+index;
  if(card.matches('details')){if(typeof saved[key]==='boolean')card.open=!saved[key];card.querySelector(':scope>summary')?.addEventListener('click',event=>{if(!document.body.classList.contains('editor-on')&&!event.target.closest('button,a,input,select,textarea'))store(key,card.open)});card.addEventListener('toggle',()=>{if(!document.body.classList.contains('editor-on'))store(key,!card.open)});continue;}
  const label=document.createElement('p');label.className='manager-collapse-label';label.textContent=title(card);
  const toggle=document.createElement('button');toggle.type='button';toggle.className='manager-collapse-toggle';toggle.innerHTML='<svg viewBox="0 0 20 20" aria-hidden="true"><path d="m4 13 6-6 6 6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const set=collapsed=>{card.dataset.managerCollapsed=String(collapsed);toggle.setAttribute('aria-expanded',String(!collapsed));toggle.setAttribute('aria-label',(collapsed?'Развернуть: ':'Свернуть: ')+title(card));label.textContent=title(card)};
  toggle.addEventListener('click',()=>{if(document.body.classList.contains('editor-on'))return;const collapsed=card.dataset.managerCollapsed!=='true';set(collapsed);store(key,collapsed)});label.addEventListener('click',()=>toggle.click());card.classList.add('manager-collapsible');card.prepend(label);card.append(toggle);set(saved[key]===true);
 }}
 scan();new MutationObserver(scan).observe(host,{childList:true});
})();
