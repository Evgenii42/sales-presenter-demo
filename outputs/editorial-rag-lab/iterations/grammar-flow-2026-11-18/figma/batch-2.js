
const C=Object.fromEntries(['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'].map((n,i)=>[n,$fig.getVar('VariableID:1:'+String(9+i))]));
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
function fill(c){return [{type:'SOLID',color:c}];}
function tx(p,s,x,y,w,size=36,c=C.Ink,bold=false){const n=$fig.text({name:s.slice(0,64),characters:s,width:w,fontName:{family:'Golos Text',style:bold?'Bold':'Regular'},fontSize:size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:fill(c)});p.append(n);n.set({x,y});return n;}
function rc(p,x,y,w,h,c,r=0){const n=$fig.rectangle({name:'Graphic',width:w,height:h,fills:fill(c),cornerRadius:r});p.append(n);n.set({x,y});return n;}
function slide(name,n,bg=C.Paper){const s=$fig.slide({name,fills:fill(bg)});tx(s,'САМОЛЕТ  /  РУССКИЙ МАРКЕТИНГ',112,58,1500,23,bg===C.Blue||bg===C.Ink?C.White:C.Blue,true);tx(s,String(n).padStart(2,'0')+' / 15',1640,994,170,22,bg===C.Blue||bg===C.Ink?C.White:C.Muted);return s;}
function foot(s,t,dark=false){tx(s,t,112,994,1460,20,dark?C.White:C.Muted);}
const created=[];

const s5=slide('05 · Общий процесс и четыре адаптера',5);created.push(s5);
tx(s5,'Один процесс.\nРазные формы материала.',112,160,1700,78,C.Ink,true);
['Задача\nчитателя','Разрешенные\nфакты','Форма\nматериала','Черновик','Проверки','Правка','Приемка'].forEach((t,i)=>{const x=112+i*244;rc(s5,x,432,216,160,i===4?C.Blue:C.Pale,18);tx(s5,t,x+20,480,180,29,i===4?C.White:C.Ink,true);if(i<6){rc(s5,x+216,508,28,4,C.Blue);}});
tx(s5,'При ошибке возвращаемся к тексту. Исходник и причина правки сохраняются.',112,650,1670,33,C.Muted);
['Рассказ на экране','Первый экран сайта','Письмо после встречи','Подписи к визуалу'].forEach((t,i)=>{tx(s5,String(i+1).padStart(2,'0'),112+i*438,800,100,25,C.Blue,true);tx(s5,t,112+i*438,846,390,32,C.Ink,true);});
foot(s5,'Закрытые сведения исключаются до отправки модели. Клиентский материал и рабочие поля разделены.');
const s6=slide('06 · Что дал общий бриф на U',6);created.push(s6);
tx(s6,'Новый бриф лучше контроля\nв предварительном сравнении',112,160,1740,74,C.Ink,true);
[['Короткий запрос с адаптерами',86,C.Muted],['Новый бриф и общий процесс',94.67,C.Blue]].forEach((r,i)=>{let y=422+i*194;tx(s6,r[0],112,y,1240,33,C.Ink,true);rc(s6,112,y+70,1360,66,C.Pale,12);rc(s6,112,y+70,1360*r[1]/100,66,r[2],12);tx(s6,r[1].toFixed(2).replace('.',','),1530,y+56,280,67,r[2],true);});
tx(s6,'12 заданий · 4 формата · 3 области',112,856,1100,32,C.Ink,true);
tx(s6,'Минимум нового варианта: 86',112,906,1100,29,C.Muted);
foot(s6,'Один Gemini оценивает тексты Gemini. Независимая приемка 90+ еще не подтверждена.');
const s7=slide('07 · Высокий балл не заменил фактчек',7,C.Ink);created.push(s7);
tx(s7,'94',112,205,600,220,C.White,true);tx(s7,'балла за текст',124,486,610,42,C.Pale);
tx(s7,'Одна лишняя\nхарактеристика',830,190,980,78,C.White,true);
tx(s7,'В источнике',830,440,940,26,C.Pale,true);tx(s7,'2 комнаты и отдельная кухня',830,490,940,42,C.White,true);
tx(s7,'В сгенерированном тексте',830,610,940,26,C.Pale,true);tx(s7,'Две раздельные комнаты',830,660,940,48,C.Coral,true);
tx(s7,'Изолированность не подтверждена.\nУдалили слово, сохранили исходник и правку.',830,790,900,31,C.White);
foot(s7,'U02 · языковая оценка и отдельный смысловой фактчек исходного варианта',true);
const s8=slide('08 · Переносимость на локальную модель',8);created.push(s8);
tx(s8,'Один процесс не обеспечил\nодинаковое качество моделей',112,160,1700,74,C.Ink,true);
[['Gemini · сохраненные тексты',93,C.Blue],['T-lite 2.1 · локально',69.5,C.Muted]].forEach((r,i)=>{const y=430+i*192;tx(s8,r[0],112,y,1080,32,C.Ink,true);rc(s8,112,y+64,1040,62,C.Pale,10);rc(s8,112,y+64,1040*r[1]/100,62,r[2],10);tx(s8,String(r[1]).replace('.',','),1190,y+40,250,64,r[2],true);});
tx(s8,'1 из 4',1470,428,340,64,C.Coral,true);tx(s8,'ответов T-lite прошел\nформальные проверки',1470,524,340,30,C.Ink);
tx(s8,'Локальные рецензенты\nGigaChat и T-lite ранее\nне прошли контроль\nвыдуманной комнаты.',1470,690,340,28,C.Muted);
foot(s8,'4 использованных случая · один рецензент Gemini · различаются также настройки, схема и размер запроса.');

await $fig.done(); return {slides:created.map(s=>({id:s.node.id,name:s.node.name,width:s.node.width,height:s.node.height}))};