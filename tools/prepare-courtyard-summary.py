"""Restore the meeting's stage-six summary in Evgenii's workspace only."""
import copy,datetime,importlib.util,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/video-chapters-courtyard-summary-2026-12-19'
s=importlib.util.spec_from_file_location('publication',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
assert not (OUT/'candidate.json').exists(),'Inspect the prepared candidate before repeating'
refs=m.refs();m.write(OUT/'refs-before.json',refs)
for sha in {refs['refs/heads/main'],refs[m.AUTHOR]}:m.git('fetch','origin',sha)
assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main']
before=json.loads(m.git('show',refs[m.AUTHOR]+':'+m.PATH));d=copy.deepcopy(before)
key=json.dumps(['eko-bunino','B06R','brand','',0,'media/brand/photo-e13e7d72e0b86d7933a0.webp'],ensure_ascii=False,separators=(',',':'));assert key not in d['scenes']
d['scenes'][key]={'fields':{
 'title':'У дома есть место для вашего отдыха',
 'intro':'Прогулка, движение и спокойная пауза складываются в привычный день. Теперь посмотрим, как устроен сам дом.',
 'context':'',
 'manager-cue':'Мы посмотрели места для отдыха у дома. Из них можно собрать свой привычный маршрут: выйти на прогулку, добавить движение или сделать спокойную паузу. Дальше посмотрим, как устроен сам дом и путь до квартиры.',
 'manager-cue-action':'Коротко свяжите итог с уже выбранными интересами. Не открывайте новый опрос и не повторяйте все ролики. Затем переходите к архитектуре и технологиям.',
 'manager-cue-action-display':'collapsed',
 'manager-cue-proof':'Во встрече 18 декабря, 01:06:04 и 01:06:47: короткие видео по выбранным направлениям, затем резюмирующий слайд. Итог не добавляет новых характеристик. Фото перголы с лавочками из исходного набора проекта.',
 },'objects':[],'images':{},'captions':[{'id':'summary-walk','text':'Выбрать свой маршрут'},{'id':'summary-pause','text':'Найти место для отдыха'},{'id':'summary-home','text':'Вернуться домой'}]}
assert 'B06R' in d['layout']['skipped-slides'];d['layout']['skipped-slides'].remove('B06R')
d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
m.write(OUT/'before.json',before);m.write(OUT/'candidate.json',d);m.write(OUT/'summary-plan.json',{'changedKey':key,'revision':d['revision'],'scope':['B06R'],'layoutChange':'Remove only B06R from skipped-slides','transcript':{'file':'Транскрипция Комната Евгения Зайцева-366BF60D-E749-5EC6-84DD-BA8E51B592C9.txt','at':['01:06:04','01:06:47']},'sevenVideos':'Evgenii only; source story remains linear for all active refs'})
m.write(ROOT/m.PATH,d);m.write(ROOT/m.PREFIX/m.PATH,d)
print('Prepared one summary; original films and graph preserved')
