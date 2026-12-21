"""Create the faster photo storyboard and an auditable source/credit ledger."""
import html,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3'
OUT=ROOT/'outputs/route-film-v3-2026-12-18'
old=json.loads((SRC.parent/'route-additions/route-facts.json').read_text(encoding='utf-8'))
extra=json.loads((OUT/'new-route-estimates.json').read_text(encoding='utf-8'))
def card(id,name,station,minutes,line,transfers,note='',target=None):
 return dict(id=id,name=name,station=station,minutes=minutes,line=line,transfers=transfers,note=note,
             source='https://nametro.info/moscow/novomoskovskaya-'+str(line)+'-to-'+(target or station))
city=[
 card('mgu','МГУ','Университет',30,1,0,'Далее пешком к корпусу','universitet'),
 card('rudn','РУДН','Университет Дружбы Народов',14,16,0,'Далее пешком к корпусу','universitet-druzhby-narodov'),
 card('kremlin','Кремль','Библиотека им. Ленина',45,1,0,'Далее пешком к входу','biblioteka-imeni-lenina'),
 card('vdnh','ВДНХ','ВДНХ',52,16,1,'Далее пешком к павильону','vdnkh'),
 card('city','Москва-Сити','Деловой центр',46,16,2,'Далее пешком к башне','delovoy-tsentr-8'),
 card('gallery','Третьяковская галерея','Третьяковская',37,16,1,'Основное здание в Лаврушинском','tretyakovskaya')]
stadiums=[
 card('luzhniki','Лужники','Воробьевы горы',33,1,0,'Далее пешком к сектору','vorobyovy-gory'),
 card('spartak','Лукойл Арена','Спартак',54,16,2,'Далее 3-5 мин пешком','spartak'),
 card('dynamo','ВТБ Арена','Петровский парк',46,16,1,'Далее пешком к сектору','petrovskiy-park'),
 card('cska','ВЭБ Арена','ЦСКА',44,16,1,'Далее пешком к сектору','cska'),
 card('lokomotiv','РЖД Арена','Черкизовская',66,1,0,'Далее пешком к сектору','cherkizovskaya'),
 card('torpedo','Торпедо','Автозаводская, МЦК',39,16,1,'Далее около 15 мин пешком','avtozavodskaya-14')]
airports=[
 card('vnukovo','Внуково','Аэропорт Внуково',55,16,2,'Метро приходит к терминалу А','aeroport-vnukovo'),
 card('sheremetyevo','Шереметьево','Белорусская',55,1,1,'Затем Аэроэкспресс; сверим терминал','belorusskaya-5'),
 card('domodedovo','Домодедово','Павелецкая',52,1,1,'Затем Аэроэкспресс до аэропорта','paveletskaya-5'),
 card('zhukovsky','Жуковский','Комсомольская',55,1,0,'Затем поезд до Отдыха и маршрутка 2А','komsomolskaya-1')]
stations=[
 card('leningradsky','Ленинградский','Комсомольская',55,1,0,target='komsomolskaya-1'),
 card('yaroslavsky','Ярославский','Комсомольская',55,1,0,target='komsomolskaya-1'),
 card('kazansky','Казанский','Комсомольская',55,1,0,target='komsomolskaya-1'),
 card('kievsky','Киевский','Киевская',49,1,1,target='kievskaya-5'),
 card('belorussky','Белорусский','Белорусская',55,1,1,target='belorusskaya-5'),
 card('paveletsky','Павелецкий','Павелецкая',52,1,1,target='paveletskaya-5'),
 card('kursky','Курский','Курская',57,1,1,target='kurskaya-5'),
 card('rizhsky','Рижский','Рижская',48,16,1,target='rizhskaya'),
 card('savyolovsky','Савеловский','Савеловская',50,16,1,target='savyolovskaya-11'),
 card('vostochny','Восточный','Черкизовская',66,1,0,target='cherkizovskaya')]
scenes=[
 dict(id='city',seconds=8,title='В город - по вашим планам',subtitle='Учеба, работа, прогулка или выставка: выберем то, что интересно вам.',cards=city),
 dict(id='stadiums',sourceVariant='r3',seconds=8,title='На матч - за своей командой',subtitle='Шесть крупных футбольных арен Москвы. В день матча заложим время на вход.',cards=stadiums),
 dict(id='airports',seconds=11,title='В аэропорт - с запасом на свой рейс',subtitle='На карточке только участок на метро. Дальнейший транспорт и ожидание считаем отдельно.',cards=airports),
 dict(id='stations-a',seconds=6,chapter=4,page='1/2',title='К поезду - через свой вокзал',subtitle='Время до метро рядом. Вокзал, вход и запас на посадку сверяем по билету.',cards=stations[:5]),
 dict(id='stations-b',seconds=7,chapter=4,page='2/2',title='К поезду - через свой вокзал',subtitle='Время до метро рядом. Вокзал, вход и запас на посадку сверяем по билету.',cards=stations[5:]),
 dict(id='personal',seconds=4,title='А ваша обычная поездка?',subtitle='Работа, учеба, близкие или любимое место - проверим дорогу до нужного адреса.',cards=[])]
for i,scene in enumerate(scenes):scene.setdefault('chapter',min(i+1,5))
story=dict(version=3,sourceVariant='r2',width=1536,height=746,fps=25,durationSeconds=sum(x['seconds'] for x in scenes),
 start='От метро Новомосковская: 1 - красная линия, 16 - Троицкая линия',
 scope='Примерное время между станциями по расчету nametro.info на 18.12.2026. Подходы, ожидание и путь от метро до места отдельно. Это не время от квартиры.',
 license='CC BY-SA 4.0 for this new illustrated film and its newly authored graphics only. The rest of the prototype and existing films are not relicensed.',
 scenes=scenes)
facts=dict(oldFacts=old,newCalculatorEvidence=extra,selection='Examples favor fewer transfers. For Komsomolskaya use 55/0 rather than 52/3; Belorusskaya 55/1 rather than 51/3; Paveletskaya 52/1 rather than 44/3; Kievskaya 49/1 rather than 45/3; Kurskaya 57/1 rather than 49/3.',
 airportSources=[{'url':'https://aeroexpress.ru/ru/aero/route/sheremetyevo','note':'Separate onward Aeroexpress leg; terminal-specific. No whole-trip total inferred.'},{'url':'https://www.dme.aero/transport/aeroexpress/','note':'Separate onward Aeroexpress leg from Paveletsky.'},{'url':'https://zia.aero/transport/public-transport/','note':'Kazan direction train to Otdykh then shuttle 2A; no whole-trip total inferred.'}],
 caveats=['Photographs are illustrative, taken in different years; not a current-condition inspection.','Rizhsky is shown as a landmark/transport node; train departures and access require verification from the ticket and operator.','All venue walks except the two sourced stadium walks are deliberately unquantified.','Do not sum the two Novomoskovskaya lines or imply a direct service where transfers are shown.'])
for name,data in [('storyboard.json',story),('route-facts.json',facts)]:
 (SRC/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
photos=json.loads((SRC/'photo-manifest.json').read_text(encoding='utf-8'))
rows=[]
for p in photos:
 e=lambda x:html.escape(str(x),quote=True)
 rows.append('<tr><td>'+e(p['id'])+'</td><td><a href="'+e(p['page'])+'">'+e(p['commonsFile'])+'</a></td><td>'+e(p['author'])+'</td><td><a href="'+e(p['licenseUrl'])+'">'+e(p['license'])+'</a></td></tr>')
page='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Фотографии и источники ролика</title><style>body{font:16px/1.5 system-ui;max-width:1100px;margin:40px auto;padding:20px;color:#172e58}td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}a{color:#007bfc}table{width:100%;border-collapse:collapse}</style><h1>Маршруты: фотографии и источники</h1><p>Новый иллюстрированный ролик, 18 декабря 2026. Фотографии обрезаны, уменьшены и плавно масштабированы. Это иллюстрации зданий и мест разных лет.</p><p>Новый ролик и авторская графика распространяются по <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Это не меняет лицензии исходных фотографий, других видео или остального прототипа.</p><p>Время на карточках: расчет <a href="https://nametro.info/">nametro.info</a> между станциями, проверено 18.12.2026. Подходы, ожидание и путь от метро отдельно. Точный маршрут сверяется по адресу и времени выезда.</p><table><tr><th>Объект</th><th>Файл и источник</th><th>Автор</th><th>Лицензия</th></tr>'+''.join(rows)+'</table><p><a href="route-facts.json">Проверки времени и источники аэропортов</a> · <a href="photo-manifest.json">Полные метаданные фотографий</a> · <a href="storyboard.json">Сценарий</a></p></html>'
(SRC/'photo-credits.html').write_text(page,encoding='utf-8')
print('Prepared',story['durationSeconds'],'seconds,',len(photos),'photographs')
