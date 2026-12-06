/* Branch and commit controls are manager-only; tokens live only in this dialog. */
window.PresenterHistoryDialog=({modal,element,report,prepareRestore,applyRestore})=>{
  const W=PresenterWorkspace,H=PresenterHistory;
  let dialog,body,list,preview,status,token,load,more,restore,fork,confirm,copyName,copyId,selected,tip,page=0,busy=false,timer,selection=0;
  const button=(label,fn)=>{const b=element('button',{type:'button'},label);b.onclick=fn;return b;};
  function lock(value,message=''){
    busy=value;dialog.setAttribute('aria-busy',String(value));
    for(const node of dialog.querySelectorAll('button,input,select'))node.disabled=value;
    for(const node of dialog.querySelectorAll('a')){node.setAttribute('aria-disabled',String(value));node.tabIndex=value?-1:0;}
    if(value){const started=Date.now();status.setAttribute('role','status');status.textContent=message;timer=setInterval(()=>{status.textContent=message+' Прошло '+Math.floor((Date.now()-started)/1000)+' с.';},1000);}
    else{clearInterval(timer);restore.disabled=!selected||!confirm.checked;fork.disabled=!selected;more.disabled=!tip||more.hidden;}
  }
  async function run(fn){if(busy)return;lock(true,'Обращаемся к GitHub…');try{await fn();}catch(error){status.setAttribute('role','alert');status.textContent=error.message;}finally{lock(false);}}
  function progress(message){clearInterval(timer);const started=Date.now();status.textContent=message;timer=setInterval(()=>{status.textContent=message+' Прошло '+Math.floor((Date.now()-started)/1000)+' с.';},1000);}
  async function readRows(reset){await run(async()=>{
    if(reset){selected=undefined;confirm.checked=false;selection++;preview.replaceChildren();list.replaceChildren();tip=undefined;page=0;}
    const result=await H.list(token.value.trim(),page+1,tip);tip=result.head;page=result.page;more.hidden=!result.more;
    for(const row of result.rows){
      const b=button('',()=>choose(row));b.className='history-row';b.dataset.sha=row.sha;
      const date=new Date(row.at),label=row.sha.slice(0,7)+' · '+(Number.isNaN(date.getTime())?'Дата неизвестна':date.toLocaleString('ru-RU'));
      b.append(element('strong',{},row.message),element('span',{},label+' · '+row.author));list.append(b);
    }
    status.textContent=result.rows.length?'Выберите сохранение для просмотра. История зафиксирована на '+tip.slice(0,7)+'.':'Сохранений этого файла пока нет.';
  });}
  async function choose(row){await run(async()=>{
    const ticket=++selection;selected=undefined;confirm.checked=false;preview.replaceChildren();
    const snapshot=await H.snapshot(row.sha,tip,token.value.trim());if(ticket!==selection||!dialog.open)return;
    selected=snapshot;for(const b of list.children)b.setAttribute('aria-pressed',String(b.dataset.sha===row.sha));
    preview.append(element('h3',{},'Выбрано: '+row.sha.slice(0,7)),element('p',{},row.message),element('p',{},'Сохранено '+Object.keys(snapshot.doc.scenes).length+' записей правок и '+Object.keys(snapshot.doc.layout).length+' настроек структуры. Неизмененные слайды используют исходное наполнение сайта.'));
    const a=element('a',{href:'https://github.com/Evgenii42/sales-presenter-demo/commit/'+row.sha,target:'_blank',rel:'noopener noreferrer'},'Открыть коммит ↗');preview.append(a);
    status.textContent='Можно восстановить этот снимок в текущей копии или начать от него новую.';
  });}
  dialog=modal('Ветка и история версий',content=>{
    body=content;body.className='history-body';body.append(element('p',{},'Текущая копия: '+W.title),element('code',{},W.ref),element('p',{},'Здесь история содержания презентации. Восстановление создает новый коммит. Все поздние сохранения остаются доступны.'));
    const switcher=element('div',{class:'history-switcher'}),copies=element('select',{'aria-label':'Рабочая копия'});W.choices.forEach(w=>copies.append(new Option(w.title,w.id)));copies.value=W.id;
    const open=element('a',{href:W.url(W.id),class:'workspace-link'},'Открыть копию');copies.onchange=()=>open.href=W.url(copies.value);switcher.append(copies,open);body.append(switcher,element('p',{},'При переходе локальный черновик остается в своем браузере и своей копии.'));
    body.append(element('label',{},'GitHub-токен (для просмотра необязателен, для записи нужен)'));token=element('input',{type:'password',autocomplete:'off','aria-label':'GitHub-токен истории'});body.append(token);
    load=button('Обновить историю',()=>readRows(true));more=button('Еще сохранения',()=>readRows(false));more.hidden=true;
    list=element('div',{class:'history-list','aria-label':'Сохранения ветки'});preview=element('section',{class:'history-preview','aria-label':'Выбранная версия'});body.append(load,list,more,preview);
    confirm=element('input',{type:'checkbox',id:'history-restore-confirm'});const label=element('label',{class:'history-confirm',for:'history-restore-confirm'});label.append(confirm,document.createTextNode('Заменить содержание текущей копии выбранным снимком. Мой локальный черновик будет сохранен в истории восстановления.'));
    restore=button('Восстановить и опубликовать',()=>run(async()=>{
      if(!confirm.checked)throw Error('Подтвердите замену содержания перед восстановлением.');
      if(!selected)throw Error('Сначала выберите сохранение.');
      const secret=token.value.trim();if(!secret||secret==='8378')throw Error('Для записи нужен полный GitHub-токен.');
      try{progress('Сохраняем текущий черновик для восстановления…');const generation=await prepareRestore();const result=await H.restore(selected,secret,progress);await applyRestore(result,generation);confirm.checked=false;tip=undefined;selected=undefined;preview.replaceChildren();list.replaceChildren();more.hidden=true;const a=element('a',{href:'https://github.com/Evgenii42/sales-presenter-demo/commit/'+result.commit,target:'_blank',rel:'noopener noreferrer'},'Сохранение '+result.commit.slice(0,7)+' ↗');status.replaceChildren(document.createTextNode(result.unchanged?'Этот снимок уже опубликован. ':'Снимок восстановлен новым коммитом. '),a);report('Выбранная версия восстановлена. Можно продолжать редактирование.');}finally{token.value='';}
    }));restore.className='history-restore-action';restore.disabled=true;confirm.onchange=()=>{restore.disabled=busy||!selected||!confirm.checked;};body.append(label,restore);
    const details=element('details'),summary=element('summary',{},'Начать отдельную копию от выбранной версии');details.append(summary,element('p',{},'Будет создана новая рабочая ветка и ссылка на нее. Исходная копия сохранится. Нужен токен владельца.'));
    copyName=element('input',{'aria-label':'Имя новой копии',placeholder:'Имя новой копии',maxlength:100});copyId=element('input',{'aria-label':'ID новой копии',placeholder:'ID: brand-new',maxlength:40});details.append(copyName,copyId);
    fork=button('Создать копию от версии',()=>run(async()=>{
      if(!selected)throw Error('Сначала выберите сохранение.');
      try{const author=await H.fork(selected,copyId.value,copyName.value,token.value.trim(),progress);const a=element('a',{href:W.url(author.id)},'Открыть «'+author.title+'»');status.replaceChildren(document.createTextNode('Копия создана. '),a);copyId.value=author.id;}finally{token.value='';}
    }));fork.disabled=true;details.append(fork);body.append(details);
  },()=>undefined);
  dialog.classList.add('editor-history-dialog');status=dialog.querySelector('[role=status]');dialog.querySelector('.primary').hidden=true;dialog.querySelector('.secondary').textContent='Закрыть';
  dialog.addEventListener('cancel',event=>{if(busy)event.preventDefault();});dialog.addEventListener('close',()=>{selection++;clearInterval(timer);token.value='';});
  dialog.addEventListener('click',event=>{if(busy&&event.target.closest('a')){event.preventDefault();event.stopPropagation();}},true);
  const leave=()=>{clearInterval(timer);token.value='';};addEventListener('pagehide',leave,{once:true});dialog.addEventListener('close',()=>removeEventListener('pagehide',leave));
  dialog.addEventListener('keydown',event=>{if(event.key==='Enter'&&event.target.tagName==='INPUT'){event.preventDefault();event.stopImmediatePropagation();}},true);
  readRows(true);return dialog;
};
