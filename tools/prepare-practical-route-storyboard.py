"""Turn the first diagram draft into one interest-inclusive passenger film."""
import copy,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-additions'
OUT=ROOT/'outputs/route-video-production-2026-12-18'
p=SRC/'storyboard.json';story=json.loads(p.read_text(encoding='utf-8'))
assert len(story['clips'])==3,'Do not repeat migration'
(OUT/'storyboard-before-practical-feedback.json').write_text(json.dumps(story,ensure_ascii=False,indent=2),encoding='utf-8')
city,future,_=story['clips']
city['scene']='general-part';city['credit']='От «Новомосковской», линия 1. Ориентиры nametro.info; без подхода от дома и к зданию. Схема связей'
city['labels'][0]['text']=['Новомосковская','Линия 1 • старт']
for idx,minutes in [(1,30),(2,33),(3,45)]:
    city['labels'][idx]['text']=['Университет' if idx==1 else 'Воробьевы горы' if idx==2 else 'Библиотека им. Ленина',f'≈ {minutes} мин в метро','Без пересадок']
city['labels'][3]['at']=[1130,407]
city['labels'][-1]['text']=['Для работы, учебы и встреч','Выберите направление под свои планы']
for lab in city['labels']:
    if lab['text'][0]=='В «Лужники»':lab['text']=['На прогулку и в «Лужники»','Выход выбираем под цель поездки'];lab['at']=[800,194]
story['sources'].update({
 'route-calculator':'https://nametro.info/moscow',
 'spartak':'https://spartak.com/stadium/howToGet',
 'cska':'https://pfc-cska.com/ru/stadium/about/',
 'dynamo':'https://fcdynamo.ru/club/howtoget/',
 'torpedo':'https://tickets.torpedo.ru/get-to-stadium/',
 'rzd':'https://rzdarena.ru/upload/iblock/23b/abhjldwwru3hsnymn4kuzecgr71xqvb6.pdf',
 'luzhniki-site':'https://www.luzhniki.ru/contacts/'})
sports={'id':'04-stadiums','scene':'general-part','seconds':18,'question':'Как добраться на матч на свой стадион?','credit':'Время между станциями, не от дома до стадиона. Ориентиры nametro.info; подход и вход проверяем по билету','routes':[],'labels':[
 {'at':[62,55],'text':['От «Новомосковской» • для каждого стадиона свой маршрут'],'start':0,'color':'#172E58','source':'route-calculator'}]}
stadiums=[
 ('Лужники',33,'без пересадок','Воробьевы горы','Старт: линия 1','Далее пешком к своей арене','luzhniki-site'),
 ('Лукойл Арена',54,'2 пересадки','Спартак','Старт: линия 16','Еще 3–5 мин пешком до арены','spartak'),
 ('ВТБ Арена',46,'1 пересадка','Петровский парк','Старт: линия 16','Вход выбираем по билету','dynamo'),
 ('ВЭБ Арена',44,'1 пересадка','ЦСКА','Старт: линия 16','Далее по пешеходной зоне','cska'),
 ('РЖД Арена',66,'без пересадок','Черкизовская','Старт: линия 1','Можно ехать по одной линии','rzd'),
 ('Торпедо',39,'1 пересадка','Автозаводская • МЦК','Старт: линия 16','Еще 15 мин пешком • выход 2','torpedo')]
for i,(name,minutes,changes,station,origin,foot,source) in enumerate(stadiums):
    sports['labels'].append({'at':[[62,548,1034][i%3],[155,400][i//3]],'text':[name,f'≈ {minutes} мин • {changes}',station,origin,foot],'start':0.5+i*2.0,'source':source})
other={'id':'05-interests','scene':'general-part','seconds':16,'question':'Какие еще поездки важны именно вам?','credit':'Ориентиры nametro.info между станциями. Добавьте подходы, ожидание и необходимый запас времени','routes':[],'labels':[
 {'at':[62,55],'text':['Другие интересы - другие направления'],'start':0,'color':'#172E58','source':'meeting'},
 {'at':[62,220],'text':['На учебу в РУДН','≈ 14 мин • без пересадок','От «Новомосковской», линия 16','До «Университета дружбы народов»','Подход к корпусу считаем отдельно'],'start':0.5,'source':'route-calculator'},
 {'at':[548,220],'text':['В музей или на встречу','≈ 37 мин • 1 пересадка','От «Новомосковской», линия 16','До «Третьяковской»','Далее к нужному адресу'],'start':3.5,'source':'route-calculator'},
 {'at':[1034,220],'text':['К рейсу во Внуково','≈ 55 мин • 2 пересадки','От «Новомосковской», линия 16','До «Аэропорта Внуково»','Запас до рейса не включен'],'start':6.5,'source':'route-calculator'},
 {'at':[62,521],'text':['На работу или к близким','Ваш адрес, удобное время и подходящий способ поездки'],'start':10.0,'color':'#007BFC','source':'meeting'},
 {'at':[62,634],'text':['Сравним не только минуты, но и пересадки, подходы, поездку с детьми или багажом'],'start':11.0,'source':'meeting'}]}
story['clips']=[city,future,sports,other]
story['mainSequence']=['01-city','04-stadiums','05-interests']
story['mainOutput']='04-general-routes'
story['mainScenes']=['T01.2','T02.6']
story['mainSeconds']=48
p.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('One general film: city 14 s, six stadiums 18 s, other interests 16 s. Future scheme separate.')
