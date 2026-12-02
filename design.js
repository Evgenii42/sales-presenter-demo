/* Presentation shell only. Existing controllers own all sales state and answers. */
(() => {
  'use strict';
  if (document.body.dataset.role !== 'manager') return;
  const menu = document.getElementById('presentation-menu');
  const rehearsal = document.querySelector('.rehearsal');
  const slot = document.getElementById('rehearsal-slot');
  if (rehearsal && slot) slot.append(rehearsal);
  function labelChapters() {
    const labels = {P01:['Презентация','Самолет и ваш запрос'],U01:['Первый вариант','От запроса к проверке'],U05:['Обычный день','Дорога, двор и вход'],U09:['Жизнь дома','Вечер, работа и вещи'],U13:['Переезд и расходы','Даты, деньги и планы'],U17:['Выбор','Критерии и подбор']};
    document.querySelectorAll('#chapters .chapter').forEach((el,i) => {
      if (el.dataset.storyStage) return;
      const label = labels[el.dataset.chapter];
      if (!label) return;
      if (!el.querySelector('b').hasAttribute('data-editor-field')) el.querySelector('b').textContent = label[0];
      if (!el.querySelector('small').hasAttribute('data-editor-field')) el.querySelector('small').textContent = label[1];
      el.querySelector('.chapter-number').textContent = `${i}.`;
    });
  }
  labelChapters();
  // The account flow can create the chapter buttons after this script loads.
  new MutationObserver(labelChapters).observe(document.getElementById('chapters'), {childList:true});
  const sceneMenu = document.getElementById('scene-menu');
  const segmented = ['quick-children', 'lead-children', 'children', 'work'].map(id => {
    const select = document.getElementById(id);
    const group = document.createElement('div');group.className='segmented';
    group.setAttribute('role','group');group.setAttribute('aria-label',document.querySelector(`label[for="${id}"]`).textContent);
    select.classList.add('sr-only');select.tabIndex=-1;select.after(group);
    const sync = () => group.querySelectorAll('button').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.value===select.value)));
    for (const option of select.options) {
      const button=document.createElement('button');button.type='button';button.textContent=option.value ? option.text : 'Пока не знаю';button.dataset.value=option.value;
      button.addEventListener('click',()=>{select.value=option.value;select.dispatchEvent(new Event('change',{bubbles:true}));sync();});group.append(button);
    }
    select.addEventListener('change',sync);sync();return sync;
  });
  document.addEventListener('presenter:scene',()=>segmented.forEach(sync=>sync()));
  document.addEventListener('pointerdown', event => {
    if (sceneMenu.open && !sceneMenu.contains(event.target)) sceneMenu.open=false;
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && sceneMenu.open) {sceneMenu.open=false;sceneMenu.querySelector('summary').focus();}
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  const divider = document.getElementById('pane-divider');
  const panel = document.querySelector('.panel');
  if (!divider || !panel) return;
  const storageKey = 'samolet.presenter.manager-width';
  let ratio = 50;
  function apply(value) {
    const width = panel.getBoundingClientRect().width - 8;
    if (width <= 0) return;
    const minimum = Math.max(33, Math.min(50, 460 / width * 100));
    ratio = Math.max(minimum, Math.min(100 - minimum, value));
    panel.style.setProperty('--manager-width', `${(width * ratio / 100).toFixed(2)}px`);
    divider.setAttribute('aria-valuemin', String(Math.ceil(minimum)));
    divider.setAttribute('aria-valuemax', String(Math.floor(100 - minimum)));
    divider.setAttribute('aria-valuenow', String(Math.round(ratio)));
    divider.setAttribute('aria-valuetext', `Панель менеджера ${Math.round(ratio)} процентов`);
  }
  function save() { try { localStorage.setItem(storageKey, String(ratio)); } catch (_) { /* Private browsing can deny storage. */ } }
  try { const saved = Number(localStorage.getItem(storageKey)); if (Number.isFinite(saved) && saved >= 33 && saved <= 67) ratio = saved; } catch (_) { /* Use default split. */ }
  let dragging = false;
  let resizeFrame = null;
  let pendingRatio;
  function flushResize() {
    resizeFrame = null;
    if (pendingRatio !== undefined) { apply(pendingRatio); pendingRatio = undefined; }
  }
  divider.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
    dragging = true;
    divider.setPointerCapture(event.pointerId);
    document.body.classList.add('resizing');
    event.preventDefault();
  });
  divider.addEventListener('pointermove', event => {
    if (!dragging) return;
    const bounds = panel.getBoundingClientRect();
    pendingRatio = (event.clientX - bounds.left) / (bounds.width - 8) * 100;
    if (resizeFrame === null) resizeFrame = requestAnimationFrame(flushResize);
  });
  function endDrag() {
    if (resizeFrame !== null) cancelAnimationFrame(resizeFrame);
    flushResize();
    dragging = false; document.body.classList.remove('resizing'); save();
  }
  divider.addEventListener('pointerup', endDrag);
  divider.addEventListener('pointercancel', endDrag);
  divider.addEventListener('lostpointercapture', () => { if (dragging) endDrag(); });
  divider.addEventListener('keydown', event => {
    let next;
    if (event.key === 'ArrowLeft') next = ratio - 2;
    if (event.key === 'ArrowRight') next = ratio + 2;
    if (event.key === 'Home') next = 33;
    if (event.key === 'End') next = 67;
    if (next === undefined) return;
    event.preventDefault(); apply(next); save();
  });
  divider.addEventListener('dblclick', () => { apply(50); save(); });
  new ResizeObserver(() => apply(ratio)).observe(panel);
  apply(ratio);
})();
