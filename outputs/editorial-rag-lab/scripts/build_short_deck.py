"""Five-slide executive deck, common editable layout for Figma and PDF backup."""
import json
from n8n_editorial import LAB,save

ROOT=LAB/'iterations/grammar-flow-2026-11-18/short-deck'
COLORS={'Ink':'#102C4E','White':'#FFFFFF','Blue':'#007BFB','Green':'#0B8D74','Paper':'#F3F7FB','Coral':'#ED735B','Pale':'#DCEAFF','Muted':'#657991'}
DETAILS='https://www.figma.com/slides/uGnkwl34FTYyOY29dHPHaF'

def text(s,x,y,w,size=36,color='Ink',bold=False,link=None):
    return {'type':'text','text':s,'x':x,'y':y,'w':w,'size':size,'color':color,'bold':bold,**({'link':link} if link else {})}
def rect(x,y,w,h,color,radius=0):return {'type':'rect','x':x,'y':y,'w':w,'h':h,'color':color,'radius':radius}
def slide(n,title,bg,foot):
    dark=bg in ['Blue','Ink'];color='White' if dark else 'Blue'
    return {'n':n,'title':title,'bg':bg,'layers':[
      text('САМОЛЕТ  /  РУССКИЙ МАРКЕТИНГ',112,58,1500,23,color,True),
      text(f'{n:02d} / 05',1650,1000,160,22,'White' if dark else 'Muted'),
      text(foot,112,1000,1460,21,'White' if dark else 'Muted')]}

def layout_v1():
    s=slide(1,'Общий процесс, разные модели','Blue','18 ноября 2026 · Пилотные сравнения, а не замер роста продаж.')
    s['layers'] += [text('Общий процесс.\nСвой подход\nдля каждой модели.',112,212,1100,96,'White',True),
      text('Что работает и что пока\nне стоит переносить в продажи',118,664,1020,37,'White'),
      text('GEMINI',1240,242,560,27,'Pale',True),text('+5,00',1228,292,580,112,'White',True),
      text('балла в новом тесте',1240,438,560,31,'White'),
      text('T-LITE',1240,610,560,27,'Pale',True),text('-14,75',1228,660,580,112,'White',True),
      text('балла с тем же приемом',1240,806,560,31,'White')]
    s2=slide(2,'Что помогло Gemini','Paper','Один Gemini оценивает тексты Gemini. Независимые 90+ пока не подтверждены.')
    s2['layers'] += [text('Что дало лучший результат\nу Gemini',112,160,1700,78,'Ink',True)]
    for label,value,y,color in [('Текущий способ',89.88,440,'Muted'),('Значения + пример',94.88,646,'Blue')]:
        s2['layers'] += [text(label,112,y,900,33,'Ink',True),rect(112,y+66,900,66,'Pale',12),
          rect(112,y+66,900*value/100,66,color,12),text(f'{value:.2f}'.replace('.',','),1054,y+42,280,70,color,True)]
    s2['layers'] += [text('Какой пакет проверили',1390,440,420,26,'Muted',True),
      text('Числа закреплены,\nграмматика свободна',1390,510,420,32,'Ink',True),
      text('Один пример\nпод формат текста',1390,650,420,32,'Ink',True),
      text('Задача клиента\nи следующий шаг',1390,790,420,32,'Ink',True),
      text('8 новых заданий. Минимум нового варианта: 92.',112,870,1200,31,'Ink',True),
      text('Вклад каждого приема отдельно не доказан.',112,926,1200,27,'Muted')]
    s3=slide(3,'Что не сработало','Ink','Отдельные опыты: первый RAG-пилот и 4 случая T-lite. Пары баллов между собой не сравниваем.')
    s3['layers'] += [text('Что не помогло',112,160,1700,86,'White',True),
      rect(954,382,2,470,'Muted'),text('ПРИМЕРЫ ИЗ БАЗЫ',112,382,780,28,'Pale',True),
      text('Больше контекста\nне помогло',112,456,780,53,'White',True),
      text('82,12 → 79,79',112,620,790,67,'Coral',True),
      text('Добавление извлеченных примеров\nсамо по себе не улучшило текст.\nЭто результат нашего первого RAG-пилота.',112,770,780,30,'White'),
      text('ПЕРЕНОС ПРИЕМА НА T-LITE',1030,382,780,28,'Pale',True),
      text('Тот же пакет дал\nхудший результат',1030,456,780,53,'White',True),
      text('73,75 → 59,00',1030,620,790,67,'Coral',True),
      text('Сохранили модель и настройки.\nВ новом варианте появились\nдва критических флага из четырех.',1030,770,780,30,'White')]
    s4=slide(4,'Балл не заменяет фактчек','Paper','U02: исходный текст исправлен. Высокий балл не переносится на исправленную версию.')
    s4['layers'] += [text('Высокий балл\nне гарантирует точность',112,160,1700,80,'Ink',True),
      text('94',108,420,620,186,'Blue',True),
      text('балла получил текст,\nв котором пришлось\nисправить факт.',122,664,610,35,'Ink'),
      text('В источнике',820,430,980,27,'Muted',True),
      text('2 комнаты и отдельная кухня',820,490,980,44,'Ink',True),
      text('В тексте модели',820,620,980,27,'Muted',True),
      text('Две раздельные комнаты',820,680,980,50,'Coral',True),
      text('Изолированность не была подтверждена.',820,762,980,29,'Muted'),
      rect(820,844,980,1,'Pale'),
      text('Фактчек тоже может пропустить допущение.\nНужен отдельный редакторский проход.',820,876,980,31,'Ink')]
    s5=slide(5,'Что берем в работу','Ink','Кандидат для пилота. Цель независимых 90+ остается открытой.')
    s5['layers'] += [text('Что берем в работу',112,160,1700,86,'White',True)]
    steps=['Задача\nклиента','Проверенные\nфакты','Черновик\nпод модель','Фактчек\nи редактура','Проверка\nпродажами']
    for i,step in enumerate(steps):
        x=112+i*346;s5['layers'] += [rect(x,422,304,150,'Blue' if i==2 else 'Pale',16),
          text(step,x+24,466,264,29,'White' if i==2 else 'Ink',True)]
        if i<4:s5['layers'] += [rect(x+304,494,42,4,'Blue')]
    s5['layers'] += [text('Тестируем способ отдельно для каждой модели.',112,690,1690,39,'White',True),
      text('Перед показом клиенту - редактура и живой проход встречи.',112,780,1690,36,'White'),
      text('Подробные результаты и источники',112,918,1690,27,'Pale',False,DETAILS)]
    return [s,s2,s3,s4,s5]

def layout():
    """V2 retains five slides, expands the method and adds the RF-model plan."""
    slides=layout_v1();s2=slides[1]
    s2['layers']=[l for l in s2['layers'] if not(l['type']=='text' and l['x']==1390)]
    s2['layers'] += [text('Что берем за основу',1390,420,420,26,'Muted',True)]
    for y,t in [(500,'1. Задача клиента:\nроль и следующий шаг.'),(620,'2. Своя форма\nпод каждый канал.'),(740,'3. Точные числа,\nсвободная грамматика.'),(860,'4. Один пример\nпод задачу текста.')]:
        s2['layers'].append(text(t,1390,y,420,30,'Ink',True))
    slides[2]['layers'].append(text('Высокий балл и правильный JSON не гарантируют факты.',112,930,1690,28,'Pale'))
    s4=slide(4,'Следующие кандидаты: Алиса и GigaChat','Paper','Алиса и облачный GigaChat - следующие кандидаты, пока без результатов в нашем тесте.')
    s4['layers'] += [text('Следующий тест:\nАлиса и GigaChat',112,160,1700,80,'Ink',True)]
    profiles=[
      (112,'КОНТРОЛЬ','Gemini','Сохраненный лучший\nпрофиль. Сравниваем\nс текущим вариантом.','Уже работает через n8n',None),
      (690,'КАНДИДАТ 1','Алиса AI','Сначала Flash.\nПри необходимости -\nосновная LLM.','Подключить Yandex\nAI Studio','https://aistudio.yandex.ru/ru/docs/ai-studio/api-ref/authentication'),
      (1268,'КАНДИДАТ 2','GigaChat','Облачная модель.\nВерсию выбираем\nиз каталога аккаунта.','Подключить Cloud.ru\nFoundation Models','https://cloud.ru/docs/foundation-models/ug/topics/api-ref__authentication')]
    for x,tag,name,body,status,url in profiles:
        s4['layers'] += [rect(x,382,520,4,'Blue'),text(tag,x,420,520,26,'Blue',True),
          text(name,x,478,520,49,'Ink',True),text(body,x,580,520,32,'Ink'),
          text(status,x,792,520,27,'Green' if not url else 'Blue',False,url)]
    s4['layers'].append(text('Сравним русский текст, факты, стоимость и трудоемкость правок.',112,920,1690,30,'Ink',True))
    s5=slide(5,'План следующего цикла','Ink','План после подключения API. Качественный пилот не доказывает рост конверсии.')
    s5['layers'] += [text('План следующего цикла',112,160,1700,80,'White',True)]
    steps=[
      ('Эталонные тексты','12 примеров. Бренд и методолог\nфиксируют, что считать хорошим текстом.'),
      ('Одинаковый тест','Gemini, Алиса и GigaChat: один набор,\nдва режима подготовки, повторные генерации.'),
      ('Независимая проверка','Новые задания, два рецензента,\nфактчек и оценка трудоемкости правок.'),
      ('Пилот с продажами','5-6 менеджеров с других ЖК или новичков.\nВыбираем профиль для показа клиенту.')]
    for i,(title,body) in enumerate(steps):
        y=380+i*142;s5['layers'] += [text(f'{i+1:02d}',112,y+6,95,28,'Pale',True),
          text(title,230,y,500,36,'White',True),text(body,810,y,990,31,'White')]
    s5['layers'].append(text('Критерии: качество / факты / стоимость / время правок.',112,940,1690,27,'Pale'))
    return [slides[0],s2,slides[2],s4,s5]

PREAMBLE=r'''
const names=['Ink','White','Blue','Green','Paper','Coral','Pale','Muted'];
const colors=__COLORS__;
const vars=await figma.variables.getLocalVariablesAsync();
function rgb(h){return {r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255};}
for(let i=0;i<vars.length;i++){vars[i].name=names[i];vars[i].setValueForMode(Object.keys(vars[i].valuesByMode)[0],{...rgb(colors[names[i]]),a:1});}
await Promise.all(['Regular','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
const styles=await figma.getLocalTextStylesAsync();for(const st of styles)st.fontName={family:'Golos Text',style:['Title','Header'].includes(st.name)?'Bold':'Regular'};
const C=Object.fromEntries(names.map((n,i)=>[n,$fig.getVar(vars[i].id)]));const made=[];
for(const data of DATA){
 const s=$fig.slide({name:data.title,fills:[{type:'SOLID',color:C[data.bg]}]});
 for(const l of data.layers){let n;if(l.type==='text')n=$fig.text({name:l.text.slice(0,60),characters:l.text,width:l.w,fontName:{family:'Golos Text',style:l.bold?'Bold':'Regular'},fontSize:l.size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:[{type:'SOLID',color:C[l.color]}],...(l.link?{hyperlink:{type:'URL',value:l.link}}:{})});
 else n=$fig.rectangle({name:'Chart or process graphic',width:l.w,height:l.h,cornerRadius:l.radius||0,fills:[{type:'SOLID',color:C[l.color]}]});
 s.append(n);n.set({x:l.x,y:l.y});}
 made.push(s);
}
await $fig.done();return {slides:made.map(s=>({id:s.node.id,name:s.node.name}))};
'''

def main():
    ROOT.mkdir(parents=True,exist_ok=True);slides=layout()
    save(ROOT/'layout.json',{'width':1920,'height':1080,'font':'Golos Text','colors':COLORS,'slides':slides,
      'plan':'Five distinct layouts: blue verdict with deltas, light evidence chart, dark negative comparisons, light factual example, dark action flow. No extra cover or appendix.',
      'sources':'Original U/W/V1 and matched T-lite experiments in sibling folders; each comparison is kept within its own cohort.'})
    for i,part in enumerate([slides[:3],slides[3:]]):
        code='const DATA='+json.dumps(part,ensure_ascii=False)+';\n'+PREAMBLE.replace('__COLORS__',json.dumps(COLORS))
        (ROOT/f'build-{i+1}.js').write_text(code,encoding='utf8')
    # Update existing slide nodes in place; never add duplicate slides.
    payload=[{'id':id,'data':data} for id,data in zip(['2:15','2:34','3:4','3:18'],slides[1:])]
    patch='const UPDATES='+json.dumps(payload,ensure_ascii=False)+';\n'+r'''
const vars=await figma.variables.getLocalVariablesAsync();const C=Object.fromEntries(vars.map(v=>[v.name,$fig.getVar(v.id)]));
await Promise.all(['Regular','Bold'].map(style=>figma.loadFontAsync({family:'Golos Text',style})));
for(const {id,data} of UPDATES){
 const s=await figma.getNodeByIdAsync(id),p=$fig.get(id);
 const footer=s.children.find(n=>n.type==='TEXT'&&n.y===1000&&n.x===112);
 if(footer)$fig.get(footer.id).set({characters:data.layers[2].text});
 let content;
 if(id==='2:34')content=data.layers.filter(l=>l.y===930);
 else {
  const minY=id==='2:15'?390:160;
  for(const n of s.children)if(n.y>=minY&&n.y<990)$fig.get(n.id).remove();
  content=data.layers.filter(l=>l.y>=minY&&l.y<990);
 }
 for(const l of content){let n;
  if(l.type==='text')n=$fig.text({name:l.text.slice(0,60),characters:l.text,width:l.w,fontName:{family:'Golos Text',style:l.bold?'Bold':'Regular'},fontSize:l.size,lineHeight:{unit:'PERCENT',value:118},textAutoResize:'HEIGHT',fills:[{type:'SOLID',color:C[l.color]}],...(l.link?{hyperlink:{type:'URL',value:l.link}}:{})});
  else n=$fig.rectangle({name:'Chart or process graphic',width:l.w,height:l.h,cornerRadius:l.radius||0,fills:[{type:'SOLID',color:C[l.color]}]});
  p.append(n);n.set({x:l.x,y:l.y});
 }
}
await $fig.done();return {updated:UPDATES.map(u=>u.id),slideCount:figma.getSlideGrid().flat().length};
'''
    (ROOT/'update-v2.js').write_text(patch,encoding='utf8')
    print('Five-slide plan and native build scripts prepared')

if __name__=='__main__':main()
