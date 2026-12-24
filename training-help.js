/* Private manager training. It never writes presentation state or author data. */
(() => {
  'use strict';
  const W = window.PresenterWorkspace;
  if (!W || document.body.dataset.role !== 'manager') return;
  W.ready.then(() => {
    if (!W.valid || W.id !== 'evgeniiz') return;
    if (document.getElementById('training-help-button')) return;
    const node = (tag, cls, text) => {
      const el = document.createElement(tag);
      if (cls) el.className = cls;
      if (text !== undefined) el.textContent = text;
      return el;
    };
    const button = node('button', 'training-help-button', '?');
    button.id = 'training-help-button'; button.type = 'button';
    button.title = 'Обучение и примеры'; button.setAttribute('aria-label', button.title);
    button.setAttribute('aria-haspopup', 'dialog');
    document.body.append(button);
    const dialog = node('dialog', 'training-help'); dialog.id = 'training-help';
    dialog.setAttribute('aria-labelledby', 'training-help-title');
    const header = node('header', 'training-help-header');
    const heading = node('h2', '', 'Обучение и примеры'); heading.id = 'training-help-title';
    const close = node('button', 'training-help-close', 'Закрыть'); close.type = 'button';
    const status = node('p', 'training-help-status'); status.setAttribute('role', 'status');
    const retry = node('button', 'training-help-retry', 'Повторить загрузку'); retry.type = 'button'; retry.hidden = true;
    const body = node('div', 'training-help-body');
    const categories = node('div', 'training-help-categories'); categories.setAttribute('role', 'group'); categories.setAttribute('aria-label', 'Разделы видео'); categories.hidden = true;
    let category = 'training';
    for (const [id, label] of [['training', 'Обучение'], ['examples', 'Примеры']]) {
      const tab = node('button', '', label); tab.type = 'button'; tab.dataset.trainingCategory = id;
      tab.addEventListener('click', () => { category = id; if (catalogue) render(catalogue); }); categories.append(tab);
    }
    const list = node('nav', 'training-help-list'); list.setAttribute('aria-label', 'Учебные ролики');
    const player = node('section', 'training-help-player');
    const title = node('h3'), description = node('p', 'training-help-description');
    const video = node('video', 'training-help-video');
    video.controls = true; video.preload = 'none'; video.playsInline = true;
    video.width = 1440; video.height = 1000;
    const watch = node('button', 'training-help-watch', 'Смотреть'); watch.type = 'button';
    const chapters = node('nav', 'training-help-chapters'); chapters.setAttribute('aria-label', 'Главы обучающего видео');
    header.append(heading, close); player.append(title, description, watch, video, chapters);
    body.append(list, player); dialog.append(header, categories, status, retry, body); document.body.append(dialog);
    let catalogue = null, selected = null, controller = null, generation = 0, pendingSeek = null;
    let activeChapter = -1, playRevision = 0, opened = false;
    const timeLabel = seconds => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, '0')}`;
    const sourceURL = value => {
      if (typeof value !== 'string' || value.length > 2000) throw Error('Invalid video source');
      const url = new URL(value, document.baseURI);
      const ownRaw = url.hostname === 'raw.githubusercontent.com' && url.pathname.startsWith('/Evgenii42/sales-presenter-demo/');
      if (!['http:', 'https:'].includes(url.protocol) || (url.origin !== location.origin && !ownRaw)) throw Error('Invalid video source');
      return url.href;
    };
    const validate = raw => {
      if (raw?.schemaVersion !== 1 || !Array.isArray(raw.videos) || raw.videos.length > 30) throw Error('Invalid video catalogue');
      const ids = new Set();
      return raw.videos.map(item => {
        if (!/^[a-z0-9-]{1,60}$/.test(item.id) || ids.has(item.id) || typeof item.title !== 'string' || !item.title.trim() || item.title.length > 120 || typeof item.description !== 'string' || item.description.length > 320 || !['ready', 'draft', 'preparing'].includes(item.status)) throw Error('Invalid video item');
        ids.add(item.id);
        const category = item.category || 'training';
        if (!['training', 'examples'].includes(category)) throw Error('Invalid video category');
        if (item.status === 'preparing') return {...item, category, src: null, chapters: []};
        if (!Number.isFinite(item.duration) || item.duration <= 0 || !Array.isArray(item.chapters) || item.chapters.length > 40) throw Error('Invalid video chapters');
        let last = -1;
        const parts = item.chapters.map(part => {
          if (!Number.isFinite(part.time) || part.time < 0 || part.time <= last || part.time >= item.duration || typeof part.title !== 'string' || !part.title.trim() || part.title.length > 120) throw Error('Invalid video chapter');
          last = part.time; return {time: part.time, title: part.title};
        });
        return {...item, category, src: sourceURL(item.src), poster: item.poster ? sourceURL(item.poster) : '', chapters: parts};
      });
    };
    const clearPlayer = () => {
      ++playRevision; pendingSeek = null; activeChapter = -1; video.pause();
      video.removeAttribute('src'); video.load();
    };
    const select = item => {
      clearPlayer(); selected = item;
      title.textContent = item.title; description.textContent = item.description;
      video.poster = item.poster || ''; video.hidden = !item.src; watch.hidden = !item.src;
      watch.textContent = 'Смотреть'; chapters.replaceChildren();
      status.textContent = item.status === 'preparing' ? 'Это видео ещё готовится.' : '';
      for (const card of list.children) card.setAttribute('aria-pressed', String(card.dataset.video === item.id));
      for (const part of item.chapters) {
        const link = node('button', '', `${timeLabel(part.time)} · ${part.title}`); link.type = 'button';
        link.addEventListener('click', () => play(part.time)); chapters.append(link);
      }
    };
    const render = items => {
      clearPlayer(); list.replaceChildren(); categories.hidden = false;
      for (const tab of categories.children) tab.setAttribute('aria-pressed', String(tab.dataset.trainingCategory === category));
      const visible = items.filter(item => item.category === category);
      if (!visible.length) { body.hidden = true; status.textContent = 'В этом разделе пока нет видео.'; return; }
      body.hidden = false;
      for (const item of visible) {
        const card = node('button', 'training-help-card'); card.type = 'button'; card.dataset.video = item.id;
        card.append(node('span', 'training-help-card-title', item.title), node('span', 'training-help-card-meta', item.status === 'preparing' ? 'Готовится' : `${timeLabel(item.duration)}${item.status === 'draft' ? ' · Черновик' : ''}`));
        card.addEventListener('click', () => select(item)); list.append(card);
      }
      select(visible[0]);
    };
    const loadCatalogue = async () => {
      const token = ++generation; controller?.abort(); controller = new AbortController();
      retry.hidden = true; categories.hidden = true; body.hidden = true; status.textContent = 'Загружаем список видео…';
      try {
        const response = await fetch('workspaces/evgeniiz/training-videos.json?v=1', {signal: controller.signal, cache: 'no-cache'});
        if (!response.ok) throw Error('Catalogue unavailable');
        const items = validate(await response.json());
        if (token !== generation || !dialog.open) return;
        catalogue = items; render(items);
      } catch (error) {
        if (error.name === 'AbortError' || token !== generation || !dialog.open) return;
        status.textContent = 'Не удалось загрузить список видео.'; retry.hidden = false;
      }
    };
    const play = async time => {
      if (!selected?.src || !dialog.open) return;
      const ticket = ++playRevision;
      status.textContent = ''; pendingSeek = time ?? 0;
      if (!video.hasAttribute('src')) video.src = selected.src;
      if (video.readyState >= 1) { video.currentTime = pendingSeek; pendingSeek = null; }
      try { await video.play(); if (ticket === playRevision) watch.textContent = 'Продолжить'; }
      catch { if (ticket === playRevision && dialog.open && video.hasAttribute('src')) status.textContent = 'Нажмите воспроизведение в плеере.'; }
    };
    video.addEventListener('loadedmetadata', () => {
      if (pendingSeek !== null) { video.currentTime = Math.min(pendingSeek, video.duration || pendingSeek); pendingSeek = null; }
    });
    video.addEventListener('timeupdate', () => {
      const next = selected?.chapters.findLastIndex(part => part.time <= video.currentTime) ?? -1;
      if (next === activeChapter) return; activeChapter = next;
      [...chapters.children].forEach((el, i) => { if (i === next) el.setAttribute('aria-current', 'true'); else el.removeAttribute('aria-current'); });
    });
    video.addEventListener('error', () => { if (dialog.open && video.hasAttribute('src')) { status.textContent = 'Не удалось загрузить видео. Попробуйте ещё раз.'; watch.textContent = 'Повторить'; clearPlayer(); } });
    watch.addEventListener('click', () => play(video.hasAttribute('src') ? video.currentTime : 0));
    retry.addEventListener('click', loadCatalogue);
    button.addEventListener('click', () => {
      if (dialog.open) return; opened = true; dialog.showModal(); close.focus();
      if (catalogue) { retry.hidden = true; render(catalogue); } else loadCatalogue();
    });
    const cleanup = () => {
      if (!opened) return; opened = false;
      ++generation; controller?.abort(); clearPlayer(); button.focus();
    };
    const closeHelp = () => { cleanup(); dialog.close(); };
    close.addEventListener('click', closeHelp);
    dialog.addEventListener('cancel', event => { event.preventDefault(); closeHelp(); });
    dialog.addEventListener('keydown', event => event.stopPropagation());
    dialog.addEventListener('close', () => { if (!dialog.open) cleanup(); });
  });
})();
