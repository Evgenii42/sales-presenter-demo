import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const staticDir = path.join(root, 'outputs/eco-bunino-hugo/static');
const output = process.argv[2] ?? path.join(root, 'outputs/universal-story-v09/artifacts-r2/Карта универсальной истории Эко Бунино.drawio');
const context = vm.createContext({});
for (const name of ['story-public', 'story-manager', 'projects', 'audience-story', 'eco-layouts', 'living-scenes']) {
  vm.runInContext(fs.readFileSync(path.join(staticDir, `${name}.js`), 'utf8'), context, { filename: `${name}.js` });
}
const { publicStory, managerStory, hubProjects, projectScenes, livingProfiles } = vm.runInContext('({publicStory,managerStory,hubProjects,projectScenes,livingProfiles})', context);
const { main, scenes, gates } = managerStory;
const opening = [...publicStory.companyOpening, 'P04'];
const phases = publicStory.phases.map(([title, detail, start], index) => ({
  title, detail, id: `act-${index + 1}`, scenes: main.slice(main.indexOf(start), main.indexOf(publicStory.phases[index + 1]?.[2]) < 0 ? undefined : main.indexOf(publicStory.phases[index + 1][2])),
}));
const groups = [
  ['intro', '03 · Знакомство и хаб', [...opening, 'HUB']],
  ...phases.map((phase, i) => [phase.id, `0${i + 4} · ${phase.title}`, phase.scenes]),
  ['catalog', '09 · Подбор и исходы', ['CAT']],
];
const pageFor = Object.fromEntries(groups.flatMap(([page, , ids]) => ids.map(id => [id, page])));
const labels = {
  P01: 'Знакомство и причина покупки', P02: 'Что даёт Самолёт', P03: 'Две квартиры, разные возможности', P04: 'Сверка запроса', HUB: 'Хаб проектов',
  CAT: 'Проверка кандидата',
};
const titles = id => labels[id] ?? scenes[id]?.title ?? projectScenes[id]?.title;
const xml = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const html = xml;
const trim = (str, limit) => !str || str.length <= limit ? str : `${str.slice(0, limit + 1).replace(/\s+\S*$/, '')}…`;
const attrs = obj => Object.entries(obj).filter(([, value]) => value !== undefined && value !== '').map(([key, value]) => ` ${key}="${xml(value)}"`).join('');
const palettes = {
  main: ['#eff6ff','#7ca8d8','#124c83'], branch: ['#eef8f3','#86bca5','#176547'],
  choice: ['#fff5df','#d6ae62','#754908'], portal: ['#f4f0fb','#b1a1cd','#593c80'],
  note: ['#f3f6fa','#c4cfdb','#405970'], end: ['#e8f4fa','#87b9ce','#125575'],
};
const edgeColors = { main: '#285f9a', branch: '#258266', choice: '#a06b19', portal: '#77529d', note: '#8da0b3' };
const cardHtml = (tag, title, body, color) => `<div style="font-size:11px;font-weight:bold;color:${color}">${html(tag)}</div><div style="font-size:15px;font-weight:bold;margin-top:4px">${html(title)}</div>${body ? `<div style="font-size:12px;margin-top:5px;color:#334c64">${html(body)}</div>` : ''}`;
const pages = [];

class Page {
  constructor(id, name, title, subtitle, width, height) {
    this.id = id; this.name = name; this.width = width; this.height = height;
    this.cells = []; this.ids = new Set(); this.counter = 0;
    pages.push(this);
    this.text('kicker', 42, 20, 950, 18, 'САМОЛЁТ  /  ЭКО БУНИНО  /  M1 · УНИВЕРСАЛЬНАЯ ИСТОРИЯ', 12, '#2b689c', true);
    this.text('title', 42, 41, width - 84, 44, title, 32, '#173653', true);
    this.text('subtitle', 42, 92, width - 84, 36, subtitle, 14, '#49617b');
    if (id !== 'home') this.button('home-link', 42, 136, '← Общая карта', 'home');
    if (id !== 'full') this.button('full-link', id === 'home' ? 42 : 198, 136, 'Полный маршрут ↗', 'full');
    if (id !== 'curve') this.button('curve-link', id === 'home' ? 198 : 354, 136, 'Эмоции + / − ↗', 'curve');
  }
  node(id, x, y, w, h, value, style, link) {
    if (this.ids.has(id)) throw Error(`Duplicate node ${this.id}/${id}`);
    this.ids.add(id);
    const geometry = `<mxGeometry x="${x}" y="${y}" width="${w}" height="${h}" as="geometry"/>`;
    const cell = `<mxCell${attrs({id: link ? undefined : id, value: link ? undefined : value, style, vertex: 1, parent: 1})}>${geometry}</mxCell>`;
    this.cells.push(link ? `<object${attrs({id, label: value, link: link.startsWith('https://') ? link : `data:page/id,${link}`})}>${cell}</object>` : cell);
    return id;
  }
  text(id, x, y, w, h, value, size = 14, color = '#334c64', bold = false, align = 'left') {
    return this.node(id, x, y, w, h, html(value), `text;html=1;strokeColor=none;fillColor=none;align=${align};verticalAlign=middle;whiteSpace=wrap;fontSize=${size};fontColor=${color};fontStyle=${bold ? 1 : 0};`);
  }
  button(id, x, y, title, target) {
    return this.node(id, x, y, 144, 31, html(title), 'rounded=1;arcSize=30;html=1;whiteSpace=wrap;fillColor=#eef4fb;strokeColor=#b8cce0;fontColor=#164c7a;fontSize=12;fontStyle=1;', target);
  }
  card(id, x, y, w, h, tag, title, body = '', type = 'main', link) {
    const [fill, stroke, ink] = palettes[type];
    return this.node(id, x, y, w, h, cardHtml(tag, title, body, ink), `rounded=1;arcSize=13;whiteSpace=wrap;html=1;overflow=hidden;align=left;verticalAlign=top;spacing=10;fillColor=${fill};strokeColor=${stroke};fontColor=#142c46;`, link);
  }
  dot(id, x, y, fill, diameter = 12) {
    return this.node(id, x - diameter / 2, y - diameter / 2, diameter, diameter, '', `ellipse;aspect=fixed;html=1;strokeColor=#ffffff;strokeWidth=2;fillColor=${fill};`);
  }
  edge(from, to, label = '', type = 'main', ports = 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;', points = [], straight = false) {
    if (!this.ids.has(from) || !this.ids.has(to)) throw Error(`Missing endpoint ${this.id} ${from} → ${to}`);
    const id = `edge-${++this.counter}`;
    const style = `${straight ? '' : 'edgeStyle=orthogonalEdgeStyle;rounded=1;jettySize=auto;'}html=1;strokeColor=${edgeColors[type]};strokeWidth=${type === 'main' ? 2.3 : 1.6};endArrow=${type === 'note' ? 'none' : 'block'};endFill=1;fontColor=#29445f;fontSize=11;labelBackgroundColor=#ffffff;${['choice','portal'].includes(type) ? 'dashed=1;' : ''}${ports}`;
    const bends = points.length ? `<Array as="points">${points.map(([x,y]) => `<mxPoint x="${x}" y="${y}"/>`).join('')}</Array>` : '';
    this.cells.push(`<mxCell${attrs({id, value: html(label), style, edge: 1, parent: 1, source: from, target: to})}><mxGeometry relative="1" as="geometry">${bends}</mxGeometry></mxCell>`);
  }
  chain(ids, type = 'main') { ids.slice(1).forEach((id, i) => this.edge(ids[i], id, '', type)); }
  line(x1, y1, x2, y2, color, width = 1, dash = false) {
    this.cells.push(`<mxCell${attrs({id: `edge-${++this.counter}`, style: `endArrow=none;strokeColor=${color};strokeWidth=${width};${dash ? 'dashed=1;' : ''}`, edge: 1, parent: 1})}><mxGeometry relative="1" as="geometry"><mxPoint x="${x1}" y="${y1}" as="sourcePoint"/><mxPoint x="${x2}" y="${y2}" as="targetPoint"/></mxGeometry></mxCell>`);
  }
  build() {
    return `<diagram${attrs({id: this.id, name: this.name})}><mxGraphModel${attrs({dx: 1420, dy: 820, grid: 0, gridSize: 10, guides: 1, tooltips: 1, connect: 1, arrows: 1, fold: 1, page: 0, pageScale: 1, pageWidth: this.width, pageHeight: this.height, math: 0, shadow: 0, background: '#ffffff'})}><root><mxCell id="0"/><mxCell id="1" parent="0"/>${this.cells.join('\n')}</root></mxGraphModel></diagram>`;
  }
}

const home = new Page('home', '00 · Общая карта', 'От первой реплики до выбора квартиры', 'Обзор истории M1. Нажмите карточку, чтобы открыть сцены, условия переходов и возвраты.', 1670, 710);
const chapters = [
  ['intro','P01–P04 · ХАБ','Запрос и проект','Самолёт → подтверждение запроса → хаб'],
  ...phases.map(({id, title, detail, scenes: ids}) => [id, `${ids[0]}–${ids.at(-1)}`, title, detail]),
  ['catalog','U20 · КАТАЛОГ','Подбор и исходы','Проверить квартиру и согласовать действие'],
];
home.chain(chapters.map(([id, tag, title, body], i) => home.card(id, 42 + i * 230, 215, 206, 100, tag, title, body, 'main', id)));
for (const [i, id, tag, title, body, from] of [
  [0,'comparison','ХАБ · X01–X05','Сравнение проектов','С начала проекта или с той же темы.','intro'],
  [2,'needs','U05–U08','Маршруты и быт','Метро, авто, школа, сад, двор и вход.','act-2'],
  [3,'profiles','U09–U10','Восемь историй жизни','Выбранный план и сценка по цели покупки.','act-3'],
  [4,'cross','U15 · I01 / I02','Семья и переезд','Жизнь сегодня и дополнительная проверка на будущее.','act-4'],
  [6,'outcomes','U20 · ИСХОДЫ','Следующий шаг','Просмотр, условия брони, уточнение или возврат.','catalog'],
]) {
  home.card(id,42+i*230,385,206,122,tag,title,body,'branch', {comparison:'intro',needs:'act-2',outcomes:'catalog'}[id] ?? id);
  home.edge(from,id,'','branch','exitX=0.5;exitY=1;entryX=0.5;entryY=0;');
}
home.card('legend',42,550,760,92,'КАК ЧИТАТЬ','Синие — основной ход. Зелёные — разбор. Пунктир — условие или возврат.','Карточки ведут к листам. На подробных листах у каждого кадра есть ID, действие и проверяемый результат.','note');
home.card('mode',855,550,797,92,'ДВА ЭКРАНА','Клиент видит историю и визуал. Менеджер видит условия и заметки.','Сценарий ведёт слева направо. Менеджер открывает ветку, если она помогает решить задачу клиента.','note');

const curve = new Page('curve','01 · Эмоциональная кривая','Как меняется уверенность покупателя','Рабочая гипотеза для репетиций. По вертикали — от сомнения (−3) до уверенности (+3). По горизонтали — порядок сцен.',1660,840);
const curveOrder = [...opening,'HUB',...main];
const scores = [0,1,1,0,1,1,0,-1,-2,-1,0,1,0,2,2,1,0,-1,-1,-2,-1,-1,0,2,3];
if (scores.length !== curveOrder.length) throw Error('Curve must cover the whole main route');
const baseY = 375, scoreStep = 51, stepX = 61, x0 = 106;
for (let score = -3; score <= 3; score++) {
  const y = baseY - score * scoreStep;
  curve.line(83,y,1600,y,score === 0 ? '#7d98b4' : '#e0e7ef',score === 0 ? 1.5 : 1,score !== 0);
  curve.text(`axis-${score}`,43,y-10,33,20,score > 0 ? `+${score}` : String(score).replace('-', '−'),13,'#425d77',true,'right');
}
const xx = i => x0 + i * stepX;
const yy = i => baseY - scores[i] * scoreStep;
curveOrder.forEach((id,i) => {
  if (i) curve.line(xx(i-1),yy(i-1),xx(i),yy(i),'#316ca2',3);
  curve.text(`label-${id}`,xx(i)-25,546,50,20,id === 'HUB' ? 'ХАБ' : id,11,'#415f7a',true,'center');
});
curveOrder.forEach((id,i) => curve.dot(`point-${id}`,xx(i),yy(i),scores[i] < 0 ? '#aa643e' : '#286da7'));
for (const [i,tag,title,body] of [
  [0,'P01–P04','Узнавание','Есть место для моей задачи.'],[1,'U04–U06','Проверка реальностью','Подойдёт ли адрес и привычная дорога?'],
  [2,'U09–U10','Будущая жизнь','Могу представить наш день в этой квартире.'],[3,'U13–U17','Цена компромисса','Срок, бюджет и планы могут изменить выбор.'],
  [4,'U19–U20','Понятный следующий шаг','Знаю, что проверю на конкретном лоте.'],
]) curve.card(`beat-${i}`,43+i*316,608,296,105,tag,title,body,i===1 || i===3 ? 'choice' : 'main');
curve.text('curve-foot',43,742,1545,55,'Ветка может изменить кривую. Например, у семьи F01 снижает тревогу о дороге, если маршрут подтверждён. I01/I02 могут открыть новый вопрос о переезде. На прогоне фиксируем, где возникло сомнение и что помогло.',14);

const full = new Page('full','02 · Полный маршрут','Полное ветвление от начала до подбора','Лента идёт слева направо. Ниже каждой сцены показаны доступные ответвления, их длина и возврат. Карточки открывают подробные листы.',7150,1010);
const tape = [...opening,'HUB',...main,'CAT'];
const tapeX = id => 42+tape.indexOf(id)*267;
const lanePorts = 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;';
for (const [page, title, ids] of groups) {
  const x = tapeX(ids[0]);
  full.text(`head-${page}`,x,194,Math.max(234,267*ids.length-25),26,title.replace(/^\d+ · /,''),17,'#28628d',true);
  full.line(x,225,x+267*ids.length-31,225,'#dce8f4',2);
}
for (const id of tape) {
  const body = {P01:'Представиться и обозначить ход встречи',P04:'Известное подтвердить, недостающее уточнить',HUB:'Эко Бунино · основной показ',CAT:'Лот и следующий шаг'}[id]
    ?? (scenes[id] ? trim(scenes[id].outcome,82) : '');
  full.card(id,tapeX(id),255,228,111,id==='HUB'?'ХАБ':id,titles(id),body,gates[id] || ['P04','HUB','CAT'].includes(id) ? 'choice':'main',pageFor[id]);
}
full.chain(tape);
for (const [gate, branches] of Object.entries(gates)) {
  const target = main[main.indexOf(gate)+1];
  const x=tapeX(gate);
  const merge=full.card(`${gate}-join`,x+121,790,109,62,'ВОЗВРАТ',target,'','portal',pageFor[target]);
  branches.forEach((branch,i) => {
    const y=410+i*122;
    const id=full.card(branch.id,x+3,y,201,105,`${branch.id} · ${branch.scenes.length} кадра`,trim(branch.title,66),trim(branch.condition,68),'branch',pageFor[gate]);
    full.edge(gate,id,'','branch',`exitX=0.24;exitY=1;entryX=0;entryY=0.5;`,[[x-12,y+52]]);
    full.edge(id,merge,'','portal',`exitX=1;exitY=0.5;entryX=1;entryY=0.5;`,[[x+241,y+52],[x+241,821]]);
  });
  full.edge(merge,target,'','portal','exitX=1;exitY=0.5;entryX=0;entryY=1;',[[x+253,821],[x+253,384]]);
}
for (const [id,y,tag,title,body,link] of [
  ['P04',415,'СВЕРКА','Известно / есть пробел','Подтвердить или задать только недостающий вопрос.','intro'],
  ['HUB',415,'СРАВНЕНИЕ','Три альтернативы','Переключение из текущего показа → X01 либо X02–X05 по теме.','intro'],
  ['U03',415,'ГОРИЗОНТ','Жить сейчас / переехать','Продажу или аренду запомнить отдельной задачей для U15.','cross'],
  ['CAT',415,'ИСХОДЫ','Кандидат, фильтры или хаб','Проверить первый лот, договориться о шаге либо вернуться к критериям.','catalog'],
]) {
  const x=tapeX(id);
  const child=full.card(`${id}-special`,x+2,y,221,120,tag,title,body,'note',link);
  full.edge(id,child,'','choice',lanePorts);
}
full.text('foot',42,906,1940,46,'Для пропуска нажать «Пропустить» в панели. «Назад» ведёт по фактически пройденному маршруту. Если в подборе открыли U15, завершение I01/I02 возвращает в подбор.',13);

const intro = new Page('intro','03 · Знакомство и хаб','Сверка запроса и выбор проекта','Клиент видит историю Самолёта, пример сравнения и картинку под свой запрос. Менеджер подтверждает вводные и открывает хаб.',1940,1210);
const introCards = [
  ['P01','Представиться. Начать с цели покупки, когда встреча уже началась.'],['P02','Показать, как Самолёт помогает сравнивать адреса, планы и шаги покупки.'],
  ['P03','На двух условных планах показать, как одна привычка меняет выбор.'],['P04','Сверить, для кого квартира и что сильнее всего влияет на выбор.'],
];
intro.chain(introCards.map(([id,body],i)=>intro.card(id,42+272*i,216,236,109,id,titles(id),body,id==='P04'?'choice':'main')));
intro.card('known',1138,194,246,104,'ЦЕЛЬ И ПРИОРИТЕТ ИЗВЕСТНЫ','Подтвердить','Коротко повторить клиенту. При поправке обновить запрос.','choice');
intro.card('unknown',1138,326,246,104,'ЕСТЬ ПРОБЕЛ','Уточнить','Спросить только недостающее. Для себя уточнить, есть ли дети, если это меняет показ.','choice');
intro.card('neutral',1138,458,246,96,'ПРИОРИТЕТ НЕ ЯСЕН','Продолжить с общего кадра','Записать только подтверждённое.','note');
intro.card('HUB',1455,242,236,118,'ХАБ · У МЕНЕДЖЕРА','Проекты по запросу','В демо первым идёт Эко Бунино. Альтернативы видны рядом с официальными ссылками.','choice');
intro.card('U01',1744,242,155,108,'U01','Эко Бунино','Начать основной показ.','main','act-1');
for (const id of ['known','unknown','neutral']) {
  intro.edge('P04',id,'','choice'); intro.edge(id,'HUB','','branch');
}
intro.edge('HUB','U01','начать');
intro.text('intake-note',42,368,1010,94,'Ответы и поля остаются у менеджера. После изменения приоритета синхронно меняются визуал и подписи P04. На U01 появляется тематический кадр, если менеджер оставил персональный показ включённым.',15);
intro.text('compare-title',42,594,1780,30,'Смена проекта во время показа',22,'#173653',true);
intro.card('active',42,665,228,101,'В ТЕКУЩЕМ ПОКАЗЕ','Открыть «Проекты»','Новый ответ может поднять подходящий адрес.','choice');
intro.card('alt',313,665,220,101,'АЛЬТЕРНАТИВЫ','Сравнить адрес','Открыть карточку и сохранить подтверждённый запрос.','choice');
for (const [i,[id,project]] of Object.entries(hubProjects).filter(([id])=>id!=='eko-bunino').entries()) {
  intro.card(id,318+i*210,1095,194,78,'ОФИЦИАЛЬНЫЙ САЙТ ↗',project.name,'','note',project.page);
}
intro.card('from-start',579,648,240,101,'С НАЧАЛА ПРОЕКТА','Начать с X01','Представить другой проект и сравнить по исходным критериям.','portal');
intro.card('continue',579,779,240,101,'ПРОДОЛЖИТЬ С ТЕМЫ','Войти в нужную фазу','Маршрут → X02. Планировка → X03. Срок или переезд → X04. Выбор → X05.','portal');
intro.edge('active','alt','выбрать адрес'); intro.edge('alt','from-start','','choice'); intro.edge('alt','continue','','choice');
const compareIds=Object.keys(projectScenes);
intro.chain(compareIds.map((id,i)=>intro.card(id,875+i*207,650,182,106,id,trim(titles(id),62),'','main',id==='X05'?'catalog':undefined)));
intro.edge('from-start','X01','','portal');
compareIds.slice(1).forEach((id,i)=>intro.edge('continue',id,'','portal','exitX=1;exitY=0.5;entryX=0.5;entryY=1;',[[847,829],[966+(i+1)*207,829]]));
intro.card('eco-back',875,974,420,101,'ОБРАТНО В ЭКО БУНИНО','С начала U01 или с сопоставимой темы','Маршрут U06, работа U10, продажа и аренда U15. Проверки маршрута и фактов относятся к выбранному ЖК.','portal','act-1');
intro.card('edit-request',1345,974,500,101,'ИЗ ПОКАЗА ИЛИ ПОДБОРА','Уточнить запрос в P04','Сохранить поправку и вернуться к фактическому кадру, с которого открыли сверку.','portal');
intro.edge('X05','eco-back','через хаб','portal','exitX=0.5;exitY=1;entryX=0.5;entryY=0;',[[1794,928],[1085,928]]);

const sceneNotes = {
  U01:'Кадр и подписи меняются под подтверждённый приоритет. По решению менеджера остаётся общий вид.',
  U02:'Для себя: с детьми / без детей / пока неизвестно. Уточнить сад, школу или работу дома, когда это влияет на выбор.',
  U03:'Жить сейчас / возможная продажа / возможная аренда. Основная цель остаётся прежней. При пропуске можно перейти к U04.',
  U04:'Клиент называет условие, без которого вариант не подходит. С ним сравниваем первый лот.',
  U05:'Выбор «Без машины» или «На машине» сразу меняет кадр и открывает соответствующую ветку. Без выбора доступен общий переход.',
  U06:'Прямой маршрут, школа, сад или машина. Менеджер может ввести свой адрес либо выбрать важную точку, затем открыть Яндекс Карты.',
  U07:'Прогулка, покупки или спорт. При необходимости открыть эпизод, если он меняет решение.',
  U08:'С коляской или с покупками. Проверки относятся к выбранной секции.',
  U09:'Выбрать план и профиль → показать, как пройдёт знакомый домашний вечер.',
  U10:'Работа дома, отдых в тишине или жизнь с детьми. Профиль меняет план и жизненную сцену.',
  U15:'Продажа и аренда доступны по подтверждённому интересу. При входе из подбора после проверки вернуться туда.',
  U19:'Сверить главную потребность и переносимые фильтры. Клиент может поправить критерий до открытия каталога.',
  U20:'Открыть актуальный подбор и карточку квартиры. Итог показа фиксируется после проверки выбранного варианта.',
};
const optional = new Set(['U03','U07','U08','U11','U15']);
const extraLinks = {U09:'profiles',U10:'profiles',U15:'cross',U20:'catalog'};
for (const phase of phases) {
  const phaseTitle = groups.find(([id])=>id===phase.id)[1];
  const height = 245 + phase.scenes.reduce((sum,id)=>sum+162+(gates[id]?.length ?? 0)*148,0);
  const sheet = new Page(phase.id,phaseTitle,phase.title,`${phase.detail}. Вверху — основной ход. Каждая зелёная дорожка заканчивается возвратом к следующей сцене.`,1920,height);
  let y=212;
  for (const id of phase.scenes) {
    const index = main.indexOf(id);
    const next = main[index+1] ?? 'CAT';
    const branches = gates[id] ?? [];
    const note = sceneNotes[id] ?? trim(scenes[id].action,135);
    sheet.card(id,42,y,269,105,`${id} · ${scenes[id].seconds} с`,titles(id),trim(scenes[id].outcome,106),branches.length?'choice':'main');
    sheet.card(`${id}-context`,350,y,539,105,optional.has(id)?'МОЖНО ПРОПУСТИТЬ ПО ЗАПРОСУ':'ДЕЙСТВИЕ МЕНЕДЖЕРА',optional.has(id)?'Когда имеет смысл показать':'Что меняет выбор',note,'note',extraLinks[id]);
    sheet.card(`${id}-next`,1678,y,199,105,`${next} · ${next==='CAT'?'ПОДБОР':'ПРОДОЛЖЕНИЕ'}`,titles(next),branches.length?'Возврат после разбора.':'','portal',pageFor[next]===phase.id?undefined:pageFor[next]);
    sheet.edge(id,`${id}-next`,'Далее','main','exitX=0.5;exitY=0;entryX=0.5;entryY=0;',[[176,y-16],[1777,y-16]]);
    if (extraLinks[id]) sheet.button(`${id}-details`,915,y+10,{profiles:'План и жизнь ↗',cross:'Семья и переезд ↗',catalog:'Исходы подбора ↗'}[extraLinks[id]],extraLinks[id]);
    if (id==='U06') sheet.card('U06-access',915,y,326,100,'УСЛОВИЕ ДОСТУПА','Школа или детский сад','F01/F02 доступны после выбора школы или сада, пока не выбран ответ «Без детей».','note');
    branches.forEach((branch,b) => {
      const by = y+128+b*148;
      const label = sheet.card(branch.id,350,by,234,126,`${branch.id} · ВХОД`,trim(branch.title,75),trim(branch.condition,102),'branch');
      sheet.edge(id,label,'','branch','exitX=1;exitY=0.67;entryX=0;entryY=0.5;',[[330,by+63]]);
      const ids = branch.scenes.map((sid,j) => {
        const s=scenes[sid];
        return sheet.card(sid,619+j*249,by,218,126,`${sid} · ${s.seconds} с`,s.title,trim(s.outcome,110),'branch');
      });
      sheet.chain([label,...ids],'branch');
      sheet.edge(ids.at(-1),`${id}-next`,'','portal','exitX=1;exitY=0.5;entryX=0.5;entryY=1;',[[1627,by+63],[1627,y+118],[1777,y+118]]);
    });
    y += 162 + branches.length*148;
  }
  sheet.text('detail-footer',42,y-6,1800,34,'Зелёная ветка раскрывает проверку. Пунктир возвращает в основной ход. Если тема неактуальна, менеджер продолжает без дополнительного разбора.',13);
}

const catalog = new Page('catalog','09 · Подбор и исходы','Первый кандидат и следующий шаг','Решение опирается на согласованное условие. Если возникает препятствие, у менеджера есть маршрут возврата.',1930,1110);
const catChain = [
  ['U19','КРИТЕРИИ','Согласовать фильтры','Число комнат и верхняя цена передаются только после подтверждения.'],
  ['U20','ПОДБОР','Открыть актуальные квартиры','Витрина Самолёта. Доступен переход к другой витрине с теми же фильтрами.'],
  ['lots','ДО ДВУХ ЛОТОВ','Проверить первый вариант','Сравнить цену и главное условие. По необходимости сверить дату ключей и работы.'],
  ['outcome','РЕШЕНИЕ','Что получилось?','Выбрать исход проверки или вернуться к работе с запросом.'],
];
catalog.chain(catChain.map(([id,tag,title,body],i)=>catalog.card(id,42+i*295,231,248,118,tag,title,body,i===3?'choice':'main',id==='U19'?'act-5':undefined)));
const outcomes = [
  ['found','ПОДХОДИТ','Сравнить один или два лота','Выбрать следующий шаг и дату.','end'],
  ['empty','НЕТ ВАРИАНТОВ','Уточнить один фильтр','Вернуться к U19 с согласия клиента или открыть другую витрину.','portal'],
  ['price','НЕ ПРОХОДИТ ПО ЦЕНЕ','Сохранить предел','Обсудить одну уступку или сравнить другой проект в хабе.','portal'],
  ['timing','НЕ УСПЕВАЕМ К ДАТЕ','Проверить другой корпус','Сверить предельную дату или вернуться к хабу.','portal'],
  ['error','КАТАЛОГ НЕДОСТУПЕН','Зафиксировать условия','Дать ссылку и согласовать время повторной проверки.','end'],
];
outcomes.forEach(([id,tag,title,body,type],i)=>{
  catalog.card(id,1264,208+i*136,299,110,tag,title,body,type);
  catalog.edge('outcome',id,'',type==='portal'?'portal':'branch','exitX=1;exitY=0.5;entryX=0;entryY=0.5;',[[1210,263+i*136]]);
});
catalog.card('visit',1630,201,256,97,'ПРОСМОТР','Назначить время','Указать квартиру, дату и проверку на месте.','end');
catalog.card('booking',1630,319,256,97,'УСЛОВИЯ БРОНИ','Сверить карточку','Актуальная цена, условия и срок брони.','end');
catalog.edge('found','visit','просмотр','branch'); catalog.edge('found','booking','условия','branch');
catalog.card('filters',1630,459,256,97,'ВОЗВРАТ · U19','Снова к критериям','Поменять только согласованное условие.','portal','act-5');
catalog.card('hub',1630,595,256,97,'ВОЗВРАТ · ХАБ','Сравнить проект','Перепроверить условия по новому адресу.','portal','intro');
catalog.edge('empty','filters','','portal'); catalog.edge('price','filters','','portal'); catalog.edge('price','hub','','portal'); catalog.edge('timing','hub','','portal');
catalog.card('life',562,465,266,112,'ПЛАНИРОВКА И ЖИЗНЬ','Показать бытовую сцену','Точный план или явно подписанный похожий пример. После показа вернуться к подбору.','branch','profiles');
catalog.card('future',855,465,259,112,'U15 · I01 / I02','Проверить возможный переезд','При подтверждённой второй цели. После разбора вернуться к тем же кандидатам.','branch','cross');
catalog.edge('lots','life','открыть','branch','exitX=0.37;exitY=1;entryX=0.5;entryY=0;');
catalog.edge('lots','future','доп. цель','branch','exitX=0.72;exitY=1;entryX=0.5;entryY=0;');
catalog.edge('life','lots','назад','portal','exitX=0.18;exitY=0;entryX=0;entryY=0.68;',[[610,420],[610,311]]);
catalog.edge('future','lots','назад','portal','exitX=1;exitY=0.68;entryX=1;entryY=0.78;',[[1155,542],[1155,392],[911,392]]);
catalog.card('summary',42,702,1040,112,'ФИНИШ ВСТРЕЧИ','Договориться о конкретном действии','Запишите, что и когда проверяем дальше. Открытие каталога, проверка лота, просмотр и бронь фиксируются как разные шаги.','note');
catalog.card('compare-exit',42,847,1040,86,'X05 · АЛЬТЕРНАТИВНЫЙ ПРОЕКТ','Открыть предложения выбранного ЖК','Проверить на первом варианте тот же критерий. При смене адреса обновить маршрут и факты.','portal','intro');

const profiles = new Page('profiles','10 · Восемь маршрутов','Одна история, восемь задач покупки','Учебные проходы по общей истории. Подтверждённый запрос определяет, какие эпизоды и примеры планировок открыть.',1730,1470);
const routes = {
  'self-family':['P04 · С детьми','U06 · F01 / F02','U13 · Ключи и въезд','Путь до школы или сада'],
  'self-no-children':['P04 · Без детей','U05 · T01 / T02','U10 · L02 при работе дома','Тишина и место для стола'],
  upgrade:['P04 · Квартира побольше','U09 · L01 / U11 · L04','U17 · D01 при разных приоритетах','Отдельная комната и хранение'],
  parents:['P04 · Для родителей','U08 · H01 / H02','U13 · Когда можно въехать','Пороги, двери и короткий путь'],
  'child-home':['P04 · Жильё ребёнку','U05 · Маршрут до учёбы','U13 · Срок въезда','Учёба, сон и хранение'],
  rent:['P04 · Для аренды','U12 · R01 / U16 · F03','U15 · I02 при подтверждении','Готовность к первому въезду'],
  resale:['P04 · Для перепродажи','U13 · Ключи / U16 · F03','U15 · I01 при подтверждении','Аналоги по одной дате'],
  independent:['P04 · Первый переезд','U12 · R01 / U13 · R03','U16 · F03','Полный бюджет въезда'],
};
for (const [i,[id,profile]] of Object.entries(livingProfiles).entries()) {
  const y=220+i*144;
  const [entry,check,decision,filter]=routes[id];
  profiles.chain([
    profiles.card(`${id}-entry`,42,y,244,113,entry,profile.label,'Подтвердить цель и самое важное условие.','main','intro'),
    profiles.card(`${id}-check`,321,y,232,113,'ЭПИЗОД',check,'Разобрать условие, если от него зависит решение.','branch'),
    profiles.card(`${id}-plan`,588,y,238,113,'U09 · ПЛАН',trim(profile.planTitle,92),'Показать, где решается бытовая задача.','main','act-3'),
    profiles.card(`${id}-life`,861,y,242,113,'U10 · ЖИЗНЬ',trim(profile.lifeTitle,92),'Показать это действие в квартире.','main','act-3'),
    profiles.card(`${id}-decision`,1138,y,240,113,'ПЕРЕД ПОДБОРОМ',decision,'Согласовать, что будет проверкой на первом варианте.','choice'),
    profiles.card(`${id}-exit`,1413,y,268,113,'U19 → U20 · ПОДБОР',filter,'Открыть реальные квартиры.','end','catalog'),
  ]);
}

const cross = new Page('cross','11 · Семья и переезд','Школьный маршрут сегодня и свобода переехать позже','Кросссегментный прогон. Жильё для семьи — основная задача. Продажа или аренда появляется как отдельная проверка, если клиент подтвердил интерес.',1930,1060);
const crossMain = [
  ['start','P01–P04 · ХАБ','Подтвердить школьное утро','Эко Бунино — первый адрес для проверки.','intro'],
  ['school','U05–U06 · F01','Пройти путь до школы','От подъезда до нужного входа. Приём проверяется отдельно.','act-2'],
  ['life','U09–U10','Примерить семейный вечер','На плане найти место для уроков и общего ужина.','profiles'],
  ['deadline','U13','Проверить срок въезда','Учесть ключи и работы по выбранному варианту.','act-4'],
  ['future','U15','Изменение планов влияет на выбор?','Уточнить, что важно при возможном переезде.','act-4'],
];
cross.chain(crossMain.map(([id,tag,title,body,link],i)=>cross.card(id,42+i*261,220,228,113,tag,title,body,id==='future'?'choice':'main',link)));
for (const [id,y,tag,title,body] of [
  ['skip',197,'БЕЗ ВТОРОЙ ЦЕЛИ','Продолжить по жизни','Проверить цену и условия для семьи.'],
  ['sale',343,'I01','Возможная продажа','Сравнить аналоги, сроки и расходы на выход.'],
  ['rent',489,'I02','Возможная аренда','Сравнить подготовку, расходы и сопоставимые предложения.'],
]) {
  cross.card(id,1351,y,252,111,tag,title,body,id==='skip'?'note':'branch','act-4');
  cross.edge('future',id,'','choice');
}
cross.card('resume',1665,343,220,114,'U16 → U19 → U20','Перейти к квартирам','Сначала отбор по школе, сроку и бюджету.','main','catalog');
for (const id of ['skip','sale','rent']) cross.edge(id,'resume','','portal');
cross.card('late',42,673,351,120,'U20 · КАНДИДАТЫ','Появился вопрос о переезде','Открыть U15 из подбора. В учебном прогоне можно сравнить два кандидата.','main','catalog');
cross.card('review',484,673,352,120,'U15 → I01 ИЛИ I02','Добавить проверку','При смене адреса или ЖК заново собрать сопоставимые данные.','branch','act-4');
cross.card('back',927,673,351,120,'ВОЗВРАТ В U20','Открыть тех же кандидатов','Вторая цель влияет на порядок обсуждения после проверки основных условий.','portal','catalog');
cross.chain(['late','review','back']);
cross.text('ending',42,865,1750,53,'Завершение: клиент понимает, подходит ли лот для жизни сейчас, и знает, какой следующий шаг согласован. Данные о возможной продаже или аренде сравниваются отдельно.',15);

fs.writeFileSync(output, `<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" type="device" compressed="false" pages="${pages.length}">\n${pages.map(page=>page.build()).join('\n')}\n</mxfile>\n`, 'utf8');
console.log(`${pages.length} sheets, ${main.length} main scenes, ${Object.values(gates).flat().length} branches: ${output}`);
