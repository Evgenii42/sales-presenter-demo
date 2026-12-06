/* Progress reflects completed work; a successful receipt stays open until acknowledged. */
(() => {
  'use strict';
  window.PresenterPublishFeedback=body=>{
    const make=(tag,text,className)=>{const n=document.createElement(tag);if(text)n.textContent=text;if(className)n.className=className;return n;};
    const credentials=[...body.children],steps=make('ol',undefined,'publication-steps'),timer=make('p',undefined,'publication-timer'),receipt=make('div',undefined,'publication-receipt');steps.hidden=true;timer.hidden=true;receipt.hidden=true;
    const titles=['Проверяем актуальную копию','Проверяем и сохраняем файлы','Отправляем изменения','Подтверждаем сохранение'],items=titles.map(text=>{const li=make('li',text);steps.append(li);return li;});body.append(steps,timer,receipt);
    let status,started,ticker,current=0;
    const dialog=()=>body.closest('dialog'),stop=()=>{clearInterval(ticker);ticker=undefined;};
    function stage(index,text){current=index;items.forEach((li,i)=>li.dataset.state=i<index?'done':i===index?'active':'waiting');if(status)status.textContent=text||titles[index];}
    function start(node){stop();status=node;started=Date.now();dialog().dataset.publicationState='pending';dialog().setAttribute('aria-busy','true');dialog().querySelector('.primary').textContent='Публикуем…';status.classList.remove('publication-error');steps.hidden=false;timer.hidden=false;receipt.hidden=true;stage(0,'Проверяем актуальную версию в GitHub…');timer.textContent='Прошло 0 с.';ticker=setInterval(()=>{const seconds=Math.floor((Date.now()-started)/1000);timer.textContent=`Прошло ${seconds} с.`+(seconds>=10?' Сохранение еще выполняется. Дождитесь результата.':'');},1000);}
    function complete(message,sha){stop();items.forEach(li=>li.dataset.state='done');dialog().dataset.publicationState='success';dialog().removeAttribute('aria-busy');dialog().querySelector('h2').textContent='Изменения опубликованы';dialog().querySelector('.primary').textContent='Готово';dialog().querySelector('.secondary').hidden=true;credentials.forEach(n=>n.hidden=true);receipt.replaceChildren(make('p',message));if(/^[a-f0-9]{40}$/i.test(sha||'')){const a=make('a','Посмотреть сохраненную версию ↗');a.href='https://github.com/Evgenii42/sales-presenter-demo/commit/'+sha;a.target='_blank';a.rel='noopener';receipt.append(a);}receipt.hidden=false;timer.textContent=`Сохранено за ${Math.max(1,Math.ceil((Date.now()-started)/1000))} с.`;status.textContent='Готово. Версия сохранена в GitHub.';}
    function fail(error){stop();if(!status)return;dialog().dataset.publicationState='error';dialog().removeAttribute('aria-busy');items[current].dataset.state='error';status.classList.add('publication-error');timer.textContent='Локальный черновик сохранен. Можно повторить публикацию.';dialog().querySelector('.primary').textContent='Повторить';}
    async function request(url,options={},timeout=45000){try{return await fetch(url,{...options,signal:AbortSignal.timeout(timeout)});}catch(error){throw Error(error.name==='TimeoutError'||error.name==='AbortError'?'GitHub не ответил вовремя. Результат отправки пока не подтвержден. Локальный черновик сохранен; повтор проверит, были ли эти правки уже записаны.':'Не удалось получить ответ GitHub. Результат отправки пока не подтвержден. Локальный черновик сохранен.');}}
    async function json(response){try{return await response.json();}catch{throw Error('Ответ GitHub получен не полностью. Результат отправки пока не подтвержден. Локальный черновик сохранен.');}}
    return{start,stage,complete,fail,request,json,close:stop};
  };
})();
