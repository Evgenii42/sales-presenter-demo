
const colors=['#102C4E','#FFFFFF','#007BFB','#0B8D74','#F3F7FB','#ED735B','#DCEAFF','#657991'];
const vars=await figma.variables.getLocalVariablesAsync();
const names=['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'];
function rgb(h){return {r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255};}
for(let i=0;i<vars.length;i++){vars[i].name=names[i];vars[i].setValueForMode(Object.keys(vars[i].valuesByMode)[0],{...rgb(colors[i]),a:1});}
const styles=await figma.getLocalTextStylesAsync();
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
for(const st of styles){st.fontName={family:'Golos Text',style:st.name==='Title'||st.name==='Header'?'Bold':'Regular'};}

const C=Object.fromEntries(['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'].map((n,i)=>[n,$fig.getVar('VariableID:1:'+String(9+i))]));
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
function fill(c){return [{type:'SOLID',color:c}];}
function tx(p,s,x,y,w,size=36,c=C.Ink,bold=false){const n=$fig.text({name:s.slice(0,64),characters:s,width:w,fontName:{family:'Golos Text',style:bold?'Bold':'Regular'},fontSize:size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:fill(c)});p.append(n);n.set({x,y});return n;}
function rc(p,x,y,w,h,c,r=0){const n=$fig.rectangle({name:'Graphic',width:w,height:h,fills:fill(c),cornerRadius:r});p.append(n);n.set({x,y});return n;}
function slide(name,n,bg=C.Paper){const s=$fig.slide({name,fills:fill(bg)});tx(s,'САМОЛЕТ  /  РУССКИЙ МАРКЕТИНГ',112,58,1500,23,bg===C.Blue||bg===C.Ink?C.White:C.Blue,true);tx(s,String(n).padStart(2,'0')+' / 15',1640,994,170,22,bg===C.Blue||bg===C.Ink?C.White:C.Muted);return s;}
function foot(s,t,dark=false){tx(s,t,112,994,1460,20,dark?C.White:C.Muted);}
const created=[];

const s1=slide('01 · Русский маркетинг как процесс',1,C.Blue);created.push(s1);
tx(s1,'Русский маркетинг,\nкоторый помогает\nпринять решение',112,190,1240,104,C.White,true);
tx(s1,'Исследование моделей и способов подготовки текста',118,648,1120,37,C.White);
[['01','Задача'],['02','Основания'],['03','Текст'],['04','Проверка']].forEach((a,i)=>{const y=188+i*155;rc(s1,1480,y+16,4,112,C.Pale);tx(s1,a[0],1540,y,220,26,C.Pale);tx(s1,a[1],1540,y+42,290,38,C.White,true);});
foot(s1,'18 ноября 2026  ·  Рабочие результаты и ограничения',true);
const s2=slide('02 · Что считаем успехом',2);created.push(s2);
tx(s2,'Нам нужен процесс,\nа не удачный ответ',112,166,1150,80,C.Ink,true);
tx(s2,'90+',1390,160,420,146,C.Blue,true);tx(s2,'из 100 у разных\nнезависимых моделей',1410,350,390,32,C.Ink);
[['Текст помогает выбрать','Понятная задача, естественный русский, доступный следующий шаг.'],['Факты выдерживают проверку','Ни лишней комнаты, ни обещанной доходности, ни неизвестного времени пути.'],['Менеджер может провести встречу','Рассказ работает в интерфейсе и понятен человеку без знания проекта.']].forEach((a,i)=>{let y=438+i*150;rc(s2,112,y+10,6,100,i===0?C.Blue:i===1?C.Green:C.Ink);tx(s2,a[0],148,y,1160,37,C.Ink,true);tx(s2,a[1],148,y+54,1120,30,C.Muted);});
foot(s2,'Рост конверсии требует отдельной проверки. Модельный балл его не доказывает.');
const s3=slide('03 · Что показали прошлые опыты',3);created.push(s3);
tx(s3,'Больше контекста\nне гарантирует лучший текст',112,160,1680,76,C.Ink,true);
[['Редакционный RAG','82,12 → 79,79','Первый опыт: извлеченные примеры не улучшили оценку.'],['Настройки T-lite','65,67 → 71,17','Настройки разработчика помогли в одном сравнении.'],['Короткий запрос Kimi','80,50 / 86,33','Новые N: DeepSeek и GLM. Порог не пройден.'],['Общий бриф и адаптеры','86,00 → 94,67','На U новый процесс лучше контроля у Gemini.']].forEach((a,i)=>{let y=404+i*126;rc(s3,112,y+100,1695,1,C.Pale);tx(s3,a[0],112,y,530,32,C.Ink,true);tx(s3,a[1],660,y-7,470,43,i===3?C.Blue:C.Ink,true);tx(s3,a[2],1160,y,647,27,C.Muted);});
foot(s3,'Разные опыты и шкалы: строки нельзя читать как общий рейтинг моделей.');
const s4=slide('04 · Практики из первичных источников',4,C.Ink);created.push(s4);
tx(s4,'Три практики, которые\nстоит проверять вместе',112,166,1660,80,C.White,true);
[['Запрос','Ясная задача + пример нужной формы','Google рекомендует конкретные инструкции и примеры. Проверяем один образец под канал.'],['Контекст','Нужный фрагмент + границы переноса','Contextual Retrieval улучшает поиск. Это не доказательство качества русского маркетинга.'],['Проверка','Несколько проверок вместо одного балла','Anthropic разделяет задачи и проверки. Мы отдельно проверяем язык, факты и рабочий сценарий.']].forEach((a,i)=>{let x=112+i*580;rc(s4,x,424,520,5,i===2?C.Green:C.Blue);tx(s4,a[0],x,470,510,27,C.Pale,true);tx(s4,a[1],x,532,500,43,C.White,true);tx(s4,a[2],x,690,510,30,C.White);});
foot(s4,'Первичные источники: Google Prompt Design · Anthropic Contextual Retrieval · Demystifying Evals',true);

await $fig.done(); return {slides:created.map(s=>({id:s.node.id,name:s.node.name,width:s.node.width,height:s.node.height}))};