
const C=Object.fromEntries(['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'].map((n,i)=>[n,$fig.getVar('VariableID:1:'+String(9+i))]));
await Promise.all(['Regular','SemiBold','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
function fill(c){return [{type:'SOLID',color:c}];}
function tx(p,s,x,y,w,size=36,c=C.Ink,bold=false){const n=$fig.text({name:s.slice(0,64),characters:s,width:w,fontName:{family:'Golos Text',style:bold?'Bold':'Regular'},fontSize:size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:fill(c)});p.append(n);n.set({x,y});return n;}
function rc(p,x,y,w,h,c,r=0){const n=$fig.rectangle({name:'Graphic',width:w,height:h,fills:fill(c),cornerRadius:r});p.append(n);n.set({x,y});return n;}
function slide(name,n,bg=C.Paper){const s=$fig.slide({name,fills:fill(bg)});tx(s,'САМОЛЕТ  /  РУССКИЙ МАРКЕТИНГ',112,58,1500,23,bg===C.Blue||bg===C.Ink?C.White:C.Blue,true);tx(s,String(n).padStart(2,'0')+' / 15',1640,994,170,22,bg===C.Blue||bg===C.Ink?C.White:C.Muted);return s;}
function foot(s,t,dark=false){tx(s,t,112,994,1460,20,dark?C.White:C.Muted);}
const created=[];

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

const DATA={"dev": [{"arm": "full_phrase", "n": 12, "mean": 90.5, "min": 80, "critical": 0, "preferred": 4, "formal_pass": 12}, {"arm": "atomic", "n": 12, "mean": 91.25, "min": 86, "critical": 0, "preferred": 2, "formal_pass": 12}, {"arm": "atomic_example", "n": 12, "mean": 93, "min": 82, "critical": 0, "preferred": 6, "formal_pass": 12}], "fresh": [{"arm": "full_phrase", "n": 8, "mean": 89.88, "min": 79, "critical": 0, "preferred": 2, "formal_pass": 8}, {"arm": "atomic_example", "n": 8, "mean": 94.88, "min": 92, "critical": 0, "preferred": 6, "formal_pass": 8}], "selected": "atomic_example"};
const s11=slide('11 · Разработка: сопоставимые результаты',11);created.push(s11);
tx(s11,'Что получилось на разработке',112,160,1700,77,C.Ink,true);
['Способ','Среднее','Минимум','Формально','Критические'].forEach((t,i)=>tx(s11,t,[112,820,1070,1310,1570][i],362,[660,220,220,240,260][i],27,C.Muted,true));
const N={full_phrase:'A · целые фразы',atomic:'B · только значения',atomic_example:'C · значения + пример'};
DATA.dev.forEach((r,i)=>{const y=452+i*134;rc(s11,112,y+100,1690,1,C.Pale);tx(s11,N[r.arm],112,y,650,35,C.Ink,true);tx(s11,r.mean.toFixed(2).replace('.',','),820,y-7,210,48,r.arm===DATA.selected?C.Blue:C.Ink,true);tx(s11,String(r.min),1070,y,210,38,C.Ink);tx(s11,r.formal_pass+'/12',1310,y,230,38,C.Ink);tx(s11,String(r.critical),1570,y,230,38,r.critical?C.Coral:C.Green);});
tx(s11,'Выбран для W: '+N[DATA.selected],112,884,1690,36,C.Blue,true);
foot(s11,'U уже использованы · слепое клиентское сравнение · одна семья Google · флаги рецензента, не полный фактчек.');

await $fig.done(); return {slides:created.map(s=>({id:s.node.id,name:s.node.name,width:s.node.width,height:s.node.height}))};