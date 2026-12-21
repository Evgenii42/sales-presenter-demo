"""Compile source-linked chapters for the immutable videos used by the five copies."""
import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/video-chapters-courtyard-summary-2026-12-19';SRC=ROOT/'content/video-chapters.json'
inventory=json.loads((OUT/'inventory.json').read_bytes());paths={pathlib.Path(r['path']).stem[:8]:r['path']for r in inventory};catalog={};proof={}
def add(prefix,chapters,source):
 path=paths.get(prefix,prefix);catalog[path]=chapters;proof[path]=source
def read(path):return json.loads((ROOT/path).read_bytes())
def timed(shots,names):
 rows=[];t=0
 for s,name in zip(shots,names):rows.append([s.get('start',round(t*25))/25,name]);t+=s['seconds']
 return rows
manual={
 'e5a4c774':[[0,'Квартал'],[3,'В город'],[7,'Маршруты']],
 '4d03bd3b':[[0,'Выезд'],[4,'Основные дороги'],[9,'Перспективы']],
 '1f74d15d':[[0,'Остановки'],[4,'К метро'],[8,'Варианты поездок']],
 '8879f5c1':[[0,'Сегодня'],[5,'Пересадки'],[9,'Будущие станции']],
 '053841e6':[[0,'Школа'],[5,'Учебные пространства'],[14,'Расположение']],
 'f566f716':[[0,'Детский сад'],[5,'Здание'],[11,'Расположение']],
 '99b93861':[[0,'Квартал и станция'],[5,'Сеть метро'],[11,'Пересадка на БКЛ'],[15,'Пересадка на МЦК'],[19,'Привычные маршруты']]
}
for prefix,rows in manual.items():add(prefix,rows,'Reviewed native samples and existing route motion phases; originals retained. See outputs/video-chapters-courtyard-summary-2026-12-19/original-films-contact.jpg and metro motion-plan.json.')
for prefix,path,names in [
 ('82586fe9','content/meeting-2026-12-16/route-motion-v4/storyboard-life.json',['Город','Стадионы','Аэропорты','Вокзалы','Ваши маршруты']),
 ('75c0742d','content/meeting-2026-12-19/evgenii-routes/city-motion-plan.json',['Город','Стадионы','Аэропорты','Вокзалы','Другие вокзалы','Ваши маршруты'])]:
 data=read(path);shots=data['scenes'];rows=[];t=0
 for s,name in zip(shots,names):rows.append([s.get('start',t*25)/25,name]);t+=s.get('seconds',s.get('frames',0)/25)
 add(prefix,rows,path)
infra=read('content/meeting-2026-12-16/infrastructure-stories/story-plan.json')['films']
for f,prefix,names in zip(infra,['1468c3db','b883a266','3f18a487','f7d9ffb0','1a71ed79','3515be76'],[
 ['Лес','Двор','Вместе','Свой маршрут'],['Тренировка','Спорт у дома','Ледовая арена','Ваш ритм'],['Кофе','Магазины','Пауза','Рядом с домом'],['Планы на день','Покупки','Пункты выдачи','Домой'],['Обычный вечер','Аптека','Путь','Что проверить'],['Плановый прием','Поликлиника','Перед визитом','Маршрут']]):add(prefix,timed(f['scenes'],names),'content/meeting-2026-12-16/infrastructure-stories/story-plan.json#'+f['id'])
daily=read('content/meeting-2026-12-19/infrastructure-courtyard/story-plan.json')['films'][0];add('8e014a78',timed(daily['shots'],['Кино и покупки','Прогулка','Возвращение домой']),'content/meeting-2026-12-19/infrastructure-courtyard/story-plan.json#weekend')
for f,prefix,names in zip(read('content/meeting-2026-12-19/maria-courtyard-rebuild/story-plan.json')['films'],['9c7bda52','20428718','358e63ab','334b4924'],[
 ['Вместе во дворе','Детские открытия','Игра с мячом','Аллея','Зоополис','Вечерний путь'],['Разминка','Спокойная практика','Игра с близкими'],['Прогулка','Спокойная пауза','Беседка'],['С собакой','Площадка','Привычные дела']]):add(prefix,timed(f['shots'],names),'content/meeting-2026-12-19/maria-courtyard-rebuild/story-plan.json#'+f['id'])
for f,names in zip(read('content/meeting-2026-12-19/architecture-films/story-plan.json')['films'],[['Детали фасада','Вечерний облик','Вид из окна'],['Облик снаружи','Устройство','Ваша квартира'],['Вход','Общие зоны','Лифт']]):add('content/meeting-2026-12-19/architecture-films/'+f['id']+'-draft.webm',timed(f['shots'],names),'content/meeting-2026-12-19/architecture-films/story-plan.json#'+f['id'])
new_delivery=ROOT/'content/meeting-2026-12-19/sales-story-review/media.json'
if new_delivery.exists():
 for film in json.loads(new_delivery.read_bytes()):
  rows=film['chapters'];assert rows[0][0]==0 and all(0<=t<film['seconds']and len(title)<=50 for t,title in rows)
  assert all(a[0]<b[0]for a,b in zip(rows,rows[1:]));add(film['path'],rows,'content/meeting-2026-12-19/sales-story-review/media.json#'+film['id'])
for item in inventory:
 rows=catalog[item['path']];assert len(rows)>=2 and rows[0][0]==0 and all(0<=r[0]<item['seconds'] and len(r[1])<=50 for r in rows)
 assert all(a[0]<b[0]for a,b in zip(rows,rows[1:])),item
evgenii={i['src']for r in read('workspaces/evgeniiz/presentation-edits.json')['scenes'].values()for i in r.get('images',{}).values()if i['src'].endswith('.webm')}
other=set()
for workspace in read('workspace-registry.json')['workspaces']:
 if workspace['id']=='evgeniiz':continue
 other.update(i['src']for record in read(workspace['path'])['scenes'].values()for i in record.get('images',{}).values()if i['src'].endswith('.webm'))
SRC.write_text(json.dumps({'chapters':catalog,'sources':proof,'currentEvgeniiPaths':sorted(evgenii),'legacyOtherWorkspacesOnly':sorted(other-evgenii),'archivedPublishedPaths':sorted(p for p in catalog if p.startswith('media/editor/')and p not in evgenii|other)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'outputs/eco-bunino-hugo/static/video-chapters-data.js').write_text('// Compiled from content/video-chapters.json. Manager-only chapter labels.\nwindow.PresenterVideoChapterData='+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
print('Chapter coverage:',len(catalog),'catalogued sources;',len(evgenii),'current Evgenii films')
