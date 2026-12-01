
const C=Object.fromEntries(['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'].map((n,i)=>[n,$fig.getVar('VariableID:1:'+String(9+i))]));
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
function fill(c){return [{type:'SOLID',color:c}];}
function tx(p,s,x,y,w,size=36,c=C.Ink,bold=false){const n=$fig.text({name:s.slice(0,64),characters:s,width:w,fontName:{family:'Golos Text',style:bold?'Bold':'Regular'},fontSize:size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:fill(c)});p.append(n);n.set({x,y});return n;}
function rc(p,x,y,w,h,c,r=0){const n=$fig.rectangle({name:'Graphic',width:w,height:h,fills:fill(c),cornerRadius:r});p.append(n);n.set({x,y});return n;}
function slide(name,n,bg=C.Paper){const s=$fig.slide({name,fills:fill(bg)});tx(s,'САМОЛЕТ  /  РУССКИЙ МАРКЕТИНГ',112,58,1500,23,bg===C.Blue||bg===C.Ink?C.White:C.Blue,true);tx(s,String(n).padStart(2,'0')+' / 15',1640,994,170,22,bg===C.Blue||bg===C.Ink?C.White:C.Muted);return s;}
function foot(s,t,dark=false){tx(s,t,112,994,1460,20,dark?C.White:C.Muted);}
const created=[];

const DATA={"dev": [{"arm": "full_phrase", "n": 12, "mean": 90.5, "min": 80, "critical": 0, "preferred": 4, "formal_pass": 12}, {"arm": "atomic", "n": 12, "mean": 91.25, "min": 86, "critical": 0, "preferred": 2, "formal_pass": 12}, {"arm": "atomic_example", "n": 12, "mean": 93, "min": 82, "critical": 0, "preferred": 6, "formal_pass": 12}], "fresh": [{"arm": "full_phrase", "n": 8, "mean": 89.88, "min": 79, "critical": 0, "preferred": 2, "formal_pass": 8}, {"arm": "atomic_example", "n": 8, "mean": 94.88, "min": 92, "critical": 0, "preferred": 6, "formal_pass": 8}], "selected": "atomic_example"};
const N={full_phrase:'A · целые фразы',atomic:'B · только значения',atomic_example:'C · значения + пример'};
const s12=slide('12 · Первый тест W',12);created.push(s12);
tx(s12,'Перенос на новые задания',112,160,1700,80,C.Ink,true);
DATA.fresh.forEach((r,i)=>{const x=112+i*880;tx(s12,N[r.arm],x,396,790,37,C.Ink,true);tx(s12,r.mean.toFixed(2).replace('.',','),x,480,790,128,i?C.Blue:C.Ink,true);tx(s12,'минимум '+r.min+' · формально '+r.formal_pass+'/8',x,658,790,31,C.Muted);tx(s12,'критические флаги: '+r.critical,x,718,790,31,r.critical?C.Coral:C.Green);});
tx(s12,'Среднее не заменяет проверку каждого материала.',112,864,1690,41,C.Ink,true);
foot(s12,'8 новых искусственных случаев · один Gemini-рецензент · независимые 90+ не подтверждены.');
const s13=slide('13 · Процесс выпуска v0.2',13,C.Ink);created.push(s13);
tx(s13,'Сохраняем факты.\nПроверяем пользу и язык.',112,160,1680,82,C.White,true);
[['Код','Публичные поля, значения, формат,\nсвязь подписи с ID объекта.'],['Редактор','Смысл обещания, роль человека,\nграмматика и следующий шаг.'],['Команда','Проход встречи, визуальная привязка,\nпригодность для продаж.']].forEach((r,i)=>{const y=440+i*145;tx(s13,r[0],112,y,480,47,i===0?C.Pale:i===1?C.White:C.Green,true);tx(s13,r[1],650,y,1140,35,C.White);rc(s13,112,y+110,1690,1,C.Muted);});
foot(s13,'Один высокий балл не запускает публикацию. Выбранный способ остается исследовательским кандидатом.',true);
const s14=slide('14 · Следующий цикл и ответственность',14);created.push(s14);
tx(s14,'Следующий цикл\nдолжен добавить людей',112,160,1700,80,C.Ink,true);
[['Продукт','Зафиксировать контроль, критерии\nи доступ к независимым рецензентам.'],['Методолог','Принять бриф и ветвления,\nподготовить эталонные ситуации.'],['Бренд','Принять тон и небольшой набор\nпримеров под каждый формат.'],['Продажи','Пройти встречу без знания проекта\nи отметить места, где не хватает опоры.']].forEach((r,i)=>{let y=430+i*119;tx(s14,r[0],112,y,400,36,C.Blue,true);tx(s14,r[1],620,y,1180,32,C.Ink);});
foot(s14,'Независимое ревью ограничено квотами. Затем новый набор случаев и качественный тест встречи в хабе.');
const s15=slide('15 · Источники и воспроизводимость',15);created.push(s15);
tx(s15,'Источники и следы эксперимента',112,160,1700,72,C.Ink,true);
const sources=[['Google · Prompt Design','aistudio.google.com/docs/prompting-strategies'],['Anthropic · Building Effective Agents','anthropic.com/research/building-effective-agents'],['Anthropic · Contextual Retrieval','anthropic.com/research/contextual-retrieval'],['Anthropic · Demystifying Evals','anthropic.com/research/demystifying-evals-for-ai-agents'],['MT-Bench · ограничения LLM-судей','arxiv.org/abs/2306.05685']];
sources.forEach((r,i)=>{let y=352+i*111;tx(s15,r[0],112,y,1060,31,C.Ink,true);tx(s15,r[1],112,y+46,1090,23,C.Blue);});
rc(s15,1280,350,5,530,C.Blue);
tx(s15,'Все исходные ответы\nсохранены',1330,350,470,42,C.Ink,true);
tx(s15,'U: universal-flow-2026-11-18\n\nV15 и W: grammar-flow-2026-11-18\n\nПротоколы, запросы, оценки,\nошибки и журнал изменений\nв outputs/editorial-rag-lab.',1330,520,470,28,C.Muted);
foot(s15,'Исследования дают основания для гипотез. Их результаты не переносятся автоматически на русский маркетинг.');

await $fig.done(); return {slides:created.map(s=>({id:s.node.id,name:s.node.name,width:s.node.width,height:s.node.height}))};