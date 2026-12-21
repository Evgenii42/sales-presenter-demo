"""Prepare/review/apply stage-five speech and collapsed client-description fields only."""
import argparse,copy,datetime,hashlib,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/stage-five-cue-hierarchy-2026-12-18';OUT.mkdir(exist_ok=True)
def load(p):return json.loads((ROOT/p).read_bytes())
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def digest(b):return hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()
def clean(v):return v.replace('ё','е').replace('Ё','Е').replace('—','-').replace('–','-').strip()
parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['prepare','apply']);args=parser.parse_args()
path=ROOT/'presentation-edits.json';raw=path.read_bytes();doc=json.loads(raw)
if args.phase=='prepare':
    assert not (OUT/'proposal.json').exists(),'Review existing proposal instead of overwriting'
    archives={name:load(p) for name,p in {'children':'outputs/stage-five-transcript-2026-12-18/before.json','films':'outputs/infrastructure-films-2026-12-18/before-story-apply.json','completion':'outputs/infrastructure-films-2026-12-18/before-completion-apply.json'}.items()}
    def fields(source,ident):
        return next(v['fields'] for k,v in archives[source]['scenes'].items() if k.startswith('[') and json.loads(k)[1]==ident and json.loads(k)[2]=='brand' and json.loads(k)[4]==0)
    main={
      'U07':'Школа, тренировка, покупки или забота о близких. Посмотрим места, которыми вы будете пользоваться в течение недели. Что из этого особенно важно вам?',
      'C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65':'Посмотрим, как учеба и занятия ребенка впишутся в жизнь рядом с домом. Что сейчас важнее: сад, школа или занятия после уроков?',
      'E01.3':'Вы проводите ребенка в сад и продолжаете свой день. В квартале уже работают детские сады. Сравним расположение площадок и путь от выбранного дома под ваше семейное расписание.',
      'E01.1':'В Эко Бунино открыта площадка «Альфа» школы №338 на 825 учеников. Посмотрим учебные пространства и путь от выбранного дома. Что особенно важно вам в школьном дне ребенка?',
      'E01.4':'Рисовать, изучать язык или пробовать движение. Начнем с интереса ребенка и подберем занятие, которое удобно вписать в неделю.',
      'C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d':clean(fields('completion','C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d')['manager-cue']),
      'E01.5':clean(fields('completion','E01.5')['manager-cue']),
      'C-37b672ba-1e3c-4c7f-a868-d5c5ad8afdfb':'На площадку квартала можно выйти после уроков или в выходной. Что ребенку ближе: командная игра, самостоятельная тренировка или занятие с тренером?',
      'E01.6':clean(fields('completion','E01.6')['manager-cue']),
      'C-8db79db0-270e-424c-beaf-d1e64ae5c145':clean(fields('completion','C-8db79db0-270e-424c-beaf-d1e64ae5c145')['manager-cue']),
      'C-f9506daf-e28b-57df-9c15-0d336f3ba34a':'Что вам ближе: прогулки, тренировки или лед? Посмотрим, какие занятия вы хотите сохранить в своей обычной неделе.',
      'E02.1':clean(fields('films','E02.1')['manager-cue']),
      'E02.3':clean(fields('films','E02.3')['manager-cue']),
      'C-714bba27-6e70-51c0-9ee5-5127d06ad08a':'Что вам удобнее решать по пути домой, а за чем вы предпочитаете выбираться в выходной? Посмотрим магазины и сервисы под ваш обычный распорядок.',
      'E03.1':clean(fields('films','E03.1')['manager-cue']),
      'E03.2':clean(fields('films','E03.2')['manager-cue']),
      'C-28478cb9-c68b-5efe-b2ea-617bc1c3b184':'Важно ли вам решать аптечные дела рядом с домом или заранее знать путь в нужное медицинское учреждение? Посмотрим то, чем будете пользоваться вы или ваши близкие.',
      'E04.1':'В Эко Бунино работают аптеки на первых этажах. Например, Горздрав на проспекте Куприна, 34/2. Насколько для вас важны такие дела по пути домой?',
      'E04.2':'Если важен путь на плановый прием, рассмотрим конкретное учреждение. В ролике показан филиал Поликлиники Троицкая на Фитаревской, 27с1. Какой адрес и маршрут нужно проверить для вас?',
      'U07R':'Из того, что посмотрели, какие места и занятия особенно важно сохранить в вашей обычной жизни? Сверим выбранные потребности и перейдем к двору и окружению.'}
    main={key:value[1:-1] if value.startswith('«') and value.endswith('»') else value for key,value in main.items()}
    blue={}
    for ident in main:
        source='children' if ident in ['U07','E01.3','E01.1'] else 'films' if ident in ['E02.1','E02.3','E03.1','E03.2','E04.1','E04.2'] else 'completion'
        blue[ident]=clean(fields(source,ident).get('manager-cue-action',''))
    # Keep expanded client descriptions, without restoring corrected factual promises.
    blue['U07']='Учеба, спорт, покупки и встречи складываются в привычный день. В Эко Бунино есть школы и сады, магазины, кафе, аптеки и места для занятий. Выберем важные для вас места и сравним их расположение с рассматриваемой квартирой.'
    blue['E01.3']='В Эко Бунино детские сады уже открыты. Вместо привычной поездки можно рассмотреть пеший маршрут от выбранного дома: спокойно позавтракать, проводить ребенка и продолжить свой день. На итоговом плане ролика три сада показаны открытыми, один - будущим. Подходящую площадку, порядок приема и наличие мест уточняют отдельно.'
    blue['E01.1']='В центре Эко Бунино уже открыт учебно-воспитательный комплекс со школой на 825 учеников. Учебные пространства, оборудование и залы помогают представить школьный день. Путь до школы сравниваем от выбранного дома, включая переходы дорог. В ролике одна школа открыта, две показаны как будущие. Вместимость не означает наличие свободных мест.'
    blue['E01.4']='Творчество, языки, подготовка к школе или движение - занятия можно подбирать по интересу ребенка. На Самолет Арене есть ледовые занятия. Для конкретной студии, бассейна или языкового центра сравним возрастные группы, расписание и путь: иллюстрация не подтверждает, что все эти занятия уже доступны внутри квартала.'
    blue['E02.3']=blue['E02.3'].replace('На территории квартала можно:', 'В авторских материалах приведены такие форматы занятий для проверки:').replace('тренироваться без посторонних и очередей к тренажерам','выбрать индивидуальный формат тренировки')
    blue['E03.2']='Поехать за обновлением гардероба, выбрать товары для дома и сделать паузу на обед. Поездку в торговый центр можно дополнить кофе или встречей с близкими, а небольшой заказ забрать по пути домой. В МЕГЕ Теплый Стан подтверждены отделы одежды и товаров для дома. Конкретный магазин и маршрут выбираем вместе; кинотеатр в МЕГЕ и одинаковую близость от всех корпусов не обещаем.'
    blue['E04.1']='Зайти в аптеку по дороге домой и вернуться к своему вечеру. Аптеки работают на первых этажах квартала; официальный сайт Горздрава указывает аптеку №2473 по адресу проспект Куприна, 34/2. Часы работы и наличие нужного товара проверяют у аптеки, а путь - от выбранного корпуса. Изображение посещения аптеки иллюстративное.'
    blue['E04.2']='Плановый визит удобнее организовать заранее: выбрать учреждение, уточнить запись и вход, посмотреть дорогу. Филиал №2 Поликлиники Троицкая находится на Фитаревской, 27с1; на официальной странице описаны взрослое и детское отделения. ММКЦ Коммунарка - другая организация: его амбулаторный корпус расположен на Сосенском Стане, 8с1, корпус 5. Условия обращения уточняются в выбранной организации; покупка квартиры не означает автоматическое прикрепление.'
    edges=[e.split('|') for e in doc['layout']['story-links-five']];nodes={v for e in edges for v in e[:2]};records=[]
    for key,before in doc['scenes'].items():
        if not key.startswith('['):continue
        parts=json.loads(key)
        if parts[0]!='eko-bunino' or parts[1] not in nodes or parts[2]!='brand':continue
        after=copy.deepcopy(before);f=after['fields'];f['manager-cue-action-display']='collapsed'
        if parts[1] in main:f['manager-cue']=clean(main[parts[1]]);f['manager-cue-action']=clean(blue[parts[1]])
        assert all(len(v)<=1200 for v in f.values() if isinstance(v,str))
        if after!=before:records.append({'key':key,'id':parts[1],'before':before,'after':after})
    save(OUT/'proposal.json',{'baseRevision':doc['revision'],'baseSha256LF':digest(raw),'records':records,'mainSourceArchives':list(archives),'activeSpeech':main,'clientDescription':blue,'clientFieldsMediaLayoutUnchanged':True,'fourthStageUnchanged':True})
    print(json.dumps({'records':len(records),'activeScenes':len(main),'proposal':str(OUT/'proposal.json')}))
else:
    assert not (OUT/'applied.json').exists(),'Do not repeat an applied release'
    p=load('outputs/stage-five-cue-hierarchy-2026-12-18/proposal.json');assert doc['revision']==p['baseRevision'] and digest(raw)==p['baseSha256LF']
    before=copy.deepcopy(doc);allowed={'manager-cue','manager-cue-action','manager-cue-action-display'}
    for row in p['records']:
        key=row['key'];assert doc['scenes'][key]==row['before'];check=copy.deepcopy(row['after'])
        for field in allowed:
            if field in row['before']['fields']:check['fields'][field]=row['before']['fields'][field]
            else:check['fields'].pop(field,None)
        assert check==row['before'];doc['scenes'][key]=row['after']
    assert doc['layout']==before['layout'];(OUT/'before.json').write_bytes(raw)
    doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save(path,doc)
    save(OUT/'applied.json',{'baseRevision':before['revision'],'revision':doc['revision'],'proposalSha256LF':digest((OUT/'proposal.json').read_bytes()),'changedKeys':[r['key'] for r in p['records']],'allowedFields':sorted(allowed),'clientFieldsMediaLayoutUnchanged':True,'fourthStageUnchanged':True})
    print(doc['revision'])
