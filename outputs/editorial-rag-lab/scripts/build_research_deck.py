"""Materialize native Figma Slides scripts from audited research data."""
from pathlib import Path
import json
from n8n_editorial import LAB,read,save

ROOT=LAB/'iterations/grammar-flow-2026-11-18'
PREAMBLE=r'''
const C=Object.fromEntries(['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'].map((n,i)=>[n,$fig.getVar('VariableID:1:'+String(9+i))]));
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
function fill(c){return [{type:'SOLID',color:c}];}
function tx(p,s,x,y,w,size=36,c=C.Ink,bold=false){const n=$fig.text({name:s.slice(0,64),characters:s,width:w,fontName:{family:'Golos Text',style:bold?'Bold':'Regular'},fontSize:size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:fill(c)});p.append(n);n.set({x,y});return n;}
function rc(p,x,y,w,h,c,r=0){const n=$fig.rectangle({name:'Graphic',width:w,height:h,fills:fill(c),cornerRadius:r});p.append(n);n.set({x,y});return n;}
function slide(name,n,bg=C.Paper){const s=$fig.slide({name,fills:fill(bg)});tx(s,'САМОЛЕТ  /  РУССКИЙ МАРКЕТИНГ',112,58,1500,23,bg===C.Blue||bg===C.Ink?C.White:C.Blue,true);tx(s,String(n).padStart(2,'0')+' / 15',1640,994,170,22,bg===C.Blue||bg===C.Ink?C.White:C.Muted);return s;}
function foot(s,t,dark=false){tx(s,t,112,994,1460,20,dark?C.White:C.Muted);}
const created=[];
'''

THEME=r'''
const colors=['#102C4E','#FFFFFF','#007BFB','#0B8D74','#F3F7FB','#ED735B','#DCEAFF','#657991'];
const vars=await figma.variables.getLocalVariablesAsync();
const names=['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'];
function rgb(h){return {r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255};}
for(let i=0;i<vars.length;i++){vars[i].name=names[i];vars[i].setValueForMode(Object.keys(vars[i].valuesByMode)[0],{...rgb(colors[i]),a:1});}
const styles=await figma.getLocalTextStylesAsync();
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
for(const st of styles){st.fontName={family:'Golos Text',style:st.name==='Title'||st.name==='Header'?'Bold':'Regular'};}
'''

BATCH1=r'''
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
'''

BATCH2=r'''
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
'''

BATCH3_PREFIX=r'''
const s9=slide('09 · Новая гипотеза про грамматику',9);created.push(s9);
tx(s9,'Точные значения.\nСвободная грамматика.',112,160,1700,82,C.Ink,true);
tx(s9,'Жестко закрепленная фраза',112,430,800,29,C.Muted,true);
tx(s9,'«замечания по\nразбор 3 страниц»',112,498,800,65,C.Coral,true);
tx(s9,'Закреплено только число',1030,430,800,29,C.Muted,true);
tx(s9,'Замечания к\n3 страницам',1030,498,780,65,C.Blue,true);
tx(s9,'Число подставляет код. Слова вокруг выбирает автор. Смысл все равно требует проверки.',112,800,1690,37,C.Ink);
foot(s9,'Слева фрагмент T-lite; справа иллюстрация приема, а не результат новой генерации.');
const s10=slide('10 · Протокол нового цикла',10,C.Blue);created.push(s10);
tx(s10,'Три подхода.\nДве стадии проверки.',112,160,1700,86,C.White,true);
[['A','Целые фразы','Сохраненный текущий процесс'],['B','Только значения','Грамматика факта остается свободной'],['C','Значения + пример','Один авторский образец под формат']].forEach((r,i)=>{const x=112+i*580;tx(s10,r[0],x,440,140,70,C.Pale,true);tx(s10,r[1],x,548,530,40,C.White,true);tx(s10,r[2],x,618,510,29,C.White);});
tx(s10,'U / 12',112,798,540,58,C.White,true);tx(s10,'разработка и выбор способа',112,882,750,30,C.White);
tx(s10,'W / 8',1080,798,540,58,C.White,true);tx(s10,'первый тест выбранного способа',1080,882,750,30,C.White);
foot(s10,'W и правило выбора зафиксированы до генерации. Это один модельный рецензент, без приемки команды.',true);
'''

def finish(js):
    return js+'\nawait $fig.done(); return {slides:created.map(s=>({id:s.node.id,name:s.node.name,width:s.node.width,height:s.node.height}))};'

def main():
    folder=ROOT/'figma';folder.mkdir(parents=True,exist_ok=True)
    (folder/'batch-1.js').write_text(finish(THEME+PREAMBLE+BATCH1),encoding='utf8')
    (folder/'batch-2.js').write_text(finish(PREAMBLE+BATCH2),encoding='utf8')
    # Final batches need completed measurements, never placeholder numbers.
    if not (ROOT/'fresh/review/summary.json').exists():print('Batches 1-2 ready; final results pending');return
    dev=read(ROOT/'development/review/summary.json');fresh=read(ROOT/'fresh/review/summary.json');sel=read(ROOT/'selection.json')['selected']
    d=json.dumps({'dev':dev['groups'],'fresh':fresh['groups'],'selected':sel},ensure_ascii=False)
    table=r'''
const DATA=__DATA__;
const s11=slide('11 · Разработка: сопоставимые результаты',11);created.push(s11);
tx(s11,'Что получилось на разработке',112,160,1700,77,C.Ink,true);
['Способ','Среднее','Минимум','Формально','Критические'].forEach((t,i)=>tx(s11,t,[112,820,1070,1310,1570][i],362,[660,220,220,240,260][i],27,C.Muted,true));
const N={full_phrase:'A · целые фразы',atomic:'B · только значения',atomic_example:'C · значения + пример'};
DATA.dev.forEach((r,i)=>{const y=452+i*134;rc(s11,112,y+100,1690,1,C.Pale);tx(s11,N[r.arm],112,y,650,35,C.Ink,true);tx(s11,r.mean.toFixed(2).replace('.',','),820,y-7,210,48,r.arm===DATA.selected?C.Blue:C.Ink,true);tx(s11,String(r.min),1070,y,210,38,C.Ink);tx(s11,r.formal_pass+'/12',1310,y,230,38,C.Ink);tx(s11,String(r.critical),1570,y,230,38,r.critical?C.Coral:C.Green);});
tx(s11,'Выбран для W: '+N[DATA.selected],112,884,1690,36,C.Blue,true);
foot(s11,'U уже использованы · слепое клиентское сравнение · одна семья Google · флаги рецензента, не полный фактчек.');
'''.replace('__DATA__',d)
    (folder/'batch-3.js').write_text(finish(PREAMBLE+BATCH3_PREFIX+table),encoding='utf8')
    closing=r'''
const DATA=__DATA__;
const N={full_phrase:'A · целые фразы',atomic:'B · только значения',atomic_example:'C · значения + пример'};
const s12=slide('12 · Первый тест W',12);created.push(s12);
tx(s12,'Перенос на новые задания',112,160,1700,80,C.Ink,true);
DATA.fresh.forEach((r,i)=>{const x=112+i*880;tx(s12,N[r.arm],x,396,790,37,C.Ink,true);tx(s12,r.mean.toFixed(2).replace('.',','),x,480,790,128,i?C.Blue:C.Ink,true);tx(s12,'минимум '+r.min+' · формально '+r.formal_pass+'/8',x,658,790,31,C.Muted);tx(s12,'критические флаги: '+r.critical,x,718,790,31,r.critical?C.Coral:C.Green);});
tx(s12,'Среднее не заменяет проверку каждого материала.',112,864,1690,41,C.Ink,true);
foot(s12,'8 новых искусственных случаев · один Gemini-рецензент · независимые 90+ не подтверждены.');
const s13=slide('13 · Процесс выпуска v0.2',13,C.Ink);created.push(s13);
tx(s13,'Сохраняем факты.\nПроверяем пользу и язык.',112,160,1680,82,C.White,true);
[['Код','Публичные поля, значения, формат,\nсвязь подписи с ID объекта.'],['Редактор','Смысл обещания, роль человека,\nграмматика и следующий шаг.'],['Команда','Проход встречи, визуальная привязка,\nпригодность для продаж.']].forEach((r,i)=>{const y=440+i*145;tx(s13,r[0],112,y,480,47,i===0?C.Pale:i===1?C.White:C.Pale,true);tx(s13,r[1],650,y,1140,35,C.White);rc(s13,112,y+110,1690,1,C.Muted);});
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
'''.replace('__DATA__',d)
    (folder/'batch-4.js').write_text(finish(PREAMBLE+closing),encoding='utf8')
    save(folder/'data.json',{'development':dev['groups'],'fresh':fresh['groups'],'selected':sel})
    print('All four native slide batches ready')

if __name__=='__main__':main()
