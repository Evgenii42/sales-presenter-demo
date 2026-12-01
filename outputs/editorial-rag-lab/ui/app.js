const $=id=>document.getElementById(id);
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let briefs=[],corpus=[],selected=null,meta;
const dataset=()=>$('dataset').value;
const endpoint=url=>url+(url.includes('?')?'&':'?')+'dataset='+encodeURIComponent(dataset());
const api=async url=>{const r=await fetch(endpoint(url));if(!r.ok)throw new Error('Запрос не выполнен');return r.json()};
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('active',x===b));
 document.querySelectorAll('.tab').forEach(x=>x.classList.toggle('hidden',x.id!==b.dataset.tab));
});
function card(c){
 const kind={method:'Прием',public_example:'Опубликованный фрагмент',source_analysis:'Разбор источника',original_demo:'Новый учебный пример',preferred_example:'Предпочтение пользователя',before_after:'Правка до / после'}[c.kind]||c.kind;
 const role=c.retrievable_as_copy?'Образец для генерации':'Для редактора';
 const source=c.source.startsWith('https://')?`<a target="_blank" rel="noopener" href="${esc(c.source)}">Источник ↗</a>`:c.kind==='original_demo'?'Авторский пример проекта':'Обратная связь проекта';
 return `<article class="card"><span class="tag">${esc(c.id)} · ${esc(kind)}</span><h3>${esc(c.title)}</h3><p class="small">${role}</p>${c.before?`<p class="small">До: ${esc(c.before)}</p>`:''}${c.example?`<blockquote>${esc(c.example)}</blockquote>`:''}<p>${esc(c.analysis)}</p>${c.copy?.captions?`<div class="captions">${c.copy.captions.map(x=>`<div class="caption">${esc(x)}</div>`).join('')}</div>`:''}<div class="limit">${esc(c.limits)}</div><p class="small">${source} · ${esc(c.status)}</p></article>`;
}
function library(){const q=$('filter').value.toLowerCase(),kind=$('kind').value;$('cards').innerHTML=corpus.filter(c=>(!kind||c.kind===kind)&&JSON.stringify(c).toLowerCase().includes(q)).map(card).join('')}
async function compare(){
 selected=null;$('save').disabled=true;$('toast').textContent='';
 const b=briefs.find(x=>x.id===$('brief').value);if(!b)return;
 $('brief-text').textContent=b.brief;
 const vs=await api(`/api/compare?id=${b.id}&rep=${$('rep').value}&reveal=${$('reveal').checked}&group=${$('group').value}`);
 $('variants').style.setProperty('--cols',Math.max(1,Math.min(3,vs.length)));
 $('variants').innerHTML=vs.map(v=>`<article class="variant" data-key="${v.key}"><span class="tag">Вариант ${v.label}${v.mode?' · '+esc(v.mode):''}</span><h3>${esc(v.answer.title)}</h3><div class="copy">${esc(v.answer.text)}</div><div class="captions">${v.answer.captions.map(x=>`<div class="caption">${esc(x)}</div>`).join('')}</div><div class="cue"><b>Реплика или действие менеджера</b><br>${esc(v.answer.manager_cue)}</div><button class="select" data-select="${v.key}">Выбрать ${v.label}</button></article>`).join('')||'<div class="panel">Варианты этого повторения еще готовятся.</div>';
 document.querySelectorAll('[data-select]').forEach(b=>b.onclick=()=>choose(b.dataset.select));
}
function choose(key){selected=key;$('save').disabled=false;document.querySelectorAll('.variant').forEach(x=>x.classList.toggle('selected',x.dataset.key===key));$('toast').textContent=key==='tie'?'Отмечено равенство':''}
function report(s){
 if(s?.research_snapshot){
  const rows=s.groups.map(g=>{const cases=s.rows.filter(r=>r.arm===g.arm&&r.reviewer===g.reviewer);return `<tr><td>${esc(g.model.split('/').pop())}</td><td>${esc(s.armNames[g.arm]||g.arm)}</td><td><b>${g.mean.toFixed(2)}</b></td><td>${g.minimum}</td><td>${cases.filter(r=>r.total>=90&&!r.hard_fail).length} / ${g.rated}</td><td>${esc(s.formalByArm?.[g.arm]||'не проверено')}</td><td>${g.critical_flags}</td><td>${g.preferred} / ${g.rated}</td></tr>`;}).join('');
  const extra=s.extraGroups?`<details><summary>Дополнительное мнение Gemini через n8n</summary><p>Добавлено после первого ревью. Обе оцениваемые версии написаны Kimi; исходный порог DeepSeek и GLM не заменяется третьим голосом.</p>${s.extraGroups.map(g=>`<p>${esc(s.armNames[g.arm])}: <b>${g.mean.toFixed(2)}</b> / 100; минимум ${g.minimum}; критических флагов ${g.critical_flags}.</p>`).join('')}</details>`:'';
  return `<p>${esc(s.description)}</p><p class="notice">Исходная процедура оценки: русский язык 25, конкретность 20, польза 20, связность 15, вводные 10, пригодность для показа и речи 10. Смена процедуры оценки сюда не включена. Рецензенты не видят модели автора и целевой балл.</p><table class="scoretable"><thead><tr><th>Рецензент</th><th>Версия</th><th>Средний балл</th><th>Минимум</th><th>Сцен 90+</th><th>Формат</th><th>Критических флагов</th><th>Предпочтений</th></tr></thead><tbody>${rows}</tbody></table>${extra}<p><b>${s.acceptanceSet?'Новые задания на момент первого ревью':'Разработка на уже использованных заданиях: не независимая приемка'}.</b></p><p class="notice">Средние разных наборов и процедур не складываются. Буквы перемешаны; равенство не засчитывается как победа. Баллы не подтверждают рост конверсии, готовность всей встречи или соответствие меток реальным изображениям.</p>`;
 }
 if(!s)return '<p>Оценки новой версии готовятся. Первый эксперимент доступен в списке версий.</p>';
 if(s.validation_v4){
  const table=protocol=>{
   const gs=s.groups.filter(g=>g.protocol===protocol);
   return `<table class="scoretable"><thead><tr><th>Рецензент</th><th>Процесс</th><th>Средний балл</th><th>Оценок</th><th>Критических флагов</th><th>Предпочтений</th></tr></thead><tbody>${gs.map(g=>`<tr><td>${esc(g.model.split('/').pop())}${g.acceptance_reviewer?'':' · дополнительный'}</td><td>${g.arm==='baseline'?'Прежний Gemini':'Kimi · R1'}</td><td><b>${g.mean.toFixed(2)}</b> / 100</td><td>${g.rated}</td><td>${g.critical_flags}</td><td>${g.preferred} / ${g.rated}</td></tr>`).join('')}</tbody></table>`;
  };
  return `<p>Шесть новых заданий K01–K06. Сравниваем сохраненный процесс Gemini с инструкцией R1 для Kimi. Авторы не получали результаты приемки этих заданий для доработки.</p><h3>Сначала основания, затем баллы</h3><p class="notice">Шесть прежних критериев и те же максимумы. Рецензент сначала называет наблюдаемые достоинства и недостатки с цитатами. Это изменение процедуры оценки; рост ее чисел сам по себе не является улучшением текста.</p>${table('evidence')}<p>Порог двух приемочных моделей: <b>${s.gates.evidence?'пройден по этой процедуре':'не пройден'}</b>.</p><p class="notice">У DeepSeek и GLM по два повтора оценки: 12 оценок означают 6 текстов × 2, а не 12 независимых историй. Kimi оценивает один раз; его голос дополнительный, поскольку автор того же семейства.</p><details><summary>Исходная процедура оценки для сопоставимости</summary>${table('legacy')}<p>Порог исходной процедуры: ${s.gates.legacy?'пройден':'не пройден'}. Две процедуры не усредняются.</p></details><p class="notice">Формальные ограничения проверены отдельно. Численный порог не означает человеческую приемку, проверку изображения или рост конверсии. В описаниях учебных планов нет обещаний характеристик лотов Эко Бунино.</p>`;
 }
 if(s.groups){
  const names={previous_manual:'Предыдущий процесс',guide:'Gemini · руководство',rag:'Gemini · руководство и RAG',refined:'Gemini · редакторская версия',acceptance:'Gemini · после двух ревью',baseline:'Gemini · прежний процесс',candidate:'Gemini · план сцены и смысловая проверка'};
  const rows=s.groups.map(g=>`<tr><td>${esc(g.reviewer.split('/').pop())}</td><td>${esc(names[g.mode]||g.mode)}</td><td><b>${g.mean.toFixed(2)}</b> / 100</td><td>${g.rated}</td><td>${g.critical_flags}</td><td>${g.ready} / ${g.rated}</td></tr>`).join('');
  const extra=s.refinedOnly?'':(meta.refinedSummary?.groups?`<h3>Редакторская версия</h3>${report({...meta.refinedSummary,refinedOnly:true})}`:'')+(meta.acceptanceSummary?.groups?`<h3>После двух внешних ревью</h3>${report({...meta.acceptanceSummary,refinedOnly:true})}`:'');
  return `<p class="notice">Слепое внешнее ревью через OpenCode / Together AI. Рецензентам не сообщали целевой балл. Генератор Gemini 3.8 Flash вызван через n8n, Google account 2. Один прогон; оценки разных рецензентов показаны отдельно.</p><table class="scoretable"><thead><tr><th>Рецензент</th><th>Вариант</th><th>Средний балл</th><th>Оценено</th><th>Критических флагов</th><th>Годится с малыми правками</th></tr></thead><tbody>${rows}</tbody></table><p class="notice">Баллы оценивают текст, а не конверсию. Исходные и новые брифы нельзя складывать в независимые повторения. Уточнение после замечаний оценивается отдельно от первой версии.</p>${s.refinedOnly?'':extra}`;
 }
 const n=s.comparisons||24;
 const score=x=>typeof x==='number'?x.toLocaleString('ru-RU',{minimumFractionDigits:2,maximumFractionDigits:2}):'Ожидается';
 return `<p>${esc(s.conclusion)}</p><p class="notice">Генератор: ${esc(s.generator)}. Автоматический редактор: ${esc(s.reviewer||'GLM 5.3 Flash')}. Оценки по шкале 100 баллов; это предварительное мнение модели.</p><table class="scoretable"><thead><tr><th>Подготовка текста</th><th>Средняя оценка</th><th>Предпочтений из ${n}</th><th>Проверка объема</th></tr></thead><tbody>${s.modes.map(m=>`<tr><td>${esc(m.name)}</td><td><b>${score(m.automatic_mean)}</b></td><td>${m.automatic_preferred}</td><td>${m.formal_checks.words_ok} / ${m.outputs}</td></tr>`).join('')}</tbody></table>${s.retrieval?.author_precision_at_3!==undefined?`<p>Авторская оценка релевантности подборки: ${Math.round(s.retrieval.author_precision_at_3*100)}%. Это не оценка качества текста.</p>`:''}<details><summary>Ограничения сравнения</summary><ul>${s.notes.map(n=>`<li>${esc(n)}</li>`).join('')}</ul></details>`;
}
async function load(){
 const previous=$('brief').value;
 [briefs,meta]=await Promise.all([api('/api/briefs'),api('/api/meta')]);
 $('brief-count').textContent=briefs.length;
 corpus=(await api('/api/corpus')).cards;$('count').textContent=corpus.length;
 $('runs').textContent=meta.runs.reduce((n,x)=>n+x.answers,0);
 $('group').disabled=!dataset().startsWith('v3-')||dataset()==='v3-fresh';
 const newest=dataset().startsWith('v3-')||dataset().startsWith('v4-')||meta.research;
 const expected=meta.expectedRuns??(dataset()==='v1'?8:newest?2:4);
 $('rep').querySelector('option[value="2"]').disabled=newest;
 if(newest)$('rep').value='1';
 $('status').textContent=meta.runs.length===expected&&meta.runs.every(x=>x.complete)?'Генерации готовы':'Версия дополняется';
 $('engine').textContent=meta.index?.pgvector?'PGlite · pgvector '+meta.index.pgvector:'PostgreSQL · pgvector';
 $('brief').innerHTML=briefs.map(b=>`<option value="${b.id}">${b.id} · ${esc(b.title)}</option>`).join('');
 if(briefs.some(x=>x.id===previous))$('brief').value=previous;
 library();await compare();$('report-content').innerHTML=report(meta.summary);
 const facts=await api('/api/fact-filters');$('fact-content').innerHTML=factReport(facts);
}
function factReport(data){
 if(!data?.results?.length)return '<p>Контрольные прогоны еще не подготовлены.</p>';
 const tables=['v13','v14'].map(version=>{const rows=data.results.filter(x=>x.version===version);return `<h3>${version==='v13'?'Сначала основания, затем решение':'Цитаты из заданного источника и правило закрытых значений'}</h3><table class="facttable"><thead><tr><th>Модель</th><th>Решение модели</th><th>Ошибок цитирования</th><th>Результат всей проверки</th><th>Автоматических решений</th><th>Ошибочно пропущенных нарушений</th><th>Ложных блоков</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${esc(r.model)}</td><td>${r.model_correct} / ${r.cases}</td><td>${r.quote_failures}</td><td>${r.derived_correct??r.safe_correct} / ${r.cases}</td><td>${r.automatic_coverage} / ${r.cases}</td><td>${r.unsafe_auto_allows}</td><td>${r.rows.filter(c=>c.expected==='allow'&&(c.derived_action??c.safe_action)==='block').length}</td></tr>`).join('')}</tbody></table>`;}).join('');
 return `<h2>Контроль фактов без баллов за стиль</h2><p>Восемь искусственных ситуаций: число комнат, дорога, роль покупателя и закрытый бюджет. Значения и персонажи вымышлены. Ожидаемые решения заданы автором эксперимента, это не оценки проектной команды.</p><p class="notice">7 из 8 верных решений и 7 ошибок цитирования могут встретиться одновременно. Корректная ссылка не доказывает вывод. Итог кодового правила показан отдельно от ответа модели; передача человеку не считается автоматическим правильным решением. Эти числа не означают 90 из 100 за русский текст.</p>${tables}<details><summary>Посмотреть восемь контрольных ситуаций</summary>${(data.controls?.cases||[]).map(c=>`<article class="brief"><b>${esc(c.id)} · ожидается ${esc(c.expected)}</b><p>Источник: ${esc(c.source)}</p><p>Клиентский текст: ${esc(c.public)}</p>${c.private_notes?`<p class="small">Закрытая заметка: ${esc(c.private_notes)}</p>`:''}</article>`).join('')}</details><p class="notice">Последняя инженерная версия использует те же случаи. Нужен новый набор для независимой проверки. Поиск сейчас выбирает из 24 авторских клиентских примеров; все 67 карточек базы не равны готовым образцам для генерации.</p>`;
}
for(const id of ['brief','rep','reveal','group'])$(id).onchange=()=>compare().catch(e=>alert(e.message));
$('dataset').onchange=()=>load().catch(e=>alert(e.message));
for(const id of ['filter','kind'])$(id).oninput=library;
$('tie').onclick=()=>choose('tie');
$('save').onclick=async()=>{
 const r=await fetch(endpoint('/api/review'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({brief_id:$('brief').value,rep:Number($('rep').value),preferred_key:selected,comment:$('comment').value})});
 if(r.ok){$('toast').textContent='Сохранено';$('comment').value=''}else $('toast').textContent='Не удалось сохранить';
};
$('search-button').onclick=async()=>{
 const button=$('search-button');button.disabled=true;button.textContent='Ищем…';
 try{const r=await api('/api/search?q='+encodeURIComponent($('query').value)+'&format='+encodeURIComponent($('search-format').value));$('search-results').innerHTML=r.selected.map(x=>card(x.card)).join('')||'<div class="panel">Подходящих образцов нет. Можно продолжить по брифу без дополнительных примеров.</div>'}
 catch(e){$('search-results').textContent=e.message}finally{button.disabled=false;button.textContent='Найти примеры'}
};
load().catch(e=>{$('status').textContent='Ошибка загрузки';$('variants').textContent=e.message});
