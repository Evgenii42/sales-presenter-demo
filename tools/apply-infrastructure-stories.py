"""Guarded six-film content release. Does not touch supplied films or author documents."""
import copy,datetime,hashlib,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/infrastructure-films-2026-12-18';SRC=ROOT/'content/meeting-2026-12-16/infrastructure-stories'
p=ROOT/'presentation-edits.json';raw=p.read_bytes();doc=json.loads(raw);before=copy.deepcopy(doc)
proposal=json.loads((OUT/'six-target-after-records-proposal.json').read_text(encoding='utf-8'));plan=json.loads((SRC/'story-plan.json').read_text(encoding='utf-8'))
assert not (OUT/'applied-stories.json').exists(),'Reconcile an existing receipt instead of repeating application'
assert doc['revision']==proposal['baseRevision'] and hashlib.sha256(raw).hexdigest()==proposal['beforeDocumentSha256'],'Reconcile newer published/manual edits first'
copyById={
 'E02.1':'«Закончить работу, выйти на прогулку и вернуться домой к своему вечеру. В Эко Бунино можно выбирать свой темп: лес у границы квартала, прогулка во дворе или разговор под перголой. С чего вам хотелось бы начинать прогулку?»\n\nПокажите подходящий 18-секундный сюжет. Используйте уже известную потребность, затем сравните расположение корпусов и выходы к важным клиенту местам. Время пути считайте от выбранного корпуса, а не для квартала в целом.',
 'E02.3':'«Тренировка после работы, короткое занятие во дворе или встреча с друзьями на коньках. Что вам ближе в обычную неделю?»\n\nПокажите 20-секундный ролик и перенесите выбранное занятие в подбор корпуса. XFIT Point Эко Бунино указан на официальном сайте по адресу: проспект Куприна, 38к1, помещение 8Н. На Самолет Арене есть массовое катание и прокат; подходящий сеанс и условия проверяются отдельно. Фитнес-кадр показывает пример занятия, а не подтвержденный интерьер конкретной студии.',
 'E03.1':'«Выйти за кофе перед первым созвоном, купить нужное между делами, на обеде пройтись по бульвару. Что из этого вы хотели бы сохранить в своем обычном дне?»\n\nПокажите 18-секундный сюжет. Слева в начале реальные первые этажи, справа жизненная иллюстрация. В базе подтверждены работающие супермаркеты, кафе и пекарни на первых этажах. Общую площадь коммерции и число точек источник не дает. Свяжите ответ с выбором корпуса и квартиры; нужный адрес и путь от дома проверьте под запрос клиента.',
 'E03.2':'«В выходной можно выбраться за покупками, а небольшой заказ забрать по пути домой. Что для вас привычнее: поездка в торговый центр или заказы рядом с домом?»\n\nПокажите 18-секундный сюжет и сравните маршруты до выбранных магазинов от разных корпусов. Официальная страница СТОКМАНН подтверждает отделы одежды и товаров для дома в МЕГЕ Теплый Стан. Общая фотография шопинга иллюстративная. ПВЗ на первых этажах подтверждены базой и авторским фото. Кинотеатр в МЕГЕ, конкретные кафе, одинаковую близость и минуты всем квартирам не обещайте без отдельного подтверждения.'}
queries={'E02.1':'Эко Бунино лес экотропа проспект Куприна','E02.3':'XFIT Point Эко Бунино проспект Куприна 38 корпус 1','E03.1':'Эко Бунино кафе пекарни супермаркеты','E03.2':'МЕГА Теплый Стан','E04.1':'Горздрав проспект Куприна 34/2 Москва','E04.2':'Поликлиника Троицкая филиал 2 Фитаревская 27с1 Москва'}
byTarget={f['targetScene']:f for f in plan['films']};media={};changed=[]
for row in proposal['records']:
 ident=row['id'];key=row['key'];assert doc['scenes'][key]==row['before'],'Current author content changed: '+ident
 f=byTarget[ident];report=json.loads((OUT/'six-film-decodes'/(f['id']+'.json')).read_text(encoding='utf-8'))['webm'];src=ROOT/report['src']
 assert report['frames']==f['frames'] and report['duration']==f['durationSeconds'] and hashlib.sha256(src.read_bytes()).hexdigest()==report['sha256']
 dest='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'six-infrastructure-stories:'+report['sha256']))+'.webm';target=ROOT/dest;assert not target.exists();target.write_bytes(src.read_bytes())
 after=copy.deepcopy(row['after']);after['images']['hero']['src']=dest;after['fields']['title']=f['title'];after['fields']['manager-map-query']=queries[ident]
 after['fields']['manager-cue']=''
 if ident in copyById:after['fields']['manager-cue-action']=copyById[ident]
 assert 'PARENT_REPLACE' not in json.dumps(after,ensure_ascii=False)
 assert all(len(v)<=1200 for v in after['fields'].values() if isinstance(v,str))
 doc['scenes'][key]=after;changed.append(key);media[ident]={'film':f['id'],'src':dest,'duration':report['duration'],'sha256':report['sha256']}
skip=proposal['appliedReceiptShape']['skippedAdded'];assert len(skip)==17 and len(set(skip))==17
doc['layout']['skipped-slides']=list(dict.fromkeys([*doc['layout']['skipped-slides'],*skip]))
assert all(doc['scenes'][k]==v for k,v in before['scenes'].items() if k not in changed)
assert all(doc['layout'][k]==v for k,v in before['layout'].items() if k!='skipped-slides')
(OUT/'before-story-apply.json').write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
delta={'revision':doc['revision'],'changedKeys':changed,'media':media,'skippedAdded':skip};(OUT/'applied-stories.json').write_text(json.dumps(delta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(delta),flush=True)
