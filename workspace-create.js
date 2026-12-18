/* Credentials are requested for one creation attempt, never read from the merge form. */
(() => {
  'use strict';
  const make=(tag,text,className)=>{const n=document.createElement(tag);if(text)n.textContent=text;if(className)n.className=className;return n;};
  window.PresenterWorkspaceCreation={open({author,onCreated,onClose}){
    const dialog=make('dialog',undefined,'workspace-token-dialog'),heading=make('h2','Создать рабочую копию'),description=make('p',`Редактор: ${author.title}. ID для ссылки: ${author.id}.`),form=make('form'),label=make('label','Токен GitHub владельца'),input=make('input'),status=make('p','Вставьте токен и нажмите «Создать копию».','creation-status'),timer=make('p',undefined,'hint'),steps=make('ol',undefined,'creation-steps'),actions=make('div',undefined,'actions'),cancel=make('button','Отмена','secondary'),submit=make('button','Создать копию'),result=make('div',undefined,'creation-result');
    heading.id='workspace-create-heading';dialog.setAttribute('aria-labelledby',heading.id);input.type='password';input.autocomplete='off';input.spellcheck=false;input.setAttribute('aria-label','GitHub-токен для создания');input.placeholder='Полное значение токена';status.setAttribute('role','status');status.setAttribute('aria-live','polite');cancel.type='button';submit.type='submit';label.append(input);
    const items=['Проверяем доступ и ID','Создаем рабочую копию','Добавляем в список редакторов'].map(text=>{const li=make('li',text);steps.append(li);return li;});steps.hidden=true;
    form.append(label,make('p','Нужен токен с Contents: Read and write для sales-presenter-demo. Код 8378 здесь не подходит. Токен используется для этой операции и не сохраняется.','hint'),steps,status,timer,result,actions);actions.append(cancel,submit);dialog.append(heading,description,form);
    let pending=false,complete=false,ticker,started,currentStep=0;
    const stop=()=>{clearInterval(ticker);ticker=undefined;};
    function progress({step,text}){currentStep=step;status.textContent=text;items.forEach((li,i)=>li.dataset.state=i<step?'done':i===step?'active':'waiting');}
    function link(author,text){const a=make('a',text);a.href=PresenterWorkspace.url(author.id);a.target='_blank';a.rel='noopener';return a;}
    cancel.onclick=()=>dialog.close();dialog.addEventListener('cancel',e=>{if(pending)e.preventDefault();});
    dialog.addEventListener('close',()=>{stop();input.value='';dialog.remove();onClose?.();});
    form.onsubmit=async e=>{
      e.preventDefault();if(pending)return;if(complete){dialog.close();return;}
      const token=input.value.trim();if(!token||token==='8378'){status.textContent=token==='8378'?'8378 открывает редактор. Здесь нужно полное значение GitHub-токена.':'Вставьте полное значение токена GitHub владельца.';input.focus();return;}
      pending=true;input.disabled=true;cancel.disabled=true;submit.disabled=true;submit.textContent='Создаем…';dialog.setAttribute('aria-busy','true');steps.hidden=false;result.replaceChildren();status.setAttribute('role','status');started=Date.now();progress({step:0,text:'Запрос отправляется в GitHub…'});timer.textContent='Прошло 0 с.';
      ticker=setInterval(()=>{const elapsed=Math.floor((Date.now()-started)/1000);timer.textContent=`Прошло ${elapsed} с.`+(elapsed>=10?' GitHub отвечает дольше обычного. Дождитесь результата.':'');},1000);
      try{
        const created=await PresenterTeam.register(author.id,author.title,token,progress);complete=true;status.textContent='Готово. Рабочая копия создана.';timer.textContent='Ссылка готова: ее можно открыть или передать коллеге.';result.append(link(created,'Открыть рабочую копию ↗'));input.value='';label.hidden=true;form.querySelector('.hint').hidden=true;steps.hidden=true;cancel.hidden=true;submit.textContent='Готово';try{onCreated?.(created);}catch{timer.textContent='Копия создана. Ссылка работает; обновите страницу для обновления списка.';}
      }catch(error){
        status.setAttribute('role','alert');status.textContent=error.message;items[currentStep]?.setAttribute('data-state','error');timer.textContent='Имя и ID сохранены в форме. Можно исправить токен и повторить с тем же ID.';submit.textContent='Повторить создание';if(error.author)result.append(link(error.author,'Открыть существующую копию ↗'));
      }finally{stop();pending=false;input.value='';input.disabled=false;cancel.disabled=false;submit.disabled=false;dialog.removeAttribute('aria-busy');}
    };
    document.body.append(dialog);dialog.showModal();input.focus();return dialog;
  }};
})();
