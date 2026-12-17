"""One-time, revision-guarded assignment of the new film to the two route screens."""
import copy,datetime,hashlib,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3';OUT=ROOT/'outputs/route-film-v3-2026-12-18'
path=ROOT/'presentation-edits.json';doc=json.loads(path.read_text(encoding='utf-8'))
assert doc['revision']=='55304aba-1708-4269-b1d0-9bd5faa75007','Fresh publication detected; reconcile instead of overwriting'
assert not (OUT/'film-delta.json').exists(),'Do not repeat a frozen content update'
film=SRC/'route-photos-v3-final.webm';digest=hashlib.sha256(film.read_bytes()).hexdigest()
media='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'route-photo-film-v3:'+digest))+'.webm'
dest=ROOT/media
if dest.exists():assert hashlib.sha256(dest.read_bytes()).hexdigest()==digest
else:dest.write_bytes(film.read_bytes())
before=copy.deepcopy(doc);changed=[];prior={}
action='Общий ролик идет 44 секунды. 0:00 - город, МГУ, РУДН, Кремль, ВДНХ, Москва-Сити и галерея; 0:08 - шесть футбольных стадионов; 0:16 - четыре аэропорта; 0:27 и 0:33 - вокзалы; 0:40 - личный адрес. Карточки главы показаны одновременно. Найдите интересующее направление и при необходимости поставьте на паузу с панели менеджера; клиент не видит управление. Время на карточках только между станциями. Полный путь, ожидание и подходы проверяем отдельно от выбранного корпуса в привычный час выезда.'
proof='Время между станциями по nametro.info проверено 18.12.2026. Число не обозначает путь от квартиры. Старт 1 - Сокольническая линия, 16 - Троицкая. Там, где это удобнее, выбран путь с меньшим числом пересадок. Для Шереметьево показано метро до Белорусской, затем отдельно нужен Аэроэкспресс; для Домодедово - до Павелецкой и Аэроэкспресс; для Жуковского - до Комсомольской, затем поезд до Отдыха и маршрутка 2А. Внуково - до станции у терминала А. Конкретный терминал, вокзал, вход, расписание и запас до рейса/поезда сверяем по билету. Изображения зданий иллюстративные, сняты в разные годы. Все источники, авторы, лицензии и ограничения: content/meeting-2026-12-16/route-film-v3/photo-credits.html и route-facts.json.'
for key,record in doc['scenes'].items():
 if not key.startswith('['):continue
 ident=json.loads(key)
 if ident[1] not in ['T01.2','T02.6'] or ident[2]!='brand':continue
 prior[key]=copy.deepcopy(record);changed.append(key)
 fields=record.setdefault('fields',{})
 fields['manager-cue-action']=action if ident[1]=='T01.2' else 'Если общий ролик уже смотрели в общественной ветке, повторять не нужно. Сразу переходите к выбранному стадиону или личному адресу, не запуская общую часть заново. Для нового примера на стадионах перемотайте к 0:08, аэропорты - 0:16, вокзалы - 0:27. '+action
 fields['manager-cue-proof']=proof
 fields['manager-archive-route-film-v2']='Предыдущие поля и ссылка на 60-секундный ролик сохранены в outputs/route-film-v3-2026-12-18/film-before-records.json.'
 assert all(len(v)<=1200 for v in fields.values() if isinstance(v,str))
 record['images']['hero']=dict(src=media,fit='contain',kind='video',muted=True,loop=False)
assert len(changed)==2,changed
assert doc['layout']==before['layout']
assert all(v==doc['scenes'][k] for k,v in before['scenes'].items() if k not in changed)
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(OUT/'film-before-records.json').write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
delta=dict(revision=doc['revision'],changedKeys=changed,media={x:dict(src=media,duration=44) for x in ['T01.2','T02.6']},sha256=digest)
(OUT/'film-delta.json').write_text(json.dumps(delta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(delta))
