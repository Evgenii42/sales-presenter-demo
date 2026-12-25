const sampleInputs = {
  none: {},
  partial: { purpose: "self" },
  family: { purpose: "self", topic: "school", children: "yes", rooms: "2", price: "17000000" },
  work: { purpose: "self", topic: "work", children: "no", rooms: "2", price: "17000000" },
  upgrade: { purpose: "upgrade", rooms: "3" },
  parents: { purpose: "relative", topic: "access", rooms: "1" },
  "child-home": { purpose: "child-home", rooms: "1" },
  rent: { purpose: "rent", rooms: "0" },
  resale: { purpose: "resale", rooms: "1" },
  independent: { purpose: "independent", topic: "finish", rooms: "0" },
  move: { purpose: "self", topic: "school", children: "yes", rooms: "2", price: "17000000", limit: "15", travel: "pd" }
};
const investmentGoals = { rent: "rent", resale: "sale" };
const crossDemoRoute = managerStory.main.filter((id) => !["U07", "U08", "U11", "U12", "U14", "U18"].includes(id));

const openingCues = {
  P01: {
    title: "Начните с цели покупки", seconds: 12,
    cue: "«Я … из „Самолёта“. Начнём с того, что вы хотите получить от покупки, а потом сравним адреса и планировки по вашей задаче».",
    action: "Представьтесь и согласуйте время встречи. Если цель уже известна, подтвердите её в разговоре при сверке запроса.",
    revisedAction: "Представьтесь и коротко скажите, с чего начнётся показ. Если цель уже известна, подтвердите её при сверке запроса.",
    outcome: "Клиент понимает, что показ начнётся с его задачи."
  },
  P02: {
    title: "Что даёт Самолёт", seconds: 18,
    cue: "«Самолёт строит кварталы. Мы можем показать, как устроено место вокруг дома, сравнить квартиры на планах и разобрать, что будет после выбора».",
    action: "Назовите одну опору, которая полезна клиенту. При необходимости откройте официальный источник.",
    outcome: "Клиент понимает, что именно сможет увидеть и проверить с Самолётом."
  },
  P03: {
    title: "Покажите, как сравниваем", seconds: 15,
    cue: "«Вот две квартиры одного метража. В одной рабочий стол займёт гостиную. В другой можно закрыть дверь и созвониться, пока дома отдыхают».",
    action: "Используйте условный пример, чтобы показать, как одна бытовая задача меняет выбор планировки.",
    outcome: "Понятно, как проверим приоритет клиента на реальном варианте."
  },
  P04: {
    title: "Что повлияет на выбор", seconds: 30,
    cue: "«Для кого выбираете квартиру? Что сильнее всего повлияет на выбор?»",
    action: "Спросите только то, чего ещё не знаете. Начните проверку на первом подходящем варианте.",
    outcome: "Одна подтверждённая тема для показа или общий маршрут."
  }
};
const openingOrder = publicStory.meetingOpening || [...publicStory.companyOpening, "P04"];

const intakeTopics = {
  school: { label: "Дорога до школы", field: "school", value: "school" },
  daycare: { label: "Дорога до детского сада", field: "school", value: "daycare" },
  work: { label: "Место для работы из дома", field: "work", value: "yes" },
  commute: { label: "Время ежедневной дороги" },
  sale: { label: "Возможность продать при переезде", field: "future", value: "sale" },
  rent: { label: "Возможность сдавать квартиру", field: "future", value: "rent" },
  outdoors: { label: "Парки и прогулки" },
  health: { label: "Поликлиника и аптека" },
  shops: { label: "Магазины рядом с домом" },
  sport: { label: "Спорт рядом с домом" },
  parking: { label: "Парковка и выезд" },
  access: { label: "Удобный вход без ступеней" },
  storage: { label: "Место для коляски и крупных вещей" },
  finish: { label: "Отделка и сроки въезда" }
};

const hubCriteria = {
  [demoProject]: {
    school: "В квартале открыта площадка «Альфа» школы №338",
    daycare: "На проспекте Куприна работают дошкольные площадки",
    commute: "Есть пеший маршрут к метро «Новомосковская»",
    sport: "В квартале есть ледовая арена"
  },
  alhimovo: {
    commute: "Сравнить маршрут через МЦД Остафьево",
    sale: "Собрать сопоставимые предложения в Щербинке",
    rent: "Сравнить аренду у МЦД Остафьево"
  },
  ostafevo: {
    school: "В ЖК открывалась школа. Сверим корпус школы и пеший путь",
    daycare: "Сверить группу и маршрут в Щербинке",
    work: "Сравнить планировки с отдельной комнатой"
  },
  "prigorod-lesnoe": {
    school: "В квартале открывалась школа. Сравним маршрут до нужного здания",
    daycare: "Проверить маршрут до садов внутри квартала"
  }
};
const ecoVisualTopics = {
  U02: ["school", "daycare", "work"],
  U03: ["", "sale", "rent"],
  U06: ["commute", "school", "daycare"],
  U10: ["work"],
  U15: ["sale", "rent"]
};
const branchTopics = {
  T01: "commute", T02: "commute", F01: "school", F02: "daycare",
  L02: "work", I01: "sale", I02: "rent"
};
const topicScenes = {
  school: 1, daycare: 1, commute: 1, work: 2, sale: 3, rent: 3,
  outdoors: 1, health: 1, shops: 1, sport: 1, parking: 1, access: 1, storage: 2, finish: 3
};
const ecoTopicScenes = { school: "U06", daycare: "U06", commute: "U06", work: "U10", sale: "U15", rent: "U15" };
const firstLotChecks = {
  school: "Проверьте путь от подъезда до входа в школу и дальше до нужного адреса. Условия приёма уточните отдельно.",
  daycare: "Проверьте путь от подъезда до входа в выбранный сад и дальше по утреннему маршруту. Наличие места уточните отдельно.",
  commute: "На карте сравните путь от подъезда до нужного адреса в обычное время и согласованным способом.",
  work: "На плане проверьте место для стола и стула, свободный проход и возможность закрыть дверь.",
  sale: "Сравните план, этаж и отделку с похожими предложениями на одну дату. Отдельно запишите возможные расходы.",
  rent: "По карточке уточните, что нужно докупить к первому въезду. Сопоставьте расходы и похожие предложения на одну дату.",
  outdoors: "Проверьте на карте путь от подъезда до места для прогулки.",
  health: "Проверьте путь от подъезда до нужной поликлиники или аптеки и уточните режим работы.",
  shops: "Проверьте по карте, можно ли зайти в нужный магазин по дороге домой.",
  sport: "Уточните расписание нужной секции и проверьте путь от подъезда.",
  parking: "Сверьте условия парковки и маршрут от нужного корпуса через подходящий выезд.",
  access: "По схеме секции или на просмотре проверьте пороги, двери и лифт.",
  storage: "На плане проверьте место для самой крупной вещи и свободный проход.",
  finish: "Сверьте состав отделки и дату ключей по конкретной квартире."
};
const confirmedIntroCues = {
  school: "«Вы говорили, что важна дорога до школы. Начнём с маршрута от подъезда до школьного входа».",
  daycare: "«Вы говорили, что важен детский сад. Посмотрим, как дорога через него впишется в ваше утро».",
  commute: "«Вы назвали важный для вас маршрут. Посчитаем дорогу от подъезда в привычное время».",
  work: "«Вы говорили, что нужно место для работы дома. Посмотрим на плане, где встанет стол и можно ли закрыть дверь».",
  sale: "«Вы хотите учесть возможную продажу. Покажу план и объясню, с какими квартирами его сравним».",
  rent: "«Вы выбираете квартиру под аренду. Посмотрим, что понадобится подготовить к первому въезду жильца»."
};
const livingLotChecks = {
  "self-family": "Посмотрите, где ребёнок сможет заниматься, пока взрослые пользуются общей комнатой.",
  "self-no-children": "Посмотрите, где можно поставить стол или оставить отдельное место для отдыха.",
  upgrade: "Проверьте, какая комната или зона решает то, чего не хватает дома сейчас.",
  parents: "Проверьте на плане проход от входа до кухни и уточните пороги в секции.",
  "child-home": "Проверьте на плане место для стола и кровати. Сверьте срок ключей и обычный маршрут.",
  rent: firstLotChecks.rent,
  resale: firstLotChecks.sale,
  independent: "Сверьте, есть ли место для сна, готовки и хранения. Отдельно оцените расходы на въезд."
};
const comparisonCues = {
  X01: ["Представьте адрес", "«Сравним этот адрес по тем же условиям»."],
  X02: ["Продолжите разговор о дороге", "«Проверим, как выглядел бы тот же маршрут отсюда»."],
  X03: ["Примерьте планировку", "«Давайте проверим на плане, как бы это работало здесь»."],
  X04: ["Сверьте условия переезда", "«Посмотрим, как меняются сроки и расходы в этом варианте»."],
  X05: ["Откройте предложения проекта", "«Выберем вариант и проверим то, о чём договорились»."]
};
const travelCues = {
  T01: ["«Посмотрим, во сколько вам нужно выйти из подъезда, чтобы вовремя добраться до работы».", "Сверьте путь до метро, ожидание и пересадки для обычного времени выхода."],
  T02: ["«Давайте посмотрим, как будет выглядеть ваш обычный выезд отсюда».", "Сверьте путь до машины, удобный выезд из квартала и запас времени в пробках."]
};

const intakeExtra = ["lead-date", "lead-rooms", "lead-detail", "lead-route-limit", "lead-place", "lead-transport"];
const optionalEpisodes = {
  U03: ["sale", "rent"], U07: ["outdoors", "shops", "sport"], U08: ["access", "storage"],
  U11: ["storage"], U15: ["sale", "rent"]
};
const hubSchoolSources = {
  [demoProject]: "https://t.me/s/school338official/24648?q=%23%D0%92%D0%A1%D0%95%D0%9B%D0%95%D0%9D%D0%9D%D0%90%D0%AF338",
  ostafevo: "https://www.amom.ru/assets/files/bulletin/2022/28/%D0%9C%D0%BE%D1%81%D0%BA%D0%BE%D0%B2%D1%81%D0%BA%D0%B8%D0%B9%20%D0%BC%D1%83%D0%BD%D0%B8%D1%86%D0%B8%D0%BF%D0%B0%D0%BB%D1%8C%D0%BD%D1%8B%D0%B9%20%D0%B2%D0%B5%D1%81%D1%82%D0%BD%D0%B8%D0%BA_%E2%84%96%2028%28329%29_10.11.2022_%D1%82%D0%BE%D0%BC_5.pdf",
  "prigorod-lesnoe": "https://minzhil.mosreg.ru/sobytiya/novosti-ministerstva/01-09-2023-14-36-44-1100-podmoskovnykh-shkolnikov-poshli-v-novuyu-shko"
};

function startManager(session, send) {
  const events = new AbortController();
  const options = { signal: events.signal };
  const catalogShare = startCatalogPublisher(session);
  const catalogPreview = startCatalogViewer(session);
  const routePlanner = startRoutePlanner(options, (field) => {
    if (field === "route-travel" && isTransportStory(currentScene) && ["U05", "U06"].includes(currentScene)) {
      byId("lead-transport").value = byId("route-travel").value;
      accents.set("U05", get("lead-transport") === "auto" ? 2 : 1);
      if (currentScene === "U05") show(true);
      else showKnownNeeds();
    }
    showMeetingSummary();
    meetingSelection.refresh();
  });
  const meetingSelection = startMeetingSelection(options, {
    getProject: () => currentProject, getRequest: meetingRequest, preferredProfile: selectedLiving,
    getAdditionalGoal, usePracticeLots: () => intakeDraft === sampleInputs.move && currentProject === demoProject,
    getRoute: (lot) => routePlanner.checksFor(lot.project, lotRouteScope(lot)).at(-1),
    openRoute(lot) {
      route.at(-1).routeLot = lot;
      showRouteControls(currentScene, currentProject);
      byId("route-planner").scrollIntoView({ block: "nearest" });
      byId("route-origin").focus({ preventScroll: true });
    },
    openLife(preview) { go("U10", demoProject, { ...preview, fromShortlist: true }); },
    onRemove(lot) {
      routePlanner.clear(lot.project, lotRouteScope(lot));
      for (const step of route) {
        if (step.routeLot === lot) delete step.routeLot;
      }
      showRouteControls(currentScene, currentProject);
      showMeetingSummary();
    }
  });
  const layoutLibrary = initLayoutLibrary(options, selectedLiving, (preview) => {
    route.at(-1).librarySelection = preview.lot.id;
    go("U10", demoProject, preview);
  });
  const sceneSeconds = (id) => (openingCues[id] || managerStory.scenes[id]).seconds;
  const branchSteps = new Map();
  for (const [gate, branches] of Object.entries(managerStory.gates)) {
    for (const branch of branches) {
      branch.scenes.forEach((id, i) => branchSteps.set(id, { gate, branch, i }));
    }
  }
  const storyStages = brandManagerContent.navigation;
  const stageMembership=storyStages.map(s=>({number:s.number,scenes:[...s.scenes]}));
  let skippedSlides=new Set();
  let activeAuthoringDoc={scenes:{}};
  function stageHidden(number){return number===10&&activeAuthoringDoc.scenes?.$global?.fields?.['stage-10-visibility']==='hidden';}
  const stageForScene = (id) => {
    const customStage=Number(activeAuthoringDoc.scenes?.['$slide:'+id]?.fields.stage);
    if(customStage)return storyStages.find(stage=>stage.number===customStage);
    const gate = publicStory.scenes[id]?.gate || id;
    const comparison = brandContent.comparisonStages[id];
    return storyStages.find(stage => comparison ? stage.number === comparison : (stage.scenes.includes(gate)||stageMembership.find(s=>s.number===stage.number)?.scenes.includes(gate)));
  };
  const chapters = storyStages.map(({title, detail, entry:id, number}) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "chapter";
    button.dataset.chapter = id;
    button.dataset.storyStage = number;
    button.title = `Этап ${number}. ${title}. ${detail}`;
    button.innerHTML = `<span class="chapter-number">${String(number).padStart(2, "0")}</span><span><b>${escaped(title)}</b><small>${escaped(detail)}</small></span>`;
    button.addEventListener("click", () => {
      const target=storyStages.find(stage=>stage.number===number).entry;
      if(!target||stageHidden(number))return;
      if (phaseFor(target) >= 0 && currentProject !== demoProject) go(projectSceneOrder[phaseFor(target)], currentProject);
      else{go(target);const root=RouteGraphModel.definition(activeAuthoringDoc,number).root;if(skippedSlides.has(root)){const next=routeGraph.next(root);if(next)go(next);else routeGraph.focus(root);}}
    }, options);
    item.append(button);
    return item;
  });
  byId("chapters").replaceChildren(...chapters);
  const chapterList = byId("chapters");
  const updateChapterScroll = () => {
    byId("chapter-prev").disabled = chapterList.scrollLeft < 2;
    byId("chapter-next").disabled = chapterList.scrollLeft + chapterList.clientWidth >= chapterList.scrollWidth - 2;
  };
  function ensureActiveChapter() {
    const active = chapterList.querySelector('[aria-current="step"]');
    if (active) {
      const item = active.getBoundingClientRect(), list = chapterList.getBoundingClientRect();
      if (item.right > list.right) chapterList.scrollLeft += item.right - list.right;
      else if (item.left < list.left) chapterList.scrollLeft -= list.left - item.left;
    }
    updateChapterScroll();
  }
  for (const [id, direction] of [["chapter-prev",-1],["chapter-next",1]]) byId(id).addEventListener("click",()=>chapterList.scrollBy({left:direction*chapterList.clientWidth*.75,behavior:"smooth"}),options);
  chapterList.addEventListener("scroll",updateChapterScroll,options);
  const chapterObserver = new ResizeObserver(ensureActiveChapter);chapterObserver.observe(chapterList);
  events.signal.addEventListener("abort",()=>chapterObserver.disconnect(),{once:true});
  const clientRelease=window.PresenterLiveInk?.enabled()?'0.55-final-ink1':'0.53-prefetch2';
  byId("client-link").href = `client.html?v=${clientRelease}&workspace=${PresenterWorkspace.id}#${session}`;
  let clientWindow;
  byId('client-link').addEventListener('click',event=>{
    if(event.button||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
    const message=byId('client-window-status');
    if(clientWindow&&!clientWindow.closed){event.preventDefault();clientWindow.focus();return;}
    const areaLeft=Number.isFinite(screen.availLeft)?screen.availLeft:0,areaTop=Number.isFinite(screen.availTop)?screen.availTop:0;
    const areaWidth=Math.max(100,screen.availWidth||1100),areaHeight=Math.max(100,screen.availHeight||760);
    const width=Math.min(1100,areaWidth),height=Math.min(760,Math.max(100,areaHeight-80));
    const left=areaLeft+Math.max(0,areaWidth-width),top=areaTop+Math.max(0,areaHeight-height-80);
    const opened=window.open('','samolet-client-'+PresenterWorkspace.id+'-'+session,`popup=yes,width=${width},height=${height},left=${left},top=${top},resizable=yes,scrollbars=yes`);
    if(!opened){if(message){message.hidden=false;message.textContent='Отдельное окно заблокировано браузером. Разрешите всплывающие окна; ссылка откроется обычным способом.';}return;}
    event.preventDefault();clientWindow=opened;
    try{if(opened.location.href!==byId('client-link').href){
      // Align a newly created window by its outer bounds, including browser chrome.
      // Reusing an existing client keeps the position chosen by the manager.
      if(opened.location.href==='about:blank'&&opened.outerWidth>0&&opened.outerHeight>0)opened.moveTo(areaLeft+Math.max(0,areaWidth-opened.outerWidth),areaTop+Math.max(0,areaHeight-opened.outerHeight));
      opened.location.href=byId('client-link').href;
    }}catch{opened.location=byId('client-link').href;}
    if(message){message.hidden=true;message.textContent='';}
    opened.focus();
  },options);
  byId("workspace").hidden = false;
  byId("show-actions").hidden = false;
  byId("lead-topic").replaceChildren(new Option("Пока неизвестно или другое", ""),
    ...Object.entries(intakeTopics).map(([id, topic]) => new Option(topic.label, id)));
  for (const [quick, source] of [["quick-purpose", "lead-purpose"], ["quick-topic", "lead-topic"]]) {
    byId(quick).replaceChildren(...Array.from(byId(source).options, item => new Option(item.text, item.value)));
  }
  byId("living-profile").replaceChildren(new Option("Общий сценарий", ""),
    ...Object.entries(livingProfiles).map(([id, profile]) => new Option(profile.label, id)));

  const get = (id) => byId(id).value;
  const multipleChoices=new Map(),graphChoices=new Map();let travelChoices=[];
  const selectedChoices=id=>multipleChoices.has(sceneKey(id))?multipleChoices.get(sceneKey(id)):inferredChoices(id);
  function displayedAccent(id=currentScene){
    // Answers plan future stories. Their separate frames are editor previews only.
    if(!document.body.classList.contains('editor-on')&&(['P04','U15'].includes(id)||meetingChoiceGroups().some(group=>group.scene===id&&group.kind==='answers')))return 0;
    return accents.get(sceneKey(id))||0;
  }
  function inferredChoices(id){
    if(hasAuthoredScreenType(id)||publicStory.scenes[id]?.custom){
      const fields=activeAuthoringDoc.scenes?.[(publicStory.scenes[id]?.custom?'$slide:':'$screen:')+id]?.fields||{};
      if(id==='U05'&&travelChoices.length)return Object.keys(fields).filter(k=>k.startsWith('transport-')&&travelChoices.includes(fields[k])).map(k=>Number(k.slice(10))).sort((a,b)=>a-b);
      if(fields['infer-known-needs']==='yes'){
        const group=meetingChoiceGroups().find(g=>g.scene===id&&g.kind==='answers');
        return PresenterNeedAutofill.defaults({options:group?.options||[],sources:explicitNeedSources(),topics:[get('lead-topic'),...additionalNeeds].filter(Boolean),blockedTopics:[...autofillBlockedTopics],children:get('lead-children'),purpose:get('lead-purpose'),finish:needsExtra.finish});
      }
      return [accents.get(sceneKey(id))||0].filter(Boolean);
    }
    if(id==='U05'&&travelChoices.length){const fields=activeAuthoringDoc.scenes?.['$screen:U05']?.fields||{};return [...new Set(travelChoices.map(mode=>{const key=Object.keys(fields).find(k=>k.startsWith('transport-')&&fields[k]===mode);return key?Number(key.slice(10)):mode==='auto'?2:mode==='mt'?1:0;})).values()].filter(Boolean).sort((a,b)=>a-b);}
    const config=id==='U07'?brandContent.infrastructure:sourceStoryExperience(id);if(!config||config.entry!==id)return [accents.get(sceneKey(id))||0].filter(Boolean);
    const topics=new Set([get('lead-topic'),...additionalNeeds]),values=[];
    if(config.stage===5||id==='U07'){
      if(get('lead-children')==='yes'||topics.has('school')||topics.has('daycare'))values.push(1);
      if(topics.has('sport')||topics.has('outdoors'))values.push(2);
      if(topics.has('work')||get('work')==='yes')values.push(3);
      if(get('lead-purpose')==='relative'||topics.has('health'))values.push(4);
    }else if(config.stage===8){
      if(get('lead-purpose')==='rent'||topics.has('rent'))values.push(2);
      if(get('lead-purpose')==='resale'||topics.has('sale'))values.push(3);
      if(!values.length)values.push(1);
    }else if(config.stage===6){
      if(get('lead-children')==='yes'||topics.has('school')||topics.has('daycare'))values.push(1);
      if(topics.has('sport')||topics.has('outdoors'))values.push(2);
      if(get('lead-purpose')==='relative')values.push(3);
    }
    return values.length?values:[accents.get(sceneKey(id))||0].filter(Boolean);
  }
  function toggleChoice(id,index){
    routeGraph.clearChoice(id);const selected=selectedChoices(id);if(index===0)graphChoices.delete(sceneKey(id));const next=index===0?[]:selected.includes(index)?selected.filter(n=>n!==index):[...selected,index].sort((a,b)=>a-b);
    multipleChoices.set(sceneKey(id),next);accents.set(sceneKey(id),next.includes(index)?index:next[0]||0);
    if(hasTransportAnswers(id)){
      travelChoices=next.map(n=>transportForAnswer(id,n)).filter(Boolean);byId('lead-transport').value=travelChoices[0]||'';
    }
    show(true);
  }
  let route;
  const routeGraph = window.PresenterRouteGraph = createRouteGraph({
    scene:()=>currentScene, mode:()=>get('lead-transport'),
    stage:()=>stageForScene(currentScene)?.number||1,
    inStage:id=>stageForScene(id)?.number===stageForScene(currentScene)?.number,
    available:id=>!stageHidden(stageForScene(id)?.number),completion:()=>navigationCompletion(),
    answer:id=>visualContexts[id]?.[(accents.get(sceneKey(id))||0)-1]?accents.get(sceneKey(id))||0:0,
    extraTargets:id=>graphChoices.get(sceneKey(id))||[],toggleTarget:toggleGraphChoice,answers:id=>selectedChoices(id),modes:()=>travelChoices.length?travelChoices:[get('lead-transport')].filter(Boolean),
    hasMultiple:id=>selectedChoices(id).length+(graphChoices.get(sceneKey(id))||[]).length>1,clearFork:id=>clearStoryChoice(id),recordTarget:(id,target,mode)=>recordGraphChoice(id,target,mode),
    active:()=>Boolean(stageForScene(currentScene)&&(isTransportStory(currentScene)||isInfrastructureStory(currentScene)||Boolean(isFollowingStory(currentScene)&&sourceStoryExperience(currentScene)?.choices.length)||skippedSlides.size||window.PresenterGraphEditor?.enabled()||window.PresenterGraphEditor?.hasGraph(stageForScene(currentScene)?.number)||(Array.isArray(visualContexts[currentScene])&&visualContexts[currentScene].some(Boolean)&&!isProjectOverview(currentScene)&&!isFollowingStory(currentScene)))),
    selectMode(mode){if(!['auto','mt','pd'].includes(mode))return;byId('lead-transport').value=mode;const fields=activeAuthoringDoc.scenes?.['$screen:U05']?.fields||{},slot=Object.keys(fields).find(key=>key.startsWith('transport-')&&fields[key]===mode);accents.set('U05',slot?Number(slot.slice(10)):mode==='auto'?2:mode==='mt'?1:0);},
    navigate:id=>{const choice=brandContent.infrastructure?.choices.find(c=>id.startsWith(c.branch+'.'));if(choice&&!hasAuthoredScreenType('U07'))accents.set('U07',choice.index);const config=sourceStoryExperience(id),following=config?.choices.find(choice=>id.startsWith(choice.branch+'.'));if(following&&!hasAuthoredScreenType(config.entry))accents.set(config.entry,following.index);go(id);}, changed(){if(route?.length)show(true);}
  });
  let order = managerStory.main;
  let answers = {};
  let additionalNeeds = new Set();
  let autofillSeen=new Set(),autofillBlockedFields=new Set(),autofillBlockedTopics=new Set(),autofillOwnedFields=new Map(),autofillOwnedTopics=new Set(),autofillPreviewKeys=new Set();
  let needsExtra = {};
  let intakeDraft;
  let intakeEditing;
  let confirmedTopic;
  let recentTopic;
  let lastLeadBudget;
  let lastLeadRooms;
  let livingOverride;
  const notes = new Map();
  const admissions = new Map();
  const accents = new Map();
  let catalog;
  let usedGates = new Set();
  let began;
  let mouse;
  let frame = null;
  const liveInk = window.PresenterLiveInk?.createManager(stage, schedulePublish) || null;
  const hub = byId("project-hub");
  const copyDialog = byId("copy-comparison");
  const copyEdition = byId("copy-edition");
  const cueFields = [["cue-title", "Подсказка"], ["cue", "Реплика"], ["cue-action", "Действие"], ["cue-outcome", "Результат"], ["cue-proof", "Проверка"]];
  copyEdition.value = "brand";
  const edition = () => copyEdition.value;

  function setCueCopy(id, original, revised = "") {
    const element = byId(id);
    element.dataset.copy = original;
    element.dataset.revised = revised;
    element.textContent = copyLine(original, edition(), revised);
  }

  function compareCopy() {
    const client = comparisonFrameCopy();
    const oldCue = openingCues[currentScene] || managerStory.scenes[currentScene];
    const fields = ["title", "cue", "action", "outcome", "proof"];
    const manager = cueFields.map(([id, label], i) => [label, oldCue?.[fields[i]] || byId(id).dataset.copy, "", oldCue?.revisedAction && fields[i] === "action" ? oldCue.revisedAction : ""]).filter(([, original]) => original);
    const brandClient = comparisonFrameCopy("brand");
    const comparedProfile = route.at(-1)?.lifePreview?.key || (currentProject === demoProject && isLivingScene(currentScene) ? selectedLiving() : "");
    const brandCue = brandCueFor(currentScene, oldCue, comparedProfile);
    const brandManager = cueFields.map(([id, label], i) => [label, edition() === "brand" ? byId(id).textContent : brandCue?.[fields[i]] || byId(id).textContent]);
    if (["U19", "U20"].includes(currentScene)) {
      manager.push(["Первый лот", "—", "", firstLotCheckText(meetingRequest())]);
    }
    byId("copy-comparison-scene").textContent = `Кадр ${currentScene} · одни вводные, тексты и иллюстрации редакций могут отличаться`;
    const editions = [
      ["", "Исходная v0.7"],
      ["kimi", "Редакция Kimi"],
      ["revised", "Рабочая v0.8"],
      ["gemini", "Gemini 3.8 Flash"],
      ["deepseek", "DeepSeek V4.1 Flash"],
      ["brand", "Бренд · рабочая редакция"]
    ];
    function rows(items) {
      const counts = new Map();
      return new Map(items.map(item => {
        const key = `${item[0]}:${counts.get(item[0]) || 0}`;
        counts.set(item[0], (counts.get(item[0]) || 0) + 1);
        return [key, item];
      }));
    }
    const table = (heading, items, brandItems) => {
      const originalRows = rows(items), brandRows = rows(brandItems);
      const keys = [...new Set([...originalRows.keys(), ...brandRows.keys()])];
      return `<h3>${heading}</h3><table>
      <thead><tr><th scope="col">Элемент</th>${editions.map(([, title]) => `<th scope="col">${title}</th>`).join("")}</tr></thead>
      <tbody>${keys.map(key => {
        const [label, original = "—", prefix = "", revised] = originalRows.get(key) || [brandRows.get(key)[0]];
        const working = copyLine(original, "revised", revised);
        const columns = editions.map(([version]) => {
          const text = version === "brand" ? brandRows.get(key)?.[1] || "—" : copyLine(original, version, revised);
          const reference = ["gemini", "deepseek"].includes(version) ? working : original;
          return `<td${reference !== text ? ' class="copy-edited"' : ""}>${escaped((version === "brand" ? "" : prefix) + text)}</td>`;
        }).join("");
        return `<tr><th scope="row">${label}</th>${columns}</tr>`;
      }).join("")}</tbody></table>`;
    };
    byId("copy-comparison-body").innerHTML = table("Клиентский экран", client, brandClient) + table("Реплики и подсказки менеджера", manager, brandManager);
    copyDialog.showModal();
  }

  const sceneKey = (id = currentScene, project = currentProject) => project === demoProject ? id : `${project}/${id}`;

  const needsDialog=byId("needs-dialog");
  let resettingNeeds=false;
  const needsBindings={purpose:"lead-purpose",children:"lead-children",topic:"lead-topic",rooms:"lead-rooms",budget:"lead-budget",when:"lead-when",date:"lead-date",transport:"lead-transport",place:"lead-place",detail:"lead-detail"};
  for(const key of ["purpose","topic","rooms","when"])byId("needs-"+key).replaceChildren(...Array.from(byId(needsBindings[key]).options,o=>new Option(o.text,o.value)));
  const needsGroups={"needs-infrastructure":{school:"Школа",daycare:"Детский сад",outdoors:"Парки и прогулки",health:"Поликлиники и аптеки",shops:"Магазины и кафе",sport:"Спорт"},"needs-transport-topics":{commute:"Дорога до важных мест",parking:"Поездки на машине"},"needs-comfort":{access:"Удобный вход",storage:"Места для хранения",work:"Место для работы",finish:"Готовность к въезду"}};
  for(const[id,topics]of Object.entries(needsGroups))for(const[key,label]of Object.entries(topics)){
    const item=document.createElement("label"),input=document.createElement("input"),span=document.createElement("span");input.type="checkbox";input.name="topics";input.value=key;span.textContent=label;item.append(input,span);input.onchange=()=>{if(!input.checked&&byId("needs-topic").value===key)byId("needs-topic").value="";};byId(id).append(item);
  }
  byId('needs-topic').addEventListener('change',()=>{const value=byId('needs-topic').value;needsDialog.querySelectorAll('input[name="topics"]').forEach(input=>{if(input.value===value)input.checked=true;});},options);
  const extraFields=["property","region","location","payment","area","floor","finish","plan-feature","view","text"];
  for(const[value,label]of [['mt','Общественный транспорт'],['auto','На машине'],['pd','Пешком']]){
    const item=document.createElement('label'),input=document.createElement('input');input.type='checkbox';input.name='travel-modes';input.value=value;const span=document.createElement('span');span.textContent=label;item.append(input,span);input.onchange=()=>{
      const field=byId('needs-choice-groups').querySelector('[data-choice-group="answer:U05"]');if(!field)return;
      const modes=[...needsDialog.querySelectorAll('input[name="travel-modes"]:checked')].map(i=>i.value),options=meetingChoiceGroups().find(g=>g.id==='answer:U05')?.options||[];
      if(!options.some(o=>o.transport||transportForAnswer('U05',o.value)))return;
      const values=modes.map(mode=>options.find(o=>(o.transport||transportForAnswer('U05',o.value))===mode)?.value);
      field.querySelectorAll('input').forEach(i=>i.checked=values.includes(Number(i.value)));field.dataset.dirty='true';
    };byId('needs-travel-modes').append(item);
  }
  byId('needs-transport').hidden=true;byId('needs-transport').previousElementSibling.hidden=true;
  function updateNeedsRanges(){byId("needs-area-value").textContent=`от 14 до ${byId("needs-area").value} м²`;byId("needs-floor-value").textContent=byId("needs-floor").value==="0"?"не важно":`до ${byId("needs-floor").value}`;}
  function openNeedsDialog(){
    resettingNeeds=false;cleanReviewedTransportNeeds();syncChoiceNeeds();byId('needs-story-selections').open=false;
    for(const[key,source]of Object.entries(needsBindings))byId("needs-"+key).value=get(source);
    for(const key of extraFields)byId("needs-"+key).value=needsExtra[key]??({property:"flat",region:"Москва и Московская область",area:"150",floor:"0"}[key]||"");
    const topics=new Set([...additionalNeeds,...meetingTopics(),get("lead-topic")].filter(topic=>!autofillBlockedTopics.has(topic)));
    needsDialog.querySelectorAll('input[name="topics"]').forEach(input=>input.checked=topics.has(input.value));
    needsDialog.querySelectorAll('input[name="preferences"]').forEach(input=>input.checked=needsExtra.preferences?.includes(input.value)||false);
    needsDialog.querySelectorAll('input[name="travel-modes"]').forEach(input=>input.checked=(travelChoices.length?travelChoices:[get('lead-transport')]).includes(input.value));needsDialog.dataset.travelBefore=JSON.stringify([...needsDialog.querySelectorAll('input[name="travel-modes"]:checked')].map(i=>i.value).sort());
    needsDialog.dataset.beforeAutofill=JSON.stringify({fields:Object.fromEntries([...Object.keys(needsBindings),...extraFields].map(key=>[key,byId("needs-"+key).value])),topics:[...needsDialog.querySelectorAll('input[name="topics"]:checked')].map(i=>i.value)});
    byId("needs-distribute-status").textContent="";updateNeedsRanges();renderMeetingChoices();needsDialog.showModal();
  }
  byId("needs-close").addEventListener("click",()=>needsDialog.close(),options);
  for(const id of ["needs-area","needs-floor"])byId(id).addEventListener("input",updateNeedsRanges,options);
  byId("needs-reset").addEventListener("click",()=>{resettingNeeds=true;byId("needs-form").reset();byId('needs-choice-groups').querySelectorAll('input[type=checkbox]').forEach(input=>input.checked=false);byId('needs-choice-groups').querySelectorAll('[data-choice-group]').forEach(group=>group.dataset.dirty='true');updateNeedsRanges();byId("needs-distribute-status").textContent="";},options);
  byId("needs-distribute").addEventListener("click",()=>{
    const text=byId("needs-text").value.toLowerCase();const words={school:/школ/,daycare:/детский сад|детского сада|садик/,outdoors:/парк|лес|прогул/,health:/поликлин|аптек|медицин/,shops:/магазин|кафе/,sport:/спорт|бассейн/,commute:/метро|дорог|ездить|добираться/,parking:/машин|парков|паркинг/,access:/без ступен|коляск|вход/,storage:/хранен|кладов|гардероб/,work:/кабинет|работа дома|работать дома|удален|удалён/,finish:/отделк|въезд|въехать/};let count=0;
    needsDialog.querySelectorAll('input[name="topics"]').forEach(input=>{if(words[input.value]?.test(text)){input.checked=true;count++;}});
    if(!byId("needs-purpose").value){if(/для себя/.test(text))byId("needs-purpose").value="self";else if(/для родителей/.test(text))byId("needs-purpose").value="relative";else if(/сдавать|сдач\w* в аренду/.test(text))byId("needs-purpose").value="rent";}
    if(!byId("needs-children").value){if(/без детей/.test(text))byId("needs-children").value="no";else if(/с детьми/.test(text))byId("needs-children").value="yes";}
    if(!byId("needs-topic").value)byId("needs-topic").value=needsDialog.querySelector('input[name="topics"]:checked')?.value||"";
    byId("needs-distribute-status").textContent=`Выделено тем: ${count}. Проверьте отметки перед сохранением.`;
  },options);
  byId("needs-form").addEventListener("submit",event=>{
    event.preventDefault();if(!event.currentTarget.reportValidity())return;
    const changedChoices=[...byId('needs-choice-groups').querySelectorAll('[data-choice-group][data-dirty=true]')];const transportGroup=changedChoices.find(g=>g.dataset.choiceScene==='U05'&&g.dataset.kind==='answers');
    if(resettingNeeds){multipleChoices.clear();graphChoices.clear();accents.clear();routeGraph.clearChoice();autofillSeen.clear();autofillBlockedFields.clear();autofillBlockedTopics.clear();autofillOwnedFields.clear();autofillOwnedTopics.clear();autofillPreviewKeys.clear();}
    else{const before=JSON.parse(needsDialog.dataset.beforeAutofill||'{}');for(const key of [...Object.keys(needsBindings),...extraFields]){const value=byId('needs-'+key).value;if(before.fields?.[key]!==value){autofillOwnedFields.delete(key);if(!value)autofillBlockedFields.add(key);else autofillBlockedFields.delete(key);}}needsDialog.querySelectorAll('input[name="topics"]').forEach(input=>{if(input.checked!==before.topics?.includes(input.value))autofillOwnedTopics.delete(input.value);if(input.checked)autofillBlockedTopics.delete(input.value);else if(before.topics?.includes(input.value))autofillBlockedTopics.add(input.value);});}
    for(const[key,target]of Object.entries(needsBindings))byId(target).value=byId("needs-"+key).value;
    travelChoices=[...needsDialog.querySelectorAll('input[name="travel-modes"]:checked')].map(input=>input.value);byId('lead-transport').value=travelChoices[0]||'';
    if(!transportGroup&&hasTransportAnswers('U05')&&needsDialog.dataset.travelBefore!==JSON.stringify([...travelChoices].sort())){multipleChoices.delete('U05');accents.delete('U05');routeGraph.clearChoice('U05');}
    additionalNeeds=new Set([...needsDialog.querySelectorAll('input[name="topics"]:checked')].map(input=>input.value));
    needsExtra=Object.fromEntries(extraFields.map(key=>[key,byId("needs-"+key).value]));needsExtra.preferences=[...needsDialog.querySelectorAll('input[name="preferences"]:checked')].map(input=>input.value);
    if(needsExtra.finish)additionalNeeds.add("finish");if(needsExtra["plan-feature"]==="Место для работы")additionalNeeds.add("work");
    if(!resettingNeeds)for(const group of changedChoices){const values=[...group.querySelectorAll('input:checked')].map(input=>group.dataset.kind==='answers'?Number(input.value):input.value);setMeetingChoice(group.dataset.choiceScene,group.dataset.kind,values);}
    syncChoiceNeeds(true);confirmIntake();intakeDraft={...intakeDraft,purpose:get("lead-purpose"),children:get("lead-children"),topic:get("lead-topic"),userSaved:true};needsDialog.close();show(true);
  },options);

  function nextMain(id) {
    if (id === "U12") return "U16";
    if (id === "U16") return "U20";
    const index = order.indexOf(id);
    if (index >= 0) return order[index + 1];
    const fullIndex = managerStory.main.indexOf(id);
    return fullIndex >= 0 ? managerStory.main.slice(fullIndex + 1).find(scene => order.includes(scene)) : undefined;
  }

  function nextFor(id) {
    if(id==='U20'&&stageHidden(10))return undefined;
    if(!activeAuthoringDoc.layout?.['story-links-nine']){
      if(isApartmentWelcome(id)){const film=apartmentFilmTarget();if(film)return film;}
      updateMeetingClosing();
    if(activeAuthoringDoc.scenes?.['$slide:'+id]?.fields.role==='apartment-film')return 'B09';
    }
    if (routeGraph.handles(id)) return routeGraph.next(id);
    if (id === "U12") return "U16";
    if (id === "U16") return "U20";
    if (Object.hasOwn(projectScenes, id)) return projectSceneOrder[phaseFor(id) + 1];
    const openingIndex = openingOrder.indexOf(id);
    if (openingIndex >= 0) return openingOrder[openingIndex + 1] || order[0];
    const step = branchSteps.get(id);
    if ((id === "U15" || (step?.gate === "U15" && step.i === step.branch.scenes.length - 1)) && futureReviewReturn()) {
      return futureReviewReturn();
    }
    return step ? step.branch.scenes[step.i + 1] || nextMain(step.gate) : nextMain(id);
  }

  function futureReviewReturn() {
    return route.findLast((step) => step.id === "U15")?.futureReturn;
  }

  function suggestedNext(id) {
    const next = nextFor(id);
    const branch = branchSteps.get(id);
    if (!next || currentProject !== demoProject || (branch && branch.i < branch.branch.scenes.length - 1)) return next;
    const topics = meetingTopics();
    let suggested = next;
    while (optionalEpisodes[suggested] && !storyStages.some(stage => stage.entry === suggested) && !(suggested === "U15" && (edition() === "brand" || intakeDraft === sampleInputs.move))
      && !optionalEpisodes[suggested].some((topic) => topics.includes(topic))) {
      suggested = nextMain(suggested);
    }
    return suggested;
  }

  function currentPoint() {
    if (!mouse) return null;
    const target = document.elementFromPoint(mouse.x, mouse.y)?.closest("[data-anchor]");
    if (!target || !stage.contains(target)) return null;
    const rect = target.getBoundingClientRect();
    return { block: target.dataset.anchor, x: (mouse.x - rect.left) / rect.width, y: (mouse.y - rect.top) / rect.height };
  }

  function publish() {
    updateMeetingClosing();
    persistMeeting();
    const living = currentLiving;
    const accent = living || isProjectOverview(currentScene) ? 0 : displayedAccent();
    const state = {
      scene: currentScene, position: currentPosition(), point: currentPoint(),
      ...(edition() && { edition: edition() }),
      ...(currentProject !== demoProject && { project: currentProject }),
      ...(living && { living }),
      ...(currentLivingApproximate && { livingApproximate: true }),
      ...(accent && { accent }),
      ...(currentScene === "U20" && catalog ? { catalog } : {}),
      ...(isMeetingClosing()?{closing:closingProjection()}: {})
    };
    if (liveInk) state.liveInk = liveInk.snapshot(state);
    send(state);
  }

  function schedulePublish() {
    if (frame !== null) return;
    const schedule = liveInk ? callback => setTimeout(callback, 33) : requestAnimationFrame;
    frame = schedule(() => {
      frame = null;
      publish();
    });
  }

  function allowed(branch) {
    return {
      F01: () => answers.children !== "no" && answers.school === "school",
      F02: () => answers.children !== "no" && answers.school === "daycare",
      L02: () => answers.work === "yes",
      L03: () => answers.children === "yes",
      I01: () => answers.future === "sale",
      I02: () => answers.future === "rent"
    }[branch.id]?.() ?? true;
  }

  function hasBranchTime(gate) {
    const elapsed = began === undefined ? 0 : Math.max(0, (performance.now() - began) / 1000);
    const pivot = order.indexOf(gate);
    const openingSeconds = openingOrder.reduce((sum, id) => sum + sceneSeconds(id), 0);
    const planned = order.slice(0, pivot + 1).reduce((sum, id) => sum + sceneSeconds(id), openingSeconds + usedGates.size * 75);
    const remaining = order.slice(pivot + 1).reduce((sum, id) => sum + sceneSeconds(id), 0);
    return Math.max(planned, elapsed) + remaining + 75 + 20 <= 720;
  }

  function showBranches(id) {
    const box = byId("branch-options");
    if(isInfrastructureStory(id)||isFollowingStory(id)){box.hidden=true;box.replaceChildren();return;}
    const transport = id === "U05" && visualContexts.U05[accents.get(id) - 1]?.branch;
    if (isTransportStory(id)) {
      const choices = id === "U05" && (transport||routeGraph.selection(id)) ? routeGraph.targets(id).filter(target=>!["U06","U07"].includes(target)) : [];
      box.replaceChildren();box.hidden=!choices.length;
      if(choices.length){const heading=document.createElement('p');heading.className='eyebrow';heading.textContent='Выбранная история';box.append(heading);}
      for(const target of choices){const button=document.createElement('button');button.type='button';button.className='branch-option';button.dataset.branch=target.split('.')[0];button.dataset.routeTopic=target;button.textContent=routeGraph.label(target);button.onclick=()=>routeGraph.open(target);box.append(button);}
      return;
    }
    const choices = managerStory.gates[id]?.filter((branch) => allowed(branch) && (id !== "U05" || branch.id === transport)) || [];
    box.replaceChildren();
    box.hidden = !choices.length;
    if (box.hidden) return;
    const heading = document.createElement("p");
    heading.className = "eyebrow";
    heading.textContent = isTransportStory(id) ? "Подробнее о поездке" : "Готовые ветки · 1:15";
    box.append(heading);
    if (order.length < managerStory.main.length || !hasBranchTime(id)) {
      const status = document.createElement("p");
      status.className = "footnote";
      status.textContent = "Если открываете разбор, можно пропустить менее важный эпизод дальше по истории.";
      box.append(status);
    }
    for (const branch of choices) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "branch-option";
      button.dataset.branch = branch.id;
      button.innerHTML = `<b>${escaped(branch.title)}</b><small>${escaped(branch.condition)}</small>`;
      button.addEventListener("click", () => {
        if (currentScene !== id) return;
        usedGates.add(id);
        go(branch.scenes[0]);
      }, { once: true });
      box.append(button);
    }
  }

  function showSelectionResult() {
    const outcome = get("selection-result");
    byId("selection-guide").textContent = {
      found: "Сравните одну или две квартиры по цене и главному условию. Затем согласуйте просмотр или проверку условий брони.",
      empty: "Если клиент согласен изменить одно условие, вернитесь к фильтрам.",
      price: "Сохраните предел цены. Уточните, какую одну характеристику можно изменить, или предложите сравнить проект в хабе.",
      timing: "Уточните предельную дату въезда. Сверьте готовый корпус или вернитесь к проектам для сравнения.",
      error: "Сохраните условия, дайте ссылку и договоритесь о повторной проверке.",
      visit: "Назовите одну квартиру или корпус и предложите два времени для просмотра. Запишите, что проверите на месте.",
      booking: "Откройте карточку выбранного лота. Сверьте актуальную цену, условия и срок брони перед решением клиента."
    }[outcome] || "Актуальные цены и наличие проверяются на сайте.";
    const fallback = byId("selection-fallback");
    fallback.hidden = !["empty", "error"].includes(outcome);
    fallback.innerHTML = fallback.hidden ? "" : `<p class="footnote">Проверьте другую витрину с теми же фильтрами. У витрин разная выдача.</p>
      ${externalLink(catalogUrl(catalog), "Список Самолёта")} ${externalLink(catalogUrl(catalog, "samolet-plus"), "Самолёт Плюс")}`;
    if (currentScene === "U20") byId("back").textContent = outcome === "empty" ? "Уточнить фильтры" : "К критериям";
  }

  function showVisualControls(id) {
    const choices = hasAuthoredScreenType(id) || isProjectOverview(id) || isInfrastructureStory(id) || isFollowingStory(id) || (isTransportStory(id) && id !== "U05") || ["P04", "U15"].includes(id) || id.startsWith('C-') || currentLiving ? undefined : visualContexts[id];
    byId("visual-controls").hidden = !choices;
    const options = byId("visual-options");
    options.replaceChildren();
    if (!choices) return;
    byId("visual-controls").querySelector("legend").textContent = isTransportStory(id) ? "Способ поездки" : "Сегмент и потребность";
    const selected = accents.get(sceneKey(id)) || 0;
    byId("visual-guide").textContent = "Сохраните одну или несколько потребностей. Выбранные истории начнутся по кнопке «Далее».";
    if (id === "U05") showTravelCue();
    for (const [index, title] of [id === "U05" ? "Пока не уточнили" : "Общий сценарий", ...choices.map(({ control }) => control)].entries()) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = isTransportStory(id) && index ? ['','Общественный транспорт','Личный автомобиль'][index] || title : title;
      button.setAttribute("aria-pressed", String(selectedChoices(id).includes(index)||index===0&&!selectedChoices(id).length));
      button.addEventListener("click", () => {
        if(routeGraph.handles(id)){toggleChoice(id,index);return;}
        toggleChoice(id,index);
      });
      options.append(button);
    }
    showGraphTravelChoices(id);
  }
  function showGraphTravelChoices(id){
    if(id!=='U05'||!isTransportStory(id)||byId('visual-controls').hidden)return;
    const options=byId('visual-options'),selectedBranch=routeGraph.selection(id);options.querySelectorAll('[data-graph-choice]').forEach(node=>node.remove());
    [...options.children].forEach((button,i)=>button.setAttribute('aria-pressed',String(selectedChoices(id).includes(i)||i===0&&!selectedChoices(id).length&&!routeGraph.selections(id).length)));
    for(const choice of routeGraph.extraChoices(id)){const button=document.createElement('button');button.type='button';button.dataset.graphChoice=choice.id;button.textContent=choice.title;button.setAttribute('aria-pressed',String(routeGraph.selections(id).includes(choice.id)));button.onclick=()=>routeGraph.toggle(id,choice.id);options.append(button);}
  }

  function infrastructureMapQuery(id){
    for(const[key,record]of Object.entries(activeAuthoringDoc.scenes||{})){
      if(!key.startsWith('['))continue;
      try{
        const parts=JSON.parse(key),query=record.fields?.['manager-map-query'];
        if(parts[0]===demoProject&&parts[1]===id&&parts[2]==='brand'&&parts[4]===0&&typeof query==='string'&&query.trim())return query.trim();
      }catch(_){}
    }
    return brandManagerContent.scenes[id]?.mapQuery||'инфраструктура Эко Бунино';
  }
  function showInfrastructureControls(id){
    const active=isInfrastructureStory(id)||(edition()==='brand'&&demoProject===currentProject&&stageForScene(id)?.number===5);
    const box=byId('infrastructure-controls');box.hidden=!active;if(!active)return;
    const config=brandContent.infrastructure,atChoice=id===config.entry||id===config.merge,authored=hasAuthoredScreenType(id);
    byId('infrastructure-heading').hidden=byId('infrastructure-guide').hidden=authored&&id===config.entry;
    byId('infrastructure-heading').textContent=id===config.entry?'Что важно в повседневной жизни':id===config.merge?'Другие важные темы':'Выбранная история';
    byId('infrastructure-guide').textContent=atChoice?'Можно выбрать несколько историй. Пройдем их по порядку, затем вернемся к общему итогу.':slideTitle(id,activeAuthoringDoc)||'История инфраструктуры';
    const options=byId('infrastructure-options');options.replaceChildren();options.hidden=!atChoice||authored;
    if(atChoice&&!authored)for(const choice of config.choices){const button=document.createElement('button');button.type='button';button.textContent=choice.title;button.dataset.infrastructureChoice=choice.index;button.setAttribute('aria-pressed',String(selectedChoices(config.entry).includes(choice.index)));button.onclick=()=>toggleChoice(config.entry,choice.index);options.append(button);}
    const gallery=byId('infrastructure-gallery'),images=brandContent.scenes[id]?.gallery||[];gallery.replaceChildren();gallery.hidden=authored||images.length<2;
    if(!gallery.hidden)images.forEach((image,i)=>{const button=document.createElement('button');button.type='button';button.textContent=image.control;button.dataset.infrastructurePhoto=i+1;button.setAttribute('aria-pressed',String((accents.get(sceneKey(id))||1)===i+1));button.onclick=()=>{accents.set(sceneKey(id),i+1);show(true);};gallery.append(button);});
    byId('infrastructure-change').hidden=atChoice||authored;
    byId('infrastructure-map').href='https://yandex.ru/maps/?text='+encodeURIComponent(infrastructureMapQuery(id));
  }
  byId('infrastructure-change').addEventListener('click',()=>go('U07'),options);
  function inferInfrastructureChoice(){
    if(get('lead-purpose')==='relative')return 4;
    if(get('lead-children')==='yes'||['school','daycare'].includes(get('lead-topic')))return 1;
    if(get('lead-topic')==='work'||get('work')==='yes'||additionalNeeds.has('work'))return 3;
    if(['sport','outdoors'].includes(get('lead-topic'))||additionalNeeds.has('sport'))return 2;
    return 0;
  }

  function inferFollowingChoice(config){
    if(config.stage===6){if(get('lead-purpose')==='relative')return 3;if(get('lead-children')==='yes')return 1;if(['sport','outdoors'].includes(get('lead-topic')))return 2;return 0;}
    if(config.stage===7)return get('lead-topic')==='access'?5:0;
    if(config.stage===8)return get('lead-purpose')==='rent'||get('lead-topic')==='rent'?2:get('lead-purpose')==='resale'||get('lead-topic')==='sale'?3:1;
    if(config.stage===10){const value=needsExtra.finish||'';return /white/i.test(value)?2:/улучш/i.test(value)?4:/готов/i.test(value)?3:/без отдел/i.test(value)?1:0;}
    return 0;
  }
  function showFollowingControls(id){
    const box=byId('experience-controls'),config=isFollowingStory(id)&&sourceStoryExperience(id);box.hidden=!config||(config.stage===6&&id===config.merge);if(box.hidden)return;
    const atChoice=id===config.entry||id===config.merge,authored=hasAuthoredScreenType(id),selected=accents.get(config.entry)||0;
    const current=config.choices.find(choice=>id.startsWith(choice.branch+'.'))||config.choices.find(choice=>choice.index===selected);
    byId('experience-heading').textContent=config.choices.length?(atChoice?'Что рассмотрим подробнее':'Выбранная история'):'От запроса к конкретной квартире';
    byId('experience-guide').textContent=config.choices.length?(atChoice?'Выберите одну или несколько тем. Каждую покажем целиком, затем перейдем к следующей.':current?.title||''):'Сохраненные потребности остаются перед вами. Уточняйте только то, что меняет выбор квартиры.';
    const options=byId('experience-options');options.replaceChildren();options.hidden=!atChoice||authored||!config.choices.length;
    if(!options.hidden)for(const choice of config.choices){const button=document.createElement('button');button.type='button';button.dataset.experienceChoice=choice.index;button.textContent=choice.title;button.setAttribute('aria-pressed',String(selectedChoices(config.entry).includes(choice.index)));button.onclick=()=>toggleChoice(config.entry,choice.index);options.append(button);}
    byId('experience-change').hidden=atChoice||authored||!config.choices.length;
    const query=brandManagerContent.scenes[id]?.mapQuery;byId('experience-map').hidden=!query;byId('experience-map').href='https://yandex.ru/maps/?text='+encodeURIComponent(query||'Эко Бунино');
  }
  byId('experience-change').addEventListener('click',()=>{const config=sourceStoryExperience(currentScene);if(config)go(config.entry);},options);

  function showTravelCue() {
    if (isTransportStory("U05")) {
      const original = visualContexts.U05[accents.get("U05") - 1];
      const frame = brandVisualOption("U05", accents.get("U05"), original) || brandContent.scenes.U05;
      setCueCopy("cue", "«" + frame.context + "»");
      setCueCopy("cue-action", brandManagerContent.scenes.U05.action);
      return;
    }
    const choice = visualContexts.U05[accents.get("U05") - 1];
    const [cue, action] = travelCues[choice?.branch] || [managerStory.scenes.U05.cue, managerStory.scenes.U05.action];
    setCueCopy("cue", cue);
    setCueCopy("cue-action", action);
  }

  function selectedIntroAccent() {
    if(hasAuthoredScreenType('U01'))return accents.get('U01')||0;
    if (!byId("tailor-intro").checked) return 0;
    return visualContexts.U01.findIndex(item => item?.topic === get("lead-topic")) + 1;
  }

  function showIntakePreview() {
    const option = visualContexts.U01[selectedIntroAccent() - 1];
    const artwork = option?.artwork || audienceScenes.U01[1];
    byId("intake-preview-image").src = artworkUrl(artwork);
    byId("intake-preview-label").textContent = option?.labels[option.step - 1] || "Общий вид квартала";
  }

  function updateIntakeArtwork() {
    const topic = get("lead-topic");
    const purpose = get("lead-purpose");
    const artworkPurpose = { upgrade: "self", "child-home": "relative", independent: "self", rent: "investment", resale: "investment" }[purpose] || purpose;
    byId("intake-children").hidden = purpose !== "self" || (!intakeEditing && Boolean(intakeDraft.children));
    const accent = visualContexts.P04.findIndex((option) => topic ? option.topic === topic : option.purpose === artworkPurpose) + 1;
    accents.set("P04", accent);
    applyVisualAccent(displayedAccent());
    showIntakePreview();
    publish();
  }

  function showIntake() {
    const verify = !intakeEditing && intakeDraft.purpose && intakeDraft.topic;
    byId("intake-title").textContent = verify ? "Сверить то, что уже известно" : "Уточнить только недостающее";
    byId("intake-purpose").hidden = !intakeEditing && Boolean(intakeDraft.purpose);
    byId("intake-topic").hidden = !intakeEditing && Boolean(intakeDraft.topic);
    byId("intake-children").hidden = get("lead-purpose") !== "self" || (!intakeEditing && Boolean(intakeDraft.children));
    byId("intake-edit").hidden = intakeEditing || (!intakeDraft.purpose && !intakeDraft.topic);
    const purpose = intakeDraft.purpose && byId("lead-purpose").querySelector(`option[value="${intakeDraft.purpose}"]`).textContent;
    const topic = intakeTopics[intakeDraft.topic]?.label;
    const household = intakeDraft.children === "yes" ? "С детьми" : intakeDraft.children === "no" ? "Без детей" : "";
    const summary = [purpose, household, topic].filter(Boolean).join(" · ");
    byId("intake-summary").textContent = summary ? `${intakeDraft.userSaved ? "Подтверждено на встрече" : "Из учебной заявки"} · ${summary}` : "";
    byId("intake-summary").hidden = !summary || intakeEditing;
    setCueCopy("cue", verify ? `«Правильно понимаю, что сейчас главное — ${topic.toLowerCase()}?»`
      : byId("intake-purpose").hidden ? "«Что сильнее всего повлияет на выбор?»"
      : byId("intake-topic").hidden ? "«Для кого выбираете квартиру?»" : openingCues.P04.cue);
    setCueCopy("cue-action", verify ? "Подтвердите одну задачу в разговоре. Если она изменилась, уточните вводные." : openingCues.P04.action);
    byId("next").textContent = route.at(-1).editingRequest ? "Сохранить и вернуться"
      : verify ? "Подтвердить и продолжить" : "К компании и выбору проекта";
    showIntakePreview();
  }

  function confirmIntake() {
    const previous = intakeTopics[confirmedTopic];
    const previousPurpose = answers.purpose;
    const previousGoal = getAdditionalGoal();
    answers.purpose = get("lead-purpose");
    livingOverride = undefined;
    const budget = get("lead-budget");
    if (budget || get("price-limit") === lastLeadBudget) byId("price-limit").value = budget;
    lastLeadBudget = budget;
    const rooms = get("lead-rooms");
    if (rooms || get("room-count") === lastLeadRooms) byId("room-count").value = rooms;
    lastLeadRooms = rooms;
    answers.children = get("lead-children");
    byId("children").value = answers.children;
    confirmedTopic = get("lead-topic");
    const topic = intakeTopics[confirmedTopic];
    if (previous?.field && previous.field !== topic?.field && answers[previous.field] === previous.value) {
      delete answers[previous.field];
      if (get(previous.field) === previous.value) byId(previous.field).value = "";
    }
    if (topic?.field) {
      answers[topic.field] = topic.value;
      byId(topic.field).value = topic.value;
    }
    const future = investmentGoals[answers.purpose];
    if (future) setFutureGoal(future);
    else if (previousPurpose && previousPurpose !== answers.purpose && topic?.field !== "future") setFutureGoal("");
    if (previousGoal && previousGoal !== getAdditionalGoal()) meetingSelection.clearFuture(previousGoal);
    if (get("lead-detail").trim() || !get("priority").trim() || get("priority") === previous?.label) {
      byId("priority").value = get("lead-detail").trim() || topic?.label || "";
    }
    const transport = get("lead-transport");
    if (transport) accents.set("U05", transport === "auto" ? 2 : 1);
    if (["school", "daycare", "work"].includes(confirmedTopic)) {
      accents.set("U02", ecoVisualTopics.U02.indexOf(confirmedTopic) + 1);
    }
    accents.set("U01", selectedIntroAccent());
    syncSchoolControl();
  }

  function getAdditionalGoal() {
    return answers.purpose && !investmentGoals[answers.purpose] && answers.purpose !== "investment"
      && ["sale", "rent"].includes(answers.future) ? answers.future : "";
  }

  function setFutureGoal(value) {
    answers.future = value;
    byId("future").value = value;
    if (recentTopic === "sale" || recentTopic === "rent") recentTopic = "";
  }

  function meetingRequest() {
    const topic = confirmedTopic || meetingTopics()[0];
    return {
      topic, budget: Number(get("price-limit")), rooms: get("room-count"),
      priority: get("priority").trim(), limit: Number(get("lead-route-limit")),
      deadline: get("lead-date"),
      place: get("lead-place").trim(),
      travel: get("lead-transport") || ({ 1: "mt", 2: "auto" })[accents.get("U05")],
      timing: get("lead-date") ? `Въезд до ${displayMeetingDate(get("lead-date"))}`
        : get("lead-when") ? byId("lead-when").selectedOptions[0].textContent : ""
    };
  }

  function criteriaFor(request) {
    return [
      request.priority || intakeTopics[request.topic]?.label,
      request.rooms && byId("room-count").selectedOptions[0].textContent,
      request.budget > 0 && `До ${request.budget.toLocaleString("ru-RU")} ₽`,
      request.timing,
      request.limit > 0 && `Дорога до ${request.limit} мин`,
      request.place && `Дальше или напрямую · ${request.place}`,
      request.travel && ({ mt: "Общественный транспорт", auto: "На машине", pd: "Пешком" })[request.travel]
    ].filter(Boolean);
  }

  function firstLotCheckText(request) {
    if (request.priority) {
      return firstLotChecks[request.topic] || "Выберите план, карту или просмотр, чтобы сверить это условие.";
    }
    const suggestion = livingLotChecks[selectedLiving()];
    return suggestion ? `Предложите эту проверку клиенту. ${suggestion}`
      : "Если есть обязательное условие, согласуйте его до открытия каталога.";
  }

  function showFirstLotCheck(request) {
    const check = byId("first-lot-check");
    check.hidden = !["revised", "gemini", "deepseek", "brand"].includes(edition()) || !["U19", "U20"].includes(currentScene);
    check.textContent = `Первая квартира. ${copyLine(firstLotCheckText(request), edition())}`;
  }

  function admissionKey(project, topic) {
    return `${project}/${topic}`;
  }

  function showMeetingSummary() {
    const request = meetingRequest();
    const items = criteriaFor(request).map((item) => `<li>${escaped(item)}</li>`);
    const checks = routePlanner.checksFor(currentProject);
    for (const check of checks) {
      const sameTarget = ["school", "daycare"].includes(request.topic)
        ? check.focus === request.topic : !request.place || check.place.address === request.place;
      const limit = !check.via && sameTarget ? request.limit : undefined;
      const text = check.current ? routeCheckText(check, limit) : `Ранее проверяли: ${routeCheckText(check)}`;
      items.push(`<li>${escaped(text)} ${externalLink(check.url, "Карта")}</li>`);
    }
    if (["school", "daycare"].includes(request.topic)) {
      const admission = admissions.get(admissionKey(currentProject, request.topic));
      const text = admission?.status === "yes" ? "Приём подтверждён учреждением"
        : admission?.status === "no" ? "Учреждение пока не подтвердило приём" : "Приём нужно уточнить";
      items.push(`<li>${escaped([text, admission?.institution, admission?.intake].filter(Boolean).join(" · "))}</li>`);
    }
    byId("meeting-summary").hidden = phaseFor(currentScene) < 0 || isProjectOverview(currentScene) || isInfrastructureStory(currentScene) || isFollowingStory(currentScene);
    byId("meeting-criteria").innerHTML = items.length ? items.join("") : "<li>Условия ещё уточняются.</li>";
  }

  function showRouteControls(id, project) {
    const transportStory = isTransportStory(id, edition(), project);
    const request = meetingRequest();
    const lot = route.at(-1).routeLot;
    const checkedProject = lot?.project || project;
    const branch = branchTopics[id.split(".")[0]];
    const accent = accents.get(sceneKey(id, project)) || 0;
    const comparisonTopic = id === "X02" ? visualContexts.X02[accent - 1]?.topic || request.topic : "";
    const focus = branch || (lot ? request.topic : id === "U06" ? ({ 2: "school", 3: "daycare" })[accent] : comparisonTopic);
    const school = ["school", "daycare"].includes(focus) ? focus : "";
    const via = id === "U06" && school && request.place ? routeDestinations[0][1].find(([key]) => key === school)[2] : "";
    const isRoute = Boolean(lot || school || ["U05", "U06", "X02"].includes(id) || branch === "commute");
    const admissionsVisible = Boolean(school && (lot || ["F01", "F02"].includes(id.split(".")[0]) || id === "X02"));
    const routePreset = transportStory ? {
      'T01.1':{focus:'stop',travel:'pd'},'T01.2':{focus:'novomoskovskaya',travel:'mt'},'T01.3':{focus:'novomoskovskaya',travel:'mt'},
      'T02.1':{focus:'mkad',travel:'auto'},'T02.3':{focus:'red-square',travel:'auto'},'T02.4':{focus:'butovo-park',travel:'auto'},'T02.6':{focus:'novomoskovskaya',travel:'pd'}
    }[id] : undefined;
    const scope = lot ? lotRouteScope(lot) : transportStory && id.startsWith('T') ? `transport-${id.replace('.','-')}` : via ? `via-${school}` : school || "daily";
    routePlanner.show(isRoute, checkedProject, {
      scope, focus: via ? "" : school, place: school && !via ? "" : request.place, via,
      travel: school && !via ? "pd" : (id === "U06" && accent === 4 ? "auto" : request.travel),
      limit: !via && (!["school", "daycare"].includes(request.topic) || school) ? request.limit : undefined,
      origin: lot?.origin, ...routePreset
    });
    const routePanel=byId('route-panel');routePanel.hidden=!isRoute;
    const panelKey=project+'/'+id;
    if(routePanel.dataset.routeScope!==panelKey){routePanel.dataset.routeScope=panelKey;routePanel.open=id==='U06'||Boolean(lot);}
    byId("metro-map").hidden = !transportStory;
    byId("route-extra").open = Boolean(via || get("route-via").trim());
    byId("school-check").hidden = !admissionsVisible;
    if (admissionsVisible) {
      const key = admissionKey(checkedProject, school);
      byId("school-check").dataset.key = key;
      byId("school-check-title").textContent = school === "school" ? "Приём в школу" : "Приём в детский сад";
      const saved = admissions.get(key);
      const institution = checkedProject === demoProject ? (school === "school" ? "Школа №338 · площадка «Альфа»" : "Детский сад «Краски детства»") : "";
      byId("school-institution").value = saved?.institution ?? institution;
      byId("school-intake").value = saved?.intake || "";
      byId("school-admission").value = saved?.status || "";
      byId("school-admission").disabled = !saved?.intake || !byId("school-institution").value;
    }
    catalogShare.show(id === "P02" ? "projects" : id === "U20" || id === "X05" ? "catalog" : (isRoute||isInfrastructureStory(id,edition(),project)||Boolean(isFollowingStory(id)&&brandManagerContent.scenes[id]?.mapQuery)) ? "map" : "", `${project}/${id}`);
    byId('company-map-controls').hidden=id!=='P02';
  }

  function selectedLiving() {
    return livingOverride ?? profileForPurpose(answers.purpose, answers.children, answers.future);
  }

  function showLivingControls(id, project) {
    const { lifePreview, librarySelection } = route.at(-1);
    const show = project === demoProject && !hasAuthoredScreenType(id) && isLivingScene(id) && !lifePreview;
    const key = project === demoProject ? selectedLiving() : "";
    const profile = livingProfiles[key];
    const lot = profile ? livingLayouts[profile.layout] : undefined;
    layoutLibrary.show(project === demoProject && (id === "U09" || id === "U19"), lot, librarySelection);
    byId("living-profile-fields").hidden = !show;
    byId("living-profile").value = key;
    byId("living-fit").textContent = copyLine((edition() === "brand" ? brandManagerContent.profiles[key] : profile?.fit) || "Уточните, кто будет жить и какой сценарий для него важен.", edition());
    byId("living-suggestion").hidden = id !== "U19" || !profile;
    if (lot) {
      byId("living-suggestion-text").textContent = `Для этой задачи рассмотрите вариант: ${lot.type.toLowerCase()}.`;
      byId("use-living-rooms").disabled = get("room-count") === String(lot.rooms);
    }
  }

  function meetingTopics() {
    const school = get("children") !== "no" && get("school");
    const work = get("work") === "yes" && "work";
    const future = ["sale", "rent"].includes(get("future")) && get("future");
    const chosen = intakeTopics[confirmedTopic]?.field ? "" : confirmedTopic;
    const eligible = [school, work, future, chosen, get("lead-place").trim() && "commute", ...additionalNeeds].filter(Boolean);
    const accent = accents.get(sceneKey()) - 1;
    const shown = visualContexts[currentScene]?.[accent]?.topic || ecoVisualTopics[currentScene]?.[accent];
    const branch = branchTopics[currentScene.split(".")[0]];
    const valid = (topic) => !((topic === "school" || topic === "daycare") && get("children") === "no")
      && !(topic === "work" && get("work") === "no")
      && !((topic === "sale" || topic === "rent") && get("future") === "none");
    return [...new Set([eligible.includes(recentTopic) && recentTopic, shown, branch,
      eligible.includes(confirmedTopic) && confirmedTopic, ...eligible].filter((topic) => topic && valid(topic)))];
  }

  function rankedProjects(topics) {
    const byCar = visualContexts.U05[accents.get("U05") - 1]?.branch === "T02";
    const fallback = byCar && topics.includes("commute")
      ? "Сравнить выезд и время в пути в привычный час"
      : "Сравнить район, планировки и доступные предложения";
    return Object.keys(hubProjects).filter(id=>hubProjects[id].region==='moscow').map((id) => {
      const checks = hubCriteria[id] || {};
      const matches = topics.filter((topic) => checks[topic] && !(byCar && topic === "commute"));
      return {
        id,
        score: topics.reduce((score, topic, index) => score + (matches.includes(topic) ? 2 ** (topics.length - index) : 0), 0),
        reason: matches.length ? checks[matches[0]] : fallback
      };
    }).sort((a, b) => a.score === b.score ? 0 : b.score - a.score);
  }

  function showHubSuggestions() {
    const box = byId("hub-suggestions");
    const inProject = phaseFor(currentScene) >= 0;
    byId("open-hub").hidden = !inProject;
    box.hidden = !inProject;
    if (!inProject) return;
    const topics = meetingTopics();
    const suggestions = rankedProjects(topics).filter(({ id }) => id !== currentProject).slice(0, 2);
    box.innerHTML = `<p class="eyebrow">Проекты для сравнения</p>${suggestions.map(({ id, reason }) =>
      `<button class="hub-suggestion" type="button" data-hub-choice="${id}"><b>${escaped(hubProjects[id].name)} <span aria-hidden="true">↗</span></b><small>${escaped(id === demoProject ? "Вернуться к полной истории" : reason)}</small></button>`).join("")}`;
  }

  function openProjectHub(focusProject) {
    const topics = meetingTopics();
    const request = meetingRequest();
    const inProject = phaseFor(currentScene) >= 0;
    const first = request.topic || topics[0];
    const priorities = criteriaFor(request);
    byId("hub-priority").textContent = priorities.length ? `Москва · сравниваем по запросу · ${priorities.join(" · ")}` : "Москва, включая Новую Москву";
    byId("hub-resume").hidden = !inProject;
    if (inProject) {
      const [phase] = publicStory.phases[comparisonPhase(first)];
      byId("hub-resume").textContent = `Продолжение откроет раздел «${phase}» в выбранном проекте.`;
    }
    const ranked = rankedProjects([...new Set([first, ...topics].filter(Boolean))]);
    const projects = [ranked.find(({ id }) => id === demoProject), ...ranked.filter(({ id }) => id !== demoProject)];
    byId("hub-projects").innerHTML = projects.map(({ id, reason }, index) => {
      const { name, area, page } = hubProjects[id];
      const isDemo = id === demoProject;
      const isActive = inProject && id === currentProject;
      const check = routePlanner.checksFor(id, first === "school" || first === "daycare" ? first : "daily").at(-1);
      const sameTarget = first === "school" || first === "daycare"
        ? check?.focus === first : !request.place || check?.place.address === request.place;
      const routeSummary = check?.confirmed && check.current && !check.via ? routeCheckText(check, sameTarget ? request.limit : undefined)
        : "Маршрут от нужного корпуса ещё не сверили";
      const schoolSource = first === "school" && hubSchoolSources[id];
      const source = schoolSource ? externalLink(schoolSource, "Источник по школе") : "";
      const needsSchool = ["school", "daycare"].includes(first);
      const admission = needsSchool && admissions.get(admissionKey(id, first));
      const badge = isActive ? "Сейчас в показе" : isDemo ? "Основной показ · демо" : `Для сравнения · ${String(index).padStart(2, "0")}`;
      const actions = inProject && !isActive
        ? `<button type="button" class="primary" data-hub-project="${id}" data-continue>Продолжить с этой темы</button>
           <button type="button" class="secondary" data-hub-project="${id}">С начала проекта</button>`
        : !inProject && isDemo ? `<button type="button" class="primary" data-hub-project="${id}">Начать показ</button>` : "";
      return `<article class="hub-project${isDemo ? " hub-featured" : ""}" id="hub-card-${id}">
        <div class="hub-card-copy">
          <p class="scene-label">${escaped(badge)}</p><h3>${escaped(name)}</h3><p class="hub-area">${escaped(area)}</p>
          <p class="hub-reason">${escaped(reason)}</p>
          <ul class="check-list">
            <li>${escaped(routeSummary)}</li>
            ${needsSchool ? `<li>${admission?.status === "yes" ? "Есть отметка о приёме" : "Приём нужно сверить"}</li>` : ""}
            <li>${escaped(meetingSelection.reviewFor(id))}</li>
          </ul>
          <div class="hub-card-actions">${actions}</div>
          <div class="cue-sources">${externalLink(page, "Официальная страница")} ${source}</div>
        </div>
        ${isDemo ? `<img src="${escaped(edition() === "brand" ? artworkUrl(brandContent.scenes.U01.artwork) : "media/hero.webp")}" alt="Эко Бунино · общий вид квартала">` : ""}
      </article>`;
    }).join("");
    hub.showModal();
    if (focusProject) byId(`hub-card-${focusProject}`)?.querySelector("button, a")?.focus();
  }

  function comparisonPhase(topic) {
    const phase = phaseFor(currentScene);
    return topic === "sale" || topic === "rent" ? 2 : topicScenes[topic] ?? (currentScene === "U03" ? 2 : phase);
  }

  function switchProject(project, resume) {
    saveCurrentAnswers();
    const topic = meetingRequest().topic;
    const target = resume ? comparisonPhase(topic) : 0;
    if (project === demoProject) {
      const themed = ecoTopicScenes[topic];
      const matching = resume && order.includes(themed) && phaseFor(themed) === target ? themed : undefined;
      const id = matching || order.find((scene) => phaseFor(scene) === target) || order[0];
      if (matching) accents.set(id, (ecoVisualTopics[id]?.indexOf(topic) ?? -1) + 1);
      if (id === "U01") {
        const index = byId("tailor-intro").checked ? visualContexts.U01.findIndex((item) => item?.topic === topic) + 1 : 0;
        accents.set(id, index);
      }
      go(id);
    } else {
      const id = projectSceneOrder[target];
      const index = resume ? visualContexts[id]?.findIndex((item) => item?.topic === topic) ?? -1 : -1;
      accents.set(sceneKey(id, project), index + 1);
      go(id, project);
    }
  }

  function show(keepScroll = false) {
    syncChoiceNeeds();
    const previousScroll = stage.scrollTop;
    const tools = document.querySelector(".tools-fields");
    const previousToolsScroll = tools.scrollTop;
    const current = route.at(-1);
    const { id, project, lifePreview, librarySelection } = current;
    const comparison = comparisonCues[id];
    const living = hasAuthoredScreenType(id) ? "" : lifePreview?.key || (project === demoProject && isLivingScene(id) ? selectedLiving() : "");
    const profile = livingProfiles[living];
    const originalCue = profile ? livingCue(id, profile) : comparison ? {
      title: comparison[0], cue: comparison[1], seconds: 20,
      action: "Возьмите уже согласованный критерий. Сверьте детали на сайте проекта, карте или плане.",
      outcome: "Клиент может сравнить оба адреса по одному условию."
    } : openingCues[id] || managerStory.scenes[id];
    const scene = edition() === "brand" && project === demoProject
      ? brandCueFor(id, originalCue, living) : originalCue;
    const branch = branchSteps.get(id);
    const phase = phaseFor(id);
    const overview = isProjectOverview(id, edition(), project);
    const followingStory=isFollowingStory(id,edition(),project),experience=sourceStoryExperience(id);
    const infrastructureStory=isInfrastructureStory(id,edition(),project)||followingStory;
    if(followingStory&&experience?.entry===id&&experience.choices.length&&!hasAuthoredScreenType(id)&&!accents.has(id))accents.set(id,inferFollowingChoice(experience));
    if(id==='U07'&&infrastructureStory&&!hasAuthoredScreenType(id)&&!accents.has('U07'))accents.set('U07',inferInfrastructureChoice());
    const transportStory = isTransportStory(id, edition(), project);
    mouse = undefined;
    byId("manager-mode").textContent = phase < 0 ? "Самолёт · Общая презентация" : `Проект · ${hubProjects[project].name}`;
    renderScene(id, project, living, lifePreview?.approximate, edition());
    if (overview&&!hasAuthoredScreenType(id)) accents.set(sceneKey(), 0);
    if (transportStory && id === "U06"&&!hasAuthoredScreenType(id)) accents.set(sceneKey(), 0);
    if(publicStory.scenes[id]?.custom&&!visualContexts[id]?.[(accents.get(sceneKey())||0)-1])accents.set(sceneKey(),0);
    if (id === "U15" && !followingStory) accents.set("U15", { sale: 1, rent: 2 }[answers.future] || 0);
    applyVisualAccent(displayedAccent());
    if (id === "U20") {
      const rooms = get("room-count");
      const price = byId("price-limit");
      const priceMax = price.validity.valid ? price.valueAsNumber : NaN;
      catalog = {
        ...(rooms && { rooms: Number(rooms) }),
        ...(priceMax > 0 && { priceMax })
      };
      if (!Object.keys(catalog).length) catalog = undefined;
      updateCatalogLinks(catalog);
    }
    const activeStage = stageForScene(id);
    byId("scene-menu").open = false;
    chapters.forEach((item, index) => {
      const button = item.firstElementChild;
      if (storyStages[index] === activeStage) button.setAttribute("aria-current", "step");
      else button.removeAttribute("aria-current");
    });
    requestAnimationFrame(ensureActiveChapter);
    updateChapterScroll();
    const outline = byId("stage-outline");
    outline.hidden = !activeStage;
    if (activeStage) {
      outline.querySelector("h2").textContent = `${activeStage.number}. ${activeStage.title}`;
      outline.querySelector("p").textContent = activeStage.goal;
      const steps = outline.querySelector("nav");steps.replaceChildren();
      for (const group of activeStage.groups || [{title:"",scenes:activeStage.scenes}]) {
        let parent = steps;
        if (group.title) {
          const details = document.createElement("details"), summary = document.createElement("summary");
          summary.textContent=group.title;details.open=group.scenes.includes(id);details.append(summary);steps.append(details);
          parent=document.createElement("div");details.append(parent);
        }
        for (const target of group.scenes) {
        const button = document.createElement("button");button.type="button";
        button.textContent = brandContent.scenes[target]?.title || target;
        button.dataset.stageScene = target;
        if (target === id) button.setAttribute("aria-current","step");
        button.addEventListener("click",()=>go(target),{once:true});parent.append(button);
        }
      }
    }
    const index = order.indexOf(branch?.gate || id);
    byId("run-progress").textContent = branch
      ? `Ветка · ${branch.i + 1}/${branch.branch.scenes.length}`
      : activeStage ? `Этап ${storyStages.filter(s=>!stageHidden(s.number)).indexOf(activeStage)+1} из ${storyStages.filter(s=>!stageHidden(s.number)).length}` : `Сцена ${index + 1} из ${order.length}`;
    byId("cue-meta").textContent = `Видит только менеджер · ${scene.seconds} сек`;
    setCueCopy("cue-title", scene.title);
    setCueCopy("cue", scene.cue);
    setCueCopy("cue-action", scene.action, scene.revisedAction);
    setCueCopy("cue-outcome", scene.outcome);
    setCueCopy("cue-proof", scene.proof || "");
    if (lifePreview?.approximate) {
      setCueCopy("cue-proof", `Выбрали №${lifePreview.lot.id}. На экране пример для №${lifePreview.plan.id} · ${lifePreview.plan.area} м². Расстановку сверяйте по выбранному плану.`);
    }
    const request = meetingRequest();
    if (id === "U01" && edition() !== "brand") {
      setCueCopy("cue", "«Это Эко Бунино в Новой Москве, на проспекте Куприна. Начнём с того, что для вас важно, и проверим это на конкретном варианте».",
        confirmedTopic && (confirmedIntroCues[confirmedTopic] || "«Начнём с вашего главного условия и проверим его на этом адресе»."));
    }
    if (id === "U19") setCueCopy("cue-action", scene.action, "Сверьте число комнат и верхнюю цену. Согласуйте, что проверите у первой квартиры.");
    showFirstLotCheck(request);
    const sources = byId("cue-sources");
    sources.hidden = overview || !(id === "U01" || id === "X02" || branch?.branch.id === "F01");
    if (!sources.hidden) {
      const focus = branch?.branch.id === "F01" ? "school" : request.topic;
      const fact = hubCriteria[project]?.[focus];
      if (fact && (!branch || id === "F01.1")) {
        setCueCopy("cue-proof", fact + ". Маршрут, доступ и применимость к корпусу сверяем отдельно.");
      }
      const schoolSource = focus === "school" && hubSchoolSources[project];
      sources.innerHTML = externalLink(hubProjects[project].page, "Справка о квартале")
        + (schoolSource ? externalLink(schoolSource, "Источник по школе") : "");
    }
    if ((id === "U13" || id === "U19") && request.timing) {
      const proof = byId("cue-proof");
      const condition = ` Условие клиента · ${request.timing.toLowerCase()}.`;
      proof.dataset.copy += condition;
      proof.textContent += condition;
    }
    byId("confirmed").value = notes.get(sceneKey()) || "";
    byId("confirmed").closest(".answer").hidden = overview || transportStory || infrastructureStory || (phase < 0 && id !== "P04");
    byId("back").disabled = route.length === 1;
    byId("back").hidden = Boolean(lifePreview);
    byId("back").textContent = "Назад";
    const next = nextFor(id);
    const isSelection = id === "U20" || id === "X05";
    byId("next").hidden = !next && !lifePreview && !isSelection;
    byId("next").textContent = {
      P01: "Далее", P02: "Выбрать проект", P03: "К планировкам", U02: "Сохранить и далее", U03: "Далее", U16: "К кандидатам", U19: "Открыть подбор",
      U20: "К отделке", X05: "К кандидатам"
    }[id] || (branch && branch.i === branch.branch.scenes.length - 1 ? "Вернуться к истории" : "Далее");
    if (id === "U20" && route.some(step => step.id === "U16")) byId("next").textContent = "К кандидатам";
    if (lifePreview) byId("next").textContent = lifePreview.fromShortlist ? "К списку кандидатов" : "К выбранной планировке";
    else if (id === "U09" && next === "U10") byId("next").textContent = "Показать жизнь дома";
    const skipped = suggestedNext(id);
    const skip = byId("skip-scene");
    skip.hidden = overview || transportStory || infrastructureStory || Boolean(lifePreview) || project !== demoProject || !skipped || (!optionalEpisodes[id] && skipped === next);
    skip.textContent = optionalEpisodes[id] && skipped === next ? "Пропустить эпизод" : "Дальше по запросу";
    const recommendSkip = !skip.hidden && skipped !== next;
    skip.className = recommendSkip ? "primary" : "secondary";
    byId("next").className = recommendSkip ? "secondary" : "primary";
    if (recommendSkip) byId("next").textContent = branch ? "Вернуться к полной истории" : "Показать следующий эпизод";
    byId("intake-fields").hidden = id !== "P04";
    if (id === "P04") showIntake();
    if (!overview && id === "U02" && confirmedTopic) {
      setCueCopy("cue", "«Покажу, как это влияет на ваш обычный день».");
      setCueCopy("cue-action", "Вернитесь к уже подтверждённой задаче. Уточните только деталь, которая меняет маршрут или планировку.");
      byId("next").textContent = "Далее";
    }
    if (!overview && id === "U03" && (confirmedTopic === "sale" || confirmedTopic === "rent")) {
      setCueCopy("cue", "«Возьмём этот вопрос с собой и проверим его, когда дойдём до конкретных вариантов».");
      setCueCopy("cue-action", "Горизонт уже обсудили. Продолжите, если планы не изменились.");
    } else if (!overview && id === "U03" && answers.purpose === "investment") {
      setCueCopy("cue", "«Что важнее для покупки — оценить аренду или будущую продажу?»");
      setCueCopy("cue-action", "Сохраните выбранную задачу для подходящей ветки. Если клиент ещё выбирает, оставьте оба варианта для обсуждения.");
    }
    const isInvestment = answers.purpose === "investment" || Boolean(investmentGoals[answers.purpose]);
    if (!overview && !followingStory && ["U03", "U15"].includes(id) && isInvestment) {
      setCueCopy("cue", "«Сверим, какие данные нужны вам для решения о покупке».");
      setCueCopy("cue-action", id === "U15" ? "Откройте ветку по основной цели покупки. Сопоставимые предложения дают ориентир на дату проверки."
        : "Подтвердите цель. Подробности можно обсудить после примерки планировки.");
    }
    if (id === "U16" && request.budget > 0) {
      setCueCopy("cue", `«За квартиру берём предел ${request.budget.toLocaleString("ru-RU")} ₽. Отдельно проверим, сколько понадобится на въезд».`);
    }
    byId("household-fields").hidden = overview || id !== "U02";
    byId("future-fields").hidden = overview || followingStory || !["U03", "U15"].includes(id) || Boolean(investmentGoals[answers.purpose]);
    byId("future-title").textContent = isInvestment ? "Цель покупки" : "Дополнительная цель";
    byId("future-label").textContent = isInvestment ? "Какие данные нужны покупателю" : "Что будет важно при переезде";
    byId("future-guide").textContent = isInvestment ? "Выберите, что покупатель хочет проверить в первую очередь."
      : intakeDraft === sampleInputs.move && id === "U15"
        ? "Вводная: семья может переехать через четыре года. Если она хочет учесть продажу, выберите её и откройте разбор."
        : "Основной запрос сохраняется. Добавьте проверку, если покупатель подтвердил, что она влияет на выбор.";
    byId("withdraw-future").hidden = branch?.gate !== "U15" || !getAdditionalGoal();
    byId("review-future").hidden = project !== demoProject || !["U19", "U20"].includes(id) || isInvestment;
    byId("priority-fields").hidden = overview || (id !== "U04" && id !== "U19");
    byId("catalog-filters").hidden = id !== "U19";
    byId("selection-fields").hidden = id !== "U20";
    if (id === "U20") {
      byId("selection-priority").hidden = !get("priority").trim();
      byId("selection-priority").textContent = get("priority").trim();
      const profile = livingProfiles[selectedLiving()];
      const link = byId("selection-plan");
      link.hidden = !profile;
      if (profile) link.href = livingLayouts[profile.layout].url;
      else link.removeAttribute("href");
      showSelectionResult();
    }
    meetingSelection.show(isSelection, criteriaFor(request).join(" · "));
    if (isSelection) byId("meeting-summary").open = false;
    showVisualControls(id);
    showLivingControls(id, project);
    showBranches(id);
    showHubSuggestions();
    showRouteControls(id, project);
    showMeetingSummary();
    showKnownNeeds();
    showInfrastructureControls(id);
    showFollowingControls(id);
    byId("quick-needs").hidden = overview || transportStory || infrastructureStory || id === "P04";
    for (const [quick, source] of [["quick-purpose", "lead-purpose"], ["quick-topic", "lead-topic"], ["quick-children", "lead-children"]]) byId(quick).value = get(source);
    byId("quick-children-row").hidden = get("lead-purpose") !== "self";
    byId("knowledge-context").textContent = `К слайду «${scene.title}»`;
    const proof = byId("cue-proof");
    if (proof.textContent.startsWith("Рабочая редакция по материалам пользователя.")) {
      setCueCopy("cue-proof", originalCue.proof || "");
    }
    byId("knowledge-card").hidden = !proof.textContent.trim() && sources.hidden;
    byId("manager-notes").hidden = byId("confirmed").closest(".answer").hidden;
    byId("more-projects").hidden = overview || transportStory || infrastructureStory || byId("hub-suggestions").hidden;
    if(routeGraph.handles(id))byId('next').hidden=false;
    if(routeGraph.handles(id)&&!transportStory&&!routeGraph.next(id))byId('next').textContent='Выбрать переход';
    if(transportStory&&!routeGraph.next(id)){byId('next').disabled=false;byId('next').textContent=id==='U05'?'Выбрать способ поездки':'Выбрать переход';}
    else if(transportStory&&id==='U05')byId('next').textContent='Начать выбранную историю';
    if(infrastructureStory&&id==='U07')byId('next').textContent=routeGraph.next(id)?'Начать выбранную историю':'Выбрать историю';
    if(infrastructureStory&&id==='U07R')byId('next').textContent='К окружению и благоустройству';
    if(followingStory&&experience?.choices.length&&id===experience.entry)byId('next').textContent=routeGraph.next(id)?'Начать выбранную историю':'Выбрать историю';
    if(followingStory&&experience&&id===experience.merge)byId('next').textContent=({6:'К архитектуре и технологиям',7:'К ценности покупки',8:'К подбору квартиры',10:'К кандидатам'})[experience.stage]||byId('next').textContent;
    showApartmentSelection();
    if(isApartmentWelcome(id)){byId('next').hidden=false;byId('next').textContent=apartmentFilmTarget()?'Посмотреть видеопример':'Посмотреть планировки';byId('skip-scene').hidden=true;}
    updateMeetingClosing();
    if(activeAuthoringDoc.scenes?.['$slide:'+id]?.fields.role==='apartment-film')byId('next').textContent='К разбору планировок';
    if(id==='U20'&&stageHidden(10)){byId('next').hidden=true;byId('skip-scene').hidden=true;}
    routeGraph.render();
    document.dispatchEvent(new CustomEvent("presenter:scene"));
    if (["F01.4", "F02.4"].includes(id)) byId("meeting-summary").open = true;
    tools.scrollTop = keepScroll ? previousToolsScroll : 0;
    if (keepScroll) stage.scrollTop = previousScroll;
    if (librarySelection) {
      delete current.librarySelection;
      const previewButton = byId("layout-library-life");
      previewButton.scrollIntoView({ block: "nearest" });
      previewButton.focus({ preventScroll: true });
    }
    publish();
  }

  function go(id, project = demoProject, lifePreview, editingRequest = false, futureReturn) {
    if(stageHidden(stageForScene(id)?.number))return;
    if(skippedSlides.has(id)){const next=routeGraph.next(id);if(next&&!skippedSlides.has(next))return go(next,project);routeGraph.focus(id);return;}
    if (!id || (id === currentScene && project === currentProject)) return;
    began ??= performance.now();
    route.at(-1).accent = accents.get(sceneKey());
    route.push({ id, project, lifePreview, editingRequest, futureReturn });
    show();
  }

  function continueAfterFuture() {
    const target = futureReviewReturn() || nextMain("U15");
    while (branchSteps.get(route.at(-1).id)?.gate === "U15") route.pop();
    const gate = route.at(-1);
    if (gate.futureReturn) route.pop();
    if (route.at(-1).id === target) show();
    else go(target);
  }

  function advanceComparison(id) {
    if (!id) return;
    const topics = meetingTopics();
    const controls = visualContexts[id] || [];
    const topic = topics.find((item) => controls.some((control) => control?.topic === item));
    accents.set(sceneKey(id), controls.findIndex((control) => control?.topic === topic) + 1);
    go(id, currentProject);
  }

  function restart(restore=false) {
    if(!restore)try{sessionStorage.removeItem(meetingStorageKey);}catch(_){}
    multipleChoices.clear();graphChoices.clear();travelChoices=[];autofillSeen.clear();autofillBlockedFields.clear();autofillBlockedTopics.clear();autofillOwnedFields.clear();autofillOwnedTopics.clear();autofillPreviewKeys.clear();
    routeGraph.clearChoice();
    const sample = sampleInputs[get("practice")] || sampleInputs.none;
    order = get("route-mode") === "short" ? managerStory.short : managerStory.main;
    route = [{ id: openingOrder[0], project: demoProject }];
    answers = {};additionalNeeds=new Set();needsExtra={};
    intakeDraft = sample;
    const guide = byId("practice-guide");
    guide.hidden = sample === sampleInputs.none || sample === sampleInputs.partial;
    guide.textContent = sample === sampleInputs.move
      ? "Школа → план и вечер семьи → возможная продажа → два учебных варианта в подборе."
      : "Подтвердите вводные, выберите проект и покажите план и сценарий жизни.";
    intakeEditing = false;
    confirmedTopic = "";
    recentTopic = "";
    lastLeadBudget = "";
    lastLeadRooms = "";
    livingOverride = undefined;
    notes.clear();
    admissions.clear();
    accents.clear();
    usedGates = new Set();
    catalog = undefined;
    routePlanner.reset();
    meetingSelection.reset();
    byId("meeting-summary").open = false;
    began = undefined;
    for (const key of ["children", "school", "work", "future", "priority"]) byId(key).value = sample[key] || "";
    byId("lead-purpose").value = sample.purpose || "";
    byId("lead-children").value = sample.children || "";
    byId("lead-budget").value = sample.price || "";
    for (const key of intakeExtra) byId(key).value = "";
    byId("lead-rooms").value = sample.rooms || "";
    byId("lead-route-limit").value = sample.limit || "";
    byId("lead-transport").value = sample.travel || "";
    byId("lead-when").value = "";
    byId("lead-topic").value = sample.topic || "";
    byId("tailor-intro").checked = true;
    byId("room-count").value = sample.rooms || "";
    byId("price-limit").value = sample.price || "";
    byId("selection-result").value = "";
    syncSchoolControl();
    stage.scrollTop = 0;
    if(restore)restoreMeeting();
    show();
  }

  function syncSchoolControl() {
    byId("school").disabled = get("children") === "no";
  }

  function saveCurrentAnswers() {
    if (isProjectOverview(currentScene)) return;
    if (currentScene === "U02") {
      answers = { ...answers, children: get("children"), school: get("school"), work: get("work") };
    }
    if (currentScene === "U03" || currentScene === "U15") answers.future = get("future");
  }

  function moveForward(skipEpisodes = false) {
    if(isMeetingClosing()){window.open(window.PresenterMeetingClosing.catalog(closingProjection()),'_blank','noopener,noreferrer');return;}
    if(isApartmentWelcome(currentScene)){
      const {rooms,variant}=apartmentStorySelection();
      if(!['0','1','2','3'].includes(rooms)){byId('apartment-story-rooms').focus();return;}
      if(!variant){byId('apartment-story-children').focus();return;}
    }
    if(currentScene==='U20'&&stageHidden(10)){meetingSelection.focus();return;}
    if(currentScene==='U15R'&&futureReviewReturn()){continueAfterFuture();return;}
    if(routeGraph.handles(currentScene)&&!routeGraph.next(currentScene)){if(currentScene==='U05'&&!get('lead-transport')&&!hasAuthoredScreenType(currentScene)&&!routeGraph.targets(currentScene).length){byId('visual-controls').scrollIntoView({block:'nearest'});byId('visual-options').querySelector('button:nth-child(2)')?.focus();}else routeGraph.choose();return;}
    if (route.at(-1).lifePreview) {
      back();
      return;
    }
    if (currentScene === "U20" && currentProject === demoProject) {
      if (route.some(step => step.id === "U16")) {meetingSelection.focus();return;}
      if(!routeGraph.handles(currentScene)){go("U12");return;}
    }
    if (currentScene === "X05") {
      meetingSelection.focus();
      return;
    }
    if (currentScene === "P04") {
      const invalid = ["lead-budget", "lead-route-limit"].map(byId).find((input) => !input.checkValidity());
      if (invalid) {
        invalid.closest("details").open = true;
        invalid.reportValidity();
        return;
      }
      confirmIntake();
      if (route.at(-1).editingRequest) {
        const previous = route.at(-2);
        previous.accent = accents.get(sceneKey(previous.id, previous.project));
        back();
      } else go("P02");
      return;
    }
    if(stageForScene(currentScene)?.number===2){const target=nextFor(currentScene);if(target&&stageForScene(target)?.number===2)go(target);else openProjectHub();return;}
    if(currentScene==='U19'&&!byId('price-limit').reportValidity())return;
    if(routeGraph.handles(currentScene)){saveCurrentAnswers();routeGraph.advance(routeGraph.next(currentScene));return;}
    saveCurrentAnswers();
    const branch = branchSteps.get(currentScene);
    if ((currentScene === "U15" && futureReviewReturn())
      || (branch?.gate === "U15" && branch.i === branch.branch.scenes.length - 1 && futureReviewReturn())) {
      continueAfterFuture();
      return;
    }
    if (currentScene === "U19") {
      if (!byId("price-limit").reportValidity()) return;
    }
    const next = skipEpisodes ? suggestedNext(currentScene) : nextFor(currentScene);
    if (next === "U06" && (currentScene === "U05" || branchSteps.get(currentScene)?.gate === "U05")) {
      const transport = visualContexts.U05[accents.get("U05") - 1]?.branch;
      const option = ({ school: "Путь через школу", daycare: "Путь через детский сад" })[get("school")]
        || ({ T01: "Прямой путь", T02: "На машине" })[transport];
      accents.set("U06", visualContexts.U06.findIndex(item => item?.control === option) + 1);
    }
    if (currentProject === demoProject) go(next);
    else advanceComparison(next);
  }
  byId("next").addEventListener("click", () => moveForward(), options);
  byId("skip-scene").addEventListener("click", () => moveForward(true), options);
  function back() {
    if (route.length > 1) {
      const previous = route.pop();
      while (branchSteps.get(route.at(-1).id)?.gate === "U15" && !allowed(branchSteps.get(route.at(-1).id).branch)) {
        route.pop();
      }
      const { id, project, accent } = route.at(-1);
      accents.set(sceneKey(id, project), accent);
      show();
      if (previous.lifePreview?.fromShortlist) meetingSelection.focus();
    }
  }
  byId("back").addEventListener("click", back, options);
  byId("restart-story").addEventListener("click", restart, options);
  copyEdition.addEventListener("change", () => show(true), options);
  byId("compare-copy").addEventListener("click", compareCopy, options);
  byId("review-future").addEventListener("click", () => {
    go("U15", demoProject, undefined, false, currentScene);
  }, options);
  byId("withdraw-future").addEventListener("click", () => {
    const removed = getAdditionalGoal();
    setFutureGoal("none");
    meetingSelection.clearFuture(removed);
    continueAfterFuture();
  }, options);
  byId("intake-edit").addEventListener("click", () => { intakeEditing = true; showIntake(); }, options);
  byId("all-needs").addEventListener("click", openNeedsDialog, options);
  for (const [quick, source] of [["quick-purpose", "lead-purpose"], ["quick-topic", "lead-topic"], ["quick-children", "lead-children"]]) {
    byId(quick).addEventListener("change", () => {
      byId(source).value = get(quick);
      confirmIntake();
      show(true);
    }, options);
  }
  byId("edit-meeting").addEventListener("click", openNeedsDialog, options);
  for (const field of ["school-institution", "school-intake", "school-admission"]) {
    byId(field).addEventListener("input", () => {
      const key = byId("school-check").dataset.key;
      const intake = get("school-intake").trim();
      const institution = get("school-institution").trim();
      const select = byId("school-admission");
      const previous = admissions.get(key);
      if (previous?.intake !== intake || previous?.institution !== institution) select.value = "";
      select.disabled = !intake || !institution;
      admissions.set(key, { intake, institution, status: select.value });
      showMeetingSummary();
    }, options);
  }
  byId("priority").addEventListener("input", () => {
    byId("lead-detail").value = get("priority");
    showMeetingSummary();
    showFirstLotCheck(meetingRequest());
  }, options);
  byId("lead-purpose").addEventListener("change", updateIntakeArtwork, options);
  byId("lead-topic").addEventListener("change", updateIntakeArtwork, options);
  byId("tailor-intro").addEventListener("change", showIntakePreview, options);
  for (const field of ["children", "school", "work"]) {
    byId(field).addEventListener("change", () => {
      syncSchoolControl();
      recentTopic = field === "work" && get(field) === "yes" ? "work" : get(field);
      showHubSuggestions();
      showMeetingSummary();
    }, options);
  }
  byId("future").addEventListener("change", () => {
    const previous = getAdditionalGoal();
    const value = get("future");
    setFutureGoal(value);
    if (previous && previous !== getAdditionalGoal()) meetingSelection.clearFuture(previous);
    if (currentScene === "U15") {
      const index = { sale: 1, rent: 2 }[value] || 0;
      accents.set("U15", index);
      applyVisualAccent(displayedAccent());
      showBranches(currentScene);
      publish();
    }
    showHubSuggestions();
    showMeetingSummary();
  }, options);
  byId("open-hub").addEventListener("click", () => openProjectHub(), options);
  byId("hub-suggestions").addEventListener("click", (event) => {
    const button = event.target.closest("[data-hub-choice]");
    if (button) openProjectHub(button.dataset.hubChoice);
  }, options);
  hub.addEventListener("click", (event) => {
    const button = event.target.closest("[data-hub-project]");
    if (!button) return;
    hub.close();
    switchProject(button.dataset.hubProject, button.hasAttribute("data-continue"));
  }, options);
  byId("confirmed").addEventListener("input", () => notes.set(sceneKey(), get("confirmed")), options);
  byId("selection-result").addEventListener("change", showSelectionResult, options);
  byId("living-profile").addEventListener("change", () => {
    livingOverride = get("living-profile");
    show();
  }, options);
  byId("use-living-rooms").addEventListener("click", () => {
    const profile = livingProfiles[selectedLiving()];
    if (!profile || currentScene !== "U19") return;
    byId("room-count").value = String(livingLayouts[profile.layout].rooms);
    byId("lead-rooms").value = get("room-count");
    showLivingControls(currentScene, currentProject);
    showMeetingSummary();
  }, options);
  byId("room-count").addEventListener("change", () => {
    byId("lead-rooms").value = get("room-count");
    showLivingControls(currentScene, currentProject);
    showMeetingSummary();
  }, options);
  byId("price-limit").addEventListener("input", () => {
    byId("lead-budget").value = get("price-limit");
    showMeetingSummary();
  }, options);
  stage.addEventListener("scroll", schedulePublish, { ...options, passive: true });
  stage.addEventListener("pointermove", (event) => {
    mouse = { x: event.clientX, y: event.clientY };
    schedulePublish();
  }, options);
  stage.addEventListener("pointerleave", () => { mouse = undefined; schedulePublish(); }, options);
  const observer = new ResizeObserver(schedulePublish);
  observer.observe(stage);
  const originalStages=storyStages.map(stage=>JSON.parse(JSON.stringify(stage))),baseShort=[...managerStory.short];
  function showKnownNeeds(){
    const overview=isProjectOverview(currentScene)||isTransportStory(currentScene)||isInfrastructureStory(currentScene)||isFollowingStory(currentScene)||hasAuthoredScreenType(currentScene),box=byId('known-needs');
    box.hidden=false;
    byId('needs-card').classList.toggle('overview-needs',overview);
    byId('needs-title').textContent=overview?'Потребности клиента':'Потребности по текущему слайду';
    const purpose=get('lead-purpose'),children=get('lead-children');
    const labels=[purpose&&byId('lead-purpose').selectedOptions[0].textContent,
      children&&({yes:'С детьми',no:'Без детей'})[children],
      ...criteriaFor({...meetingRequest(),topic:get('lead-topic')}),...additionalNeeds,...explicitChoiceLabels(),...travelChoices.map(v=>({mt:'Общественный транспорт',auto:'На машине',pd:'Пешком'})[v])].map(value=>intakeTopics[value]?.label||value).filter(Boolean);
    if(get('work')==='yes')labels.push('Место для работы дома');
    const displayed=reviewedTransportNeeds()?labels.filter(label=>!['Дорога до важных мест','Поездки на машине','Время ежедневной дороги','Пешком'].includes(label)).map(label=>label==='На машине'?'Личный автомобиль':label==='На метро'?'Общественный транспорт':label):labels;
    box.replaceChildren(...[...new Set(displayed)].map(text=>{const chip=document.createElement('span');chip.className='known-need';chip.textContent=text;return chip;}));
    byId('known-needs-empty').hidden=true;
    byId('known-needs-empty').textContent=isInfrastructureStory(currentScene)?'Если нужная тема еще неизвестна, уточните ее одним вопросом. Известные потребности подтверждаем в разговоре.':'Потребности пока не уточнены. Можно продолжить общий обзор или уточнить запрос.';
  }
  function isApartmentWelcome(id=currentScene){return activeAuthoringDoc.scenes?.['$slide:'+id]?.fields['apartment-welcome']==='yes';}
  function apartmentStorySelection(){
    const rooms=get('lead-rooms'),children=get('lead-children'),familyFrom=activeAuthoringDoc.scenes?.$global?.fields?.['apartment-family-min-rooms']==='2'?2:1;
    const variant=rooms==='0'?'studio':['1','2','3'].includes(rooms)?Number(rooms)<familyFrom?rooms:['yes','no'].includes(children)?rooms+'-'+(children==='yes'?'family':'solo'):'':'';
    return{rooms,children,variant,familyFrom};
  }
  function apartmentFilmTarget(){
    const {variant}=apartmentStorySelection();if(!variant)return undefined;
    const hidden=new Set([...(activeAuthoringDoc.layout?.['hidden-slides']||[]),...skippedSlides]);
    return Object.entries(activeAuthoringDoc.scenes||{}).find(([key,value])=>key.startsWith('$slide:')&&value.fields.role==='apartment-film'&&value.fields['apartment-variant']===variant&&value.fields.stage==='9'&&value.images?.hero?.kind==='video'&&!hidden.has(key.slice(7))&&publicStory.scenes[key.slice(7)])?.[0].slice(7);
  }
  function showApartmentSelection(){
    const box=byId('apartment-story-fields');
    box.hidden=isMeetingClosing()||stageForScene(currentScene)?.number!==9||activeAuthoringDoc.scenes?.$global?.fields?.['apartment-stories-enabled']!=='yes';
    if(box.hidden)return;
    const {rooms,children,variant,familyFrom}=apartmentStorySelection();
    byId('apartment-story-rooms').value=rooms;byId('apartment-story-children').value=children;
    box.dataset.variant=variant;
    byId('apartment-story-summary').textContent=rooms==='0'?'Студия: общий сценарий жизни.':rooms==='1'&&familyFrom===2?'Однокомнатная: общий сценарий жизни.':variant?`${byId('apartment-story-rooms').selectedOptions[0].textContent} · ${children==='yes'?'с детьми':'без детей'}`:rooms?'Уточните, будут ли в квартире жить дети.':'Выберите количество комнат.';
    const source=byId('apartment-story-source');source.hidden=familyFrom!==2;source.textContent=children?'Ответ о детях сохранен в потребностях.':'Если ответ о детях уже известен, он появится здесь автоматически.';
    const film=byId('apartment-story-film-status');film.hidden=!isApartmentWelcome()||!variant;film.textContent=apartmentFilmTarget()?'Откроем видеопример выбранной планировки.':'Видеопример пока не подключен. Продолжим разбор планировок.';
  }
  for(const [id,target]of [['apartment-story-rooms','lead-rooms'],['apartment-story-children','lead-children']])byId(id).addEventListener('change',()=>{
    byId(target).value=get(id);
    if(target==='lead-rooms')byId('room-count').value=get(id);
    confirmIntake();show(true);
  },options);
  function reviewedTransportNeeds(){return activeAuthoringDoc.scenes?.['$screen:U05']?.fields['route-review']==='v1';}
  function cleanReviewedTransportNeeds(){
    const reviewed=reviewedTransportNeeds();
    for(const input of needsDialog.querySelectorAll('input[name="topics"],input[name="travel-modes"]')){
      const obsolete=input.name==='topics'?['commute','parking'].includes(input.value):input.value==='pd';
      if(obsolete){input.closest('label').hidden=reviewed;if(reviewed)input.checked=false;}
    }
    for(const option of byId('needs-topic').options)if(['commute','parking'].includes(option.value))option.hidden=reviewed;
    if(!reviewed)return;
    travelChoices=travelChoices.filter(mode=>['mt','auto'].includes(mode));
    if(get('lead-transport')==='pd')byId('lead-transport').value='';
    for(const topic of ['commute','parking'])additionalNeeds.delete(topic);
    if(['commute','parking'].includes(get('lead-topic')))byId('lead-topic').value='';
    const key=sceneKey('U05'),chosen=multipleChoices.get(key);if(chosen)multipleChoices.set(key,chosen.filter(n=>[1,2].includes(n)));
  }
  let choiceCatalogSignature='',choiceCatalogCache=[],choiceNeedsReady=false;
  function meetingChoiceGroups(){
    const signature=JSON.stringify([activeAuthoringDoc,storyStages.map(s=>s.scenes)]);
    if(signature!==choiceCatalogSignature){choiceCatalogSignature=signature;choiceCatalogCache=PresenterMeetingChoices.catalog({doc:activeAuthoringDoc,stages:storyStages,visuals:visualContexts,infrastructure:brandContent.infrastructure,experiences:brandContent.experiences,overview:id=>isProjectOverview(id),definition:RouteGraphModel.definition,key:RouteGraphModel.key,titles:brandContent.scenes});}
    return choiceCatalogCache;
  }
  function syncChoiceNeeds(fromNeeds=false){
    if(!choiceNeedsReady)return; // Do not interpret restored slots against the initial empty publication.
    const raw=explicitNeedSources(true),keys=new Set(raw.map(x=>x.key)),fresh=raw.filter(x=>!autofillSeen.has(x.key));autofillSeen=keys;
    for(const key of autofillPreviewKeys)if(!keys.has(key))autofillPreviewKeys.delete(key);
    if(!fromNeeds&&document.body.classList.contains('editor-on')){for(const x of fresh)autofillPreviewKeys.add(x.key);return;}
    const selected=raw.filter(x=>!autofillPreviewKeys.has(x.key)).map(x=>({...x,proposal:PresenterNeedAutofill.propose(x)}));
    const desiredTopics=new Set(selected.flatMap(x=>x.proposal.topics).filter(t=>!autofillBlockedTopics.has(t)));
    for(const topic of autofillOwnedTopics)if(!desiredTopics.has(topic)){additionalNeeds.delete(topic);autofillOwnedTopics.delete(topic);}
    for(const {proposal,key}of selected)if(fresh.some(x=>x.key===key))for(const topic of proposal.topics)if(!autofillBlockedTopics.has(topic)&&!additionalNeeds.has(topic)){additionalNeeds.add(topic);autofillOwnedTopics.add(topic);}
    const candidates={};for(const {proposal}of selected)for(const[k,v]of Object.entries({...proposal.fields,...proposal.extra}))(candidates[k]||=new Set()).add(v);
    const primary=[...additionalNeeds].filter(topic=>Object.values(needsGroups).some(group=>Object.hasOwn(group,topic)));if(primary.length===1)candidates.topic=new Set(primary);
    const currentValue=key=>needsBindings[key]?get(needsBindings[key]):needsExtra[key]||'';
    for(const[key,previous]of autofillOwnedFields){
      if(currentValue(key)!==previous){autofillOwnedFields.delete(key);continue;}
      const values=candidates[key],next=values?.size===1?[...values][0]:'';
      if(next!==previous){writeAutofillField(key,next,previous);if(values)autofillOwnedFields.set(key,next);else autofillOwnedFields.delete(key);}
    }
    const freshCandidates={};for(const {proposal,key}of selected)if(fresh.some(x=>x.key===key))for(const[k,v]of Object.entries({...proposal.fields,...proposal.extra}))(freshCandidates[k]||=new Set()).add(v);
    if(candidates.topic)freshCandidates.topic=candidates.topic;
    for(const[key,values]of Object.entries(freshCandidates)){if(values.size!==1||candidates[key]?.size!==1||autofillBlockedFields.has(key)||currentValue(key))continue;const value=[...values][0],id=needsBindings[key];
      if(id){const mirror=({rooms:'room-count',budget:'price-limit'})[key];if(mirror&&get(mirror))continue;}
      const input=byId(id||'needs-'+key);if(!input||input.tagName==='SELECT'&&![...input.options].some(o=>o.value===value))continue;
      writeAutofillField(key,value,'');autofillOwnedFields.set(key,value);
    }
  }
  function explicitNeedSources(includePreview=false){
    return meetingChoiceGroups().filter(group=>!stageHidden(group.stage)).flatMap(group=>{
      const values=(group.kind==='answers'?multipleChoices:graphChoices).get(sceneKey(group.scene,demoProject))||[];
      return group.options.filter(o=>values.includes(o.value)).map(option=>({key:JSON.stringify([group.id,option.value]),question:group.title,...option}));
    }).filter(x=>includePreview||!autofillPreviewKeys.has(x.key));
  }
  function writeAutofillField(key,value,previous){
    const id=needsBindings[key];if(id)byId(id).value=value;else needsExtra[key]=value;
    const mirror=({rooms:'room-count',budget:'price-limit',children:'children'})[key];if(mirror&&(!get(mirror)||get(mirror)===previous))byId(mirror).value=value;
    if(key==='children'){answers.children=value;syncSchoolControl();}if(key==='purpose')answers.purpose=value;
  }
  function explicitChoiceLabels(){
    return [...new Set(meetingChoiceGroups().flatMap(group=>{const values=group.kind==='answers'?(multipleChoices.get(sceneKey(group.scene))||[]):(graphChoices.get(sceneKey(group.scene))||[]);return group.options.filter(o=>values.includes(o.value)).map(o=>o.label);}))];
  }
  function transportForAnswer(id,index){
    const f=activeAuthoringDoc.scenes?.[(id.startsWith('C-')?'$slide:':'$screen:')+id]?.fields||{};
    return f['transport-'+index]||(id==='U05'&&!hasAuthoredScreenType(id)?({1:'mt',2:'auto'})[index]:undefined);
  }
  function hasTransportAnswers(id){return id==='U05'&&(!hasAuthoredScreenType(id)||meetingChoiceGroups().find(g=>g.id==='answer:U05')?.options.some(o=>o.transport));}
  function setMeetingChoice(id,kind,values){
    const key=sceneKey(id);routeGraph.clearChoice(id);
    if(kind==='targets'){graphChoices.set(key,values);return;}
    multipleChoices.set(key,values);accents.set(key,values[0]||0);
    if(hasTransportAnswers(id)){travelChoices=[...new Set(values.map(n=>transportForAnswer(id,n)).filter(Boolean))];byId('lead-transport').value=travelChoices[0]||'';}
  }
  function clearStoryChoice(id){
    setMeetingChoice(id,'answers',[]);graphChoices.delete(sceneKey(id));
    if(id.startsWith('N-'))graphChoices.set(sceneKey(id),[]);
  }
  function recordGraphChoice(id,target,condition){
    if(/^answer\d+$/.test(condition)){const n=Number(condition.slice(6));setMeetingChoice(id,'answers',[...new Set([...selectedChoices(id),n])].sort((a,b)=>a-b));}
    else if(id==='U05'&&['mt','auto','pd'].includes(condition)){
      const option=meetingChoiceGroups().find(g=>g.scene===id&&g.kind==='answers')?.options.find(o=>o.transport===condition);
      if(option)setMeetingChoice(id,'answers',[...new Set([...selectedChoices(id),option.value])].sort((a,b)=>a-b));
      else graphChoices.set(sceneKey(id),[...new Set([...(graphChoices.get(sceneKey(id))||[]),target])]);
    }else graphChoices.set(sceneKey(id),[...new Set([...(graphChoices.get(sceneKey(id))||[]),target])]);
  }
  function toggleGraphChoice(id,target,condition){
    const index=/^answer\d+$/.test(condition)?Number(condition.slice(6)):id==='U05'?meetingChoiceGroups().find(g=>g.scene===id&&g.kind==='answers')?.options.find(o=>o.transport===condition)?.value:undefined;
    if(index!==undefined){const selected=selectedChoices(id);setMeetingChoice(id,'answers',selected.includes(index)?selected.filter(n=>n!==index):[...selected,index].sort((a,b)=>a-b));return;}
    const values=graphChoices.get(sceneKey(id))||[],removing=values.includes(target);graphChoices.set(sceneKey(id),removing?values.filter(t=>t!==target):[...values,target]);
    if(id==='U05'&&['auto','mt','pd'].includes(condition)){const modes=travelChoices.length?travelChoices:[get('lead-transport')].filter(Boolean);travelChoices=removing?modes.filter(mode=>mode!==condition):[...new Set([...modes,condition])];byId('lead-transport').value=travelChoices[0]||'';}
  }
  function renderMeetingChoices(){
    const host=byId('needs-choice-groups');host.replaceChildren();
    for(const stage of storyStages){
      if(stageHidden(stage.number)&&!document.body.classList.contains('editor-on'))continue;
      const groups=meetingChoiceGroups().filter(g=>g.stage===stage.number);if(!groups.length)continue;
      const section=document.createElement('details'),heading=document.createElement('summary');heading.textContent=stage.number+'. '+stage.title;section.append(heading);section.dataset.choiceStage=stage.number;let count=0;
      for(const group of groups){
        const selected=group.kind==='answers'?selectedChoices(group.scene):(graphChoices.get(sceneKey(group.scene))||[]),fieldset=document.createElement('fieldset'),legend=document.createElement('legend');
        fieldset.dataset.choiceGroup=group.id;fieldset.dataset.choiceScene=group.scene;fieldset.dataset.kind=group.kind;legend.textContent=group.title;fieldset.append(legend);
        for(const option of group.options){const label=document.createElement('label'),input=document.createElement('input'),span=document.createElement('span');input.type='checkbox';input.value=option.value;input.checked=selected.includes(option.value);if(input.checked)count++;span.textContent=option.label;label.append(input,span);fieldset.append(label);input.onchange=()=>{fieldset.dataset.dirty='true';if(hasTransportAnswers(group.scene)&&group.kind==='answers'){const modes=[...fieldset.querySelectorAll('input:checked')].map(i=>transportForAnswer('U05',Number(i.value)));needsDialog.querySelectorAll('input[name="travel-modes"]').forEach(i=>i.checked=modes.includes(i.value));}};}
        const clear=document.createElement('button');clear.type='button';clear.className='secondary clear-meeting-group';clear.textContent='Очистить выбор';clear.onclick=()=>{fieldset.querySelectorAll('input').forEach(i=>i.checked=false);fieldset.dataset.dirty='true';if(hasTransportAnswers(group.scene))needsDialog.querySelectorAll('input[name="travel-modes"]').forEach(i=>i.checked=false);};fieldset.append(clear);section.append(fieldset);
      }
      if(count)heading.append(document.createTextNode(' · выбрано '+count));section.open=count>0||stage.number===stageForScene(currentScene)?.number;host.append(section);
    }
    if(!host.children.length)host.textContent='На этих слайдах пока нет вариантов выбора.';
  }
  function refreshNextSlide(){
    const next=nextFor(currentScene),label=byId('next-slide-preview');
    if(isApartmentWelcome()&&!apartmentStorySelection().rooms)label.textContent='Выберите количество комнат';
    else if(isApartmentWelcome()&&!apartmentStorySelection().variant)label.textContent='Уточните, будут ли в квартире жить дети';
    else if(currentScene==='U20'&&stageHidden(10))label.textContent='Подбор квартиры: согласуйте следующий шаг';
    else if(stageForScene(currentScene)?.number===2&&stageForScene(next)?.number!==2)label.textContent='Далее: выбор проекта';
    else if(route.at(-1)?.lifePreview)label.textContent='Далее: к выбранной планировке';
    else if(currentScene==='U20'&&route.some(s=>s.id==='U16'))label.textContent='Далее: список кандидатов';
    else label.textContent=next?'Следующий слайд: '+slideTitle(next,activeAuthoringDoc):routeGraph.handles(currentScene)?'Выберите истории для продолжения':'История завершена';
    window.PresenterBlockNavigation?.refresh();
    document.dispatchEvent(new Event('presenter:next-route'));
  }
  function isMeetingClosing(){return Boolean(window.PresenterMeetingClosing?.enabled(activeAuthoringDoc,currentScene));}
  function navigationCompletion(){return isMeetingClosing()?'Перейдем к актуальным предложениям Эко Бунино':currentScene==='U20'&&stageHidden(10)?'Подбор квартиры: согласуйте следующий шаг':'';}
  function closingProjection(){const goals=selectedChoices('U15').map(n=>({2:'rent',3:'resale'})[n]).filter(Boolean);return window.PresenterMeetingClosing.project({rooms:get('lead-rooms'),kids:get('lead-children'),budget:Number(get('lead-budget')),purpose:get('lead-purpose'),when:get('lead-when'),moveDate:get('lead-date'),payment:needsExtra.payment,finish:needsExtra.finish,planFeature:needsExtra['plan-feature'],view:needsExtra.view,area:Number(needsExtra.area),floor:Number(needsExtra.floor),preferences:needsExtra.preferences,investmentGoals:goals,topics:[...additionalNeeds,...meetingTopics(),get('lead-topic'),...(get('work')==='yes'?['work']:[])],transport:[...travelChoices,get('lead-transport')]});}
  function updateMeetingClosing(){
    if(!isMeetingClosing())return;
    window.PresenterMeetingClosing.render(stage.querySelector('[data-meeting-closing]'),closingProjection(),{manager:true,onEdit:()=>byId('all-needs').click()});
    byId('next').hidden=false;byId('next').disabled=false;byId('next').textContent='Открыть подбор';byId('skip-scene').hidden=true;
    byId('next-slide-preview').textContent='Перейдем к актуальным предложениям Эко Бунино';
  }
  const meetingStorageKey=PresenterWorkspace.key('samolet.presenter.meeting.v1')+'.'+session;
  const meetingFields=[...new Set([...Object.values(needsBindings),'children','school','work','future','priority','room-count','price-limit','lead-route-limit'])];
  function persistMeeting(){
    if(!route?.length)return;
    try{sessionStorage.setItem(meetingStorageKey,JSON.stringify({version:1,fields:Object.fromEntries(meetingFields.map(id=>[id,get(id)])),answers,additionalNeeds:[...additionalNeeds],needsExtra,autofill:{seen:[...autofillSeen],fields:[...autofillBlockedFields],topics:[...autofillBlockedTopics],ownedFields:[...autofillOwnedFields],ownedTopics:[...autofillOwnedTopics],preview:[...autofillPreviewKeys]},choices:[...multipleChoices],graphChoices:[...graphChoices],travelChoices,accents:[...accents],route:route.filter(s=>!s.lifePreview).map(s=>({id:s.id,project:s.project})),confirmedTopic,intakeDraft}));}catch{/* The live meeting remains usable when browser storage is unavailable. */}
  }
  function restoreMeeting(){
    try{
      const saved=JSON.parse(sessionStorage.getItem(meetingStorageKey)||'null');if(saved?.version!==1)return;
      for(const id of meetingFields){const value=saved.fields?.[id];if(typeof value==='string'&&value.length<=1200)byId(id).value=value;}
      answers=saved.answers&&typeof saved.answers==='object'?saved.answers:{};
      additionalNeeds=new Set((saved.additionalNeeds||[]).filter(v=>typeof v==='string'&&v.length<80));needsExtra=saved.needsExtra||{};
      for(const[key,values]of saved.choices||[])if(typeof key==='string'&&Array.isArray(values))multipleChoices.set(key,values.filter(n=>Number.isInteger(n)&&n>0&&n<=20));
      for(const[key,values]of saved.graphChoices||[])if(typeof key==='string'&&Array.isArray(values))graphChoices.set(key,values.filter(v=>typeof v==='string'&&v.length<100));
      const safeAutofill=key=>(saved.autofill?.[key]||[]).filter(v=>typeof v==='string'&&v.length<1600).slice(0,1000);autofillSeen=new Set(safeAutofill('seen'));autofillBlockedFields=new Set(safeAutofill('fields'));autofillBlockedTopics=new Set(safeAutofill('topics'));autofillOwnedTopics=new Set(safeAutofill('ownedTopics'));autofillPreviewKeys=new Set(safeAutofill('preview'));autofillOwnedFields=new Map((saved.autofill?.ownedFields||[]).filter(pair=>Array.isArray(pair)&&pair.length===2&&[...Object.keys(needsBindings),...extraFields].includes(pair[0])&&typeof pair[1]==='string'&&pair[1].length<=1200).slice(0,100));
      travelChoices=(saved.travelChoices||[]).filter(v=>['mt','auto','pd'].includes(v));
      for(const[key,value]of saved.accents||[])if(typeof key==='string'&&Number.isInteger(value)&&value>=0&&value<=20)accents.set(key,value);
      // Reload returns to the opening slide; the private request and all branch selections survive.
      confirmedTopic=typeof saved.confirmedTopic==='string'?saved.confirmedTopic:'';intakeDraft=saved.intakeDraft||{};syncSchoolControl();
      lastLeadBudget=get('lead-budget');lastLeadRooms=get('lead-rooms');
    }catch{/* Corrupt private meeting state is never imported as presentation content. */}
  }
  function refreshMeetingUI(){
    const editing=document.body.classList.contains('editor-on'),action=byId('cue-action'),cue=byId('cue');
    action.hidden=!editing&&!action.textContent.trim();cue.hidden=!editing&&!cue.textContent.trim();cue.closest('.cue-card').hidden=!editing&&action.hidden&&cue.hidden;
    byId('cue-meta').hidden=true;byId('quick-needs').hidden=true;byId('known-needs-empty').hidden=true;
    const hasNeeds=byId('known-needs').children.length>0,interactive=['authored-needs','infrastructure-controls','experience-controls','visual-controls'].some(id=>!byId(id).hidden);
    byId('needs-card').classList.toggle('empty-needs',!hasNeeds&&!interactive&&!editing);
    byId('all-needs').textContent=hasNeeds?'Изменить потребности':'Потребности';
    refreshNextSlide();updateMeetingClosing();
  }
  window.PresenterMeetingUI={refresh:refreshMeetingUI};
  function showAuthoredNeeds(doc){
    activeAuthoringDoc=doc;cleanReviewedTransportNeeds();syncChoiceNeeds();
    const custom=Boolean(publicStory.scenes[currentScene]?.custom),authored=hasAuthoredScreenType(currentScene),controlled=custom||authored;
    const definition=doc.scenes?.[(custom?'$slide:':'$screen:')+currentScene]?.fields||{},mode=definition.needsMode||'common';
    byId('needs-card').dataset.needsMode=custom?mode:'common';
    byId('configure-needs').hidden=false;
    showKnownNeeds();
    byId('quick-needs').hidden=true;
    byId('authored-needs').hidden=!controlled||mode!=='question';
    if(authored)for(const id of ['visual-controls','branch-options','household-fields','future-fields','priority-fields'])byId(id).hidden=true;
    const options=byId('authored-answers');options.replaceChildren();
    if(!controlled||mode!=='question'){refreshMeetingUI();return;}
    byId('authored-question').textContent=definition.question||'';
    for(const[index,label]of [[0,'Пока не уточнили'],...Object.entries(definition).filter(([key,text])=>/^choice-([1-9]|1[0-9]|20)$/.test(key)&&text.trim()).map(([key,text])=>[Number(key.slice(7)),text]).sort((a,b)=>a[0]-b[0])]){
      const button=document.createElement('button');button.type='button';button.textContent=label;button.dataset.answer=String(index);button.setAttribute('aria-pressed',String(selectedChoices(currentScene).includes(index)||index===0&&!selectedChoices(currentScene).length));
      button.addEventListener('click',()=>window.PresenterSlideController.selectChoice(index,document.body.classList.contains('editor-on')));options.append(button);
    }
    refreshMeetingUI();
  }
  let firstSlidesSignature=JSON.stringify([[],[]]);
  const slideTitle=(id,doc)=>{
    if(doc.scenes?.['$label:'+id]?.fields.title)return doc.scenes['$label:'+id].fields.title;
    for(const[key,record]of Object.entries(doc.scenes||{})){
      try{const parts=JSON.parse(key);if(Array.isArray(parts)&&parts[0]===demoProject&&parts[1]===id&&parts[2]==='brand'&&(!id.startsWith('C-')||parts[4]===0)&&Object.hasOwn(record.fields||{},'title'))return record.fields.title||'Без названия';}catch(_){}
    }
    return brandContent.scenes[id]?.title||'Новый слайд';
  };
  window.PresenterSlideController={
    commonMedia(id){return Boolean(publicStory.scenes[id]&&displayedAccent(id)===0&&(hasAuthoredScreenType(id)||!isLivingScene(id)||!selectedLiving()));},
    navigation(){
      const stage=stageForScene(currentScene);if(!stage||!publicStory.scenes[currentScene])return null;
      const graph=routeGraph.handles(currentScene),hidden=new Set(activeAuthoringDoc.layout?.['hidden-slides']||[]);
      let ids=(graph?routeGraph.sequence():stage.scenes).filter(id=>publicStory.scenes[id]&&stageForScene(id)?.number===stage.number&&!hidden.has(id)&&!skippedSlides.has(id));
      if(stage.number===9&&!activeAuthoringDoc.layout?.['story-links-nine']){const film=activeAuthoringDoc.scenes?.['$slide:'+currentScene]?.fields.role==='apartment-film'?currentScene:apartmentFilmTarget();if(film&&!ids.includes(film))ids.splice(Math.min(1,ids.length),0,film);}
      ids=[...new Set(ids)];if(!ids.includes(currentScene))ids=[currentScene];
      const completion=navigationCompletion(),target=completion?null:nextFor(currentScene),hiddenNext=Boolean(target&&stageHidden(stageForScene(target)?.number)),next=hiddenNext?null:target;
      return{current:currentScene,index:ids.indexOf(currentScene),stage:stage.number,slides:ids.map(id=>({id,title:id===currentScene?byId('stage').querySelector('h1')?.textContent||slideTitle(id,activeAuthoringDoc):slideTitle(id,activeAuthoringDoc)})),next:next?{id:next,title:slideTitle(next,activeAuthoringDoc)}:null,endLabel:completion||null,needsChoice:!next&&graph&&!completion&&!hiddenNext};
    },
    chooseBranch(){routeGraph.choose();},
    apply(doc){
      const definitions=Object.entries(doc.scenes||{}).filter(([key])=>key.startsWith('$slide:'));
      skippedSlides=new Set(doc.layout?.['skipped-slides']||[]);
      const hidden=new Set([...(doc.layout?.['hidden-slides']||[]),...skippedSlides]),signature=JSON.stringify([definitions,[...hidden],doc.scenes?.$global?.fields?.['stage-10-visibility'],doc.scenes?.$global?.fields?.['apartment-stories-enabled'],doc.scenes?.$global?.fields?.['apartment-family-min-rooms']]);if(signature===firstSlidesSignature)return;
      firstSlidesSignature=signature;activeAuthoringDoc=doc;const previousStage=stageForScene(currentScene),previousIndex=previousStage?.scenes.indexOf(currentScene)||0;
      const allCustom=[];
      for(const stage of storyStages){
        const base=originalStages.find(item=>item.number===stage.number),slides=base.scenes.filter(id=>!hidden.has(id));
        for(const[key,record]of definitions.filter(([,record])=>Number(record.fields.stage)===stage.number)){
          const id=key.slice(7);if(hidden.has(id))continue;allCustom.push(id);if(record.fields.role==='apartment-film')continue;if(record.fields.position==='first')slides.unshift(id);else{const after=slides.indexOf(record.fields.after);slides.splice(after>=0?after+1:slides.length,0,id);}
        }
        stage.scenes=slides;const first=slides.find(id=>activeAuthoringDoc.scenes?.['$slide:'+id]?.fields.position==='first'),fallback=Object.entries(publicStory.scenes).find(([id])=>!hidden.has(id)&&stageForScene(id)?.number===stage.number)?.[0];stage.entry=first|| (slides.includes(base.entry)?base.entry:slides[0]||fallback);
        chapters[stage.number-1].firstElementChild.disabled=!stage.entry;
        chapters[stage.number-1].hidden=stageHidden(stage.number);
        if(base.groups?.length){stage.groups=base.groups.map(group=>({...group,scenes:group.scenes.filter(id=>slides.includes(id))}));for(const id of slides.filter(id=>!base.scenes.includes(id))){const prior=slides[slides.indexOf(id)-1],group=activeAuthoringDoc.scenes?.['$slide:'+id]?.fields.position==='first'?stage.groups[0]:stage.groups.find(item=>item.scenes.includes(prior))||stage.groups.at(-1);group.scenes.splice(group.scenes.indexOf(prior)+1,0,id);}}
      }
      openingOrder.splice(0,openingOrder.length,...storyStages.filter(stage=>stage.number<3).flatMap(stage=>stage.scenes));
      const main=storyStages.filter(stage=>stage.number>=3&&!stageHidden(stage.number)).flatMap(stage=>stage.scenes);
      managerStory.main.splice(0,managerStory.main.length,...main);managerStory.short.splice(0,managerStory.short.length,...main.filter(id=>baseShort.includes(id)||allCustom.includes(id)));
      const invalid=id=>hidden.has(id)||stageHidden(stageForScene(id)?.number)||(id.startsWith('C-')&&!allCustom.includes(id));
      if(route?.length){
        if(invalid(currentScene)){const next=stageHidden(previousStage?.number)?storyStages.find(s=>s.number===9).entry:previousStage?.scenes[Math.min(previousIndex,previousStage.scenes.length-1)]||openingOrder[0]||order[0];route=[{id:next,project:demoProject}];}
        else route=route.filter(step=>!invalid(step.id));
        if(publicStory.scenes[currentScene]?.custom)currentScene=undefined;
        show(true);
      }
    },
    refreshTitles(doc,ready=false){
      choiceNeedsReady=ready;showAuthoredNeeds(doc);
      if(!document.body.classList.contains('editor-on')&&currentAccent!==displayedAccent()){applyVisualAccent(displayedAccent());publish();}
      showInfrastructureControls(currentScene);showFollowingControls(currentScene);showGraphTravelChoices(currentScene);if(routeGraph.visible()){routeGraph.render();return;}for(const button of byId('stage-outline').querySelectorAll('[data-stage-scene]'))button.textContent=slideTitle(button.dataset.stageScene,doc);
    },
    selectChoice(index,preview=false){routeGraph.clearChoice(currentScene);if(!publicStory.scenes[currentScene]?.custom&&!hasAuthoredScreenType(currentScene))return;const valid=index===0||visualContexts[currentScene]?.[index-1];if(!valid)return;const def=activeAuthoringDoc.scenes?.[(publicStory.scenes[currentScene]?.custom?'$slide:':'$screen:')+currentScene]?.fields||{},travel=def['transport-'+index];if(['auto','mt','pd'].includes(travel))byId('lead-transport').value=travel;if(preview){multipleChoices.set(sceneKey(),index?[index]:[]);accents.set(sceneKey(),index);show(true);}else toggleChoice(currentScene,index);},
    stage(){return stageForScene(currentScene)?.number||1;},
    after(){const stage=stageForScene(currentScene)||storyStages[0];return stage.scenes.includes(currentScene)?currentScene:stage.scenes.at(-1)||'';},
    open(id){if(publicStory.scenes[id]&&stageForScene(id)&&!skippedSlides.has(id))go(id,demoProject);},
    canDelete(){return Boolean(publicStory.scenes[currentScene]&&stageForScene(currentScene)&&!skippedSlides.has(currentScene)&&storyStages.flatMap(s=>s.scenes).length>1);}
  };
  restart(true);
  showStartupReady();

  return {
    publish,
    close() {
      hub.close();
      copyDialog.close();
      routePlanner.reset();
      meetingSelection.reset();
      admissions.clear();
      catalogShare.close();
      catalogPreview?.close();
      routeGraph.close();
      events.abort();
      observer.disconnect();
      liveInk?.close();
      if (frame !== null) { if(liveInk)clearTimeout(frame);else cancelAnimationFrame(frame); }
      byId("workspace").hidden = true;
      byId("show-actions").hidden = true;
      byId("practice").value = "none";
      byId("route-mode").value = "full";
      for (const key of [...intakeExtra, "lead-purpose", "lead-topic", "lead-children", "lead-budget", "lead-when", "children", "school", "work", "future", "priority", "room-count", "price-limit", "confirmed", "selection-result"]) {
        byId(key).value = "";
      }
      currentScene = undefined;
      stage.replaceChildren();
    }
  };
}

function startLocalManager() {
  let session;
  const navigation=performance.getEntriesByType('navigation')[0]?.type;
  if(navigation==='reload'||navigation==='back_forward')try{session=sessionStorage.getItem(PresenterWorkspace.key('samolet.presenter.demo-session'));}catch(_){}
  if(!/^[a-f0-9-]{36}$/i.test(session||'')){session=crypto.randomUUID();try{sessionStorage.setItem(PresenterWorkspace.key('samolet.presenter.demo-session'),session);}catch(_){}}
  const channel = new BroadcastChannel(`eco-bunino:${PresenterWorkspace.id}:${session}`);
  const viewers = new Map();
  const presentation = startManager(session, (state) => channel.postMessage({ type: "state", ...state }));
  function connectionStatus() {
    for (const [id, seen] of viewers) if (Date.now() - seen > 5000) viewers.delete(id);
    byId("status").textContent = viewers.size ? "Клиентский экран подключён" : "Клиентский экран закрыт";
    document.dispatchEvent(new Event('presenter:connection-status'));
  }
  channel.onmessage = ({ data }) => {
    if (typeof data?.viewer !== "string") return;
    if (data.type === "viewer-ready") {
      viewers.set(data.viewer, Date.now());
      presentation.publish();
    }
    if (data.type === "viewer-leave") viewers.delete(data.viewer);
    connectionStatus();
  };
  setInterval(connectionStatus, 1500);
}

PresenterWorkspace.ready.then(() => {
if (location.protocol !== "file:") {
  if (window.presenterConfig) {
    byId("login").hidden = false;
    import(`./network.js?v=${showRelease}`).then(({ startNetworkManager }) => startNetworkManager(startManager))
      .then(showStartupReady)
      .catch(showStartupError);
  } else if (["localhost", "127.0.0.1"].includes(location.hostname)
      || new URLSearchParams(location.search).get("demo") === "1") {
    startLocalManager();
  } else {
    byId("login").hidden = false;
    byId("login-status").textContent = "Для командного входа подключите Firebase. Сценарий можно пройти в режиме демо.";
    byId("open-demo").hidden = false;
    showStartupReady();
  }
}

});
