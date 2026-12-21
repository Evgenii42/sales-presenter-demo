"""One sports film, exact authored context, fresh atomic refs. No branch reset."""
import argparse,copy,importlib.util,json,pathlib,re,shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('narrative',ROOT/'tools/release-narrative-blocks.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
SLUG='block6-sport-r03';OUT,PKG=r.locations(SLUG)
SOURCE=ROOT.parent/'Самолет - видеостудия/11-block6-environment/r03'
REVIEW=ROOT/'outputs/life-context-2026-12-20'
PORTAL=ROOT/'content/meeting-2026-12-20/increment-5-7'

def overview():
    film=r.read(OUT/'plan.json')['films'][0]
    text=(ROOT/'content/meeting-2026-12-20/block6-environment-r02/index.html').read_text(encoding='utf-8').replace(film['previousSrc'],film['src'])
    standalone=(PKG/'index.html').read_text(encoding='utf-8')
    article=re.search(r'<article id="S62\.1">.*?</article>',standalone,re.S).group(0)
    text,n=re.subn(r'<article id="S62\.1">.*?</article>',lambda _:article,text,flags=re.S);assert n==1
    handler='''<script>for(const button of document.querySelectorAll('[data-t]'))button.addEventListener('click',()=>{const video=button.closest('article').querySelector('video');video.currentTime=Number(button.dataset.t);video.play().catch(()=>{});});</script>'''
    text=text.replace('</body>',handler+'</body>')
    for p in [PKG/'all.html',r.STATIC/(PKG/'all.html').relative_to(ROOT)]:p.write_text(text,encoding='utf-8')

def prepare_extra():
    plan=r.read(OUT/'plan.json');before=r.read(OUT/'before.json');film=plan['films'][0]
    assert plan['scenes']==['S62.1']and not plan['unskip']and len(plan['changedKeys'])==1
    key=film['keys'][0];fields=before['scenes'][key]['fields']
    action=fields['manager-cue-action'].replace('Я уже переобулась. Давай к ребятам на площадку!','Мы во дворе. Сыграем?')
    action+='\nГлава 6 · 30-35 с. Другой вечер: самостоятельная тренировка в XFIT Point Эко Бунино.\nГлава 7 · 35-40 с. Выходной: подруги выбрали сеанс и катаются на Самолет Арене.'
    proof=fields['manager-cue-proof']+' XFIT Point: Куприна, 38к1, помещение 8Н; зал и самостоятельные тренировки подтверждены оператором. На Самолет Арене есть массовое катание; сеанс и прокат уточняются на выбранный день. Для обоих мест проверяем путь от конкретного подъезда. Интерьеры новых сцен - иллюстрации.'
    updates=[{'kind':'field','recordKey':key,'field':f,'previous':fields[f],'proposed':v,'reason':reason}for f,v,reason in [('manager-cue-action',action,'Сохранить прежние главы, исправить приглашение и добавить два новых интервала.'),('manager-cue-proof',proof,'Сохранить исходные ограничения и дополнить подтвержденными возможностями клуба и арены.')]]
    r.write(REVIEW/'sports-context-updates.json',updates);r.apply_updates(SLUG,REVIEW/'sports-context-updates.json')
    for name in ['SOURCES.md','sport-atlas.png','imagegen-prompt.txt']:
        shutil.copyfile(SOURCE/name,PKG/name)
    shutil.copyfile(SOURCE/'FRAME-CHECK.json',OUT/'author-frame-checks.json')
    shutil.copyfile(REVIEW/'sport-r03-media-checks.json',OUT/'native-media-checks.json')
    (PKG/'README.md').write_text('# Движение в своем ритме\n\n40 секунд, 1000 кадров, 7 глав. Три исходные сцены Марии со стрелками сохранены полностью. Исправлено приглашение на дворовую игру; добавлены отдельный вечер в XFIT Point и выходной на Самолет Арене. Новые сценки - удерживаемые иллюстрации, не полная актерская анимация.\n\n[Четыре истории окружения](all.html) · [Источники](SOURCES.md). Старые фильмы и остальные авторские записи сохранены.\n',encoding='utf-8')
    overview()
    manifest=r.read(PORTAL/'manifest.json');old=next(f for f in manifest['films']if f['scene']=='S62.1')
    assert old['src']==film['previousSrc']
    for i,f in enumerate(manifest['films']):
        if f['scene']=='S62.1':manifest['films'][i]={k:v for k,v in film.items()if k!='keys'}
    manifest['frames']=sum(f['frames']for f in manifest['films']);manifest['chapters']=sum(len(f['chapters'])for f in manifest['films']);manifest['roomTours']='one-room-preproduction';r.write(PORTAL/'manifest.json',manifest)
    text=(PORTAL/'index.html').read_text(encoding='utf-8').replace('../block6-environment-r02/index.html','../block6-sport-r03/all.html').replace(old['src'],film['src'])
    text=text.replace('Четыре истории по интересам. Фото, подписи и стрелки Марии сохранены.','Четыре истории по интересам. В спорте добавлены XFIT Point и ледовая арена. Фото, подписи и стрелки Марии сохранены.')
    pattern=r'(<summary>S62\.1 .*?<ol class="beats">).*?(</ol>)'
    text,n=re.subn(pattern,r'\1<li>Усталость за столом</li><li>Разминка и игра во дворе</li><li>Другой вечер в клубе</li><li>Выходной на льду</li>\2',text,flags=re.S);assert n==1
    (PORTAL/'index.html').write_text(text,encoding='utf-8')
    curves=r.read(PORTAL/'emotion-curves.json');curves['curves']['S62.1']={'beats':['Усталость за столом','Разминка и игра во дворе','Другой вечер в клубе','Выходной на льду'],'intensity':[1,2,3,4]};r.write(PORTAL/'emotion-curves.json',curves)
    note='Последующее обновление 20 декабря: спортивная история шестого блока заменена на 40-секундную версию с XFIT Point и ареной. Текущий набор: 18 фильмов, 14 175 кадров, 147 глав. Начат рум-тур только однокомнатной; AR и другие комнатности на паузе. Исходная приемка ниже относится к предыдущему инкременту.\n\n'
    p=PORTAL/'README.md';p.write_text(note+p.read_text(encoding='utf-8'),encoding='utf-8')
    for folder in [PKG,PORTAL]:
        for p in folder.rglob('*'):
            if p.is_file():dest=r.STATIC/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
    (OUT/'REPORT.md').write_text('# Спортивная история r03\n\nПервое локальное текстовое Gemma и разбор замечаний выполнены. Root просмотрел фактический монтажный лист. Все 1000 кадров декодированы с точным PTS; 600 авторских кадров сопоставлены с прежним фильмом. Публичная приемка еще не выполнена.\n',encoding='utf-8')

def owned_paths():
    paths=r.paths(SLUG)+['tools/release-life-context.py']
    for folder in [PORTAL,r.STATIC/PORTAL.relative_to(ROOT),ROOT/'openspec/changes/extend-life-context',ROOT/'openspec/changes/one-room-life-tour',REVIEW]:
        paths.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file()and p.suffix not in ['.jpg','.png'])
    for name in ['author-frame-checks.json','native-media-checks.json']:
        paths.append((OUT/name).relative_to(ROOT).as_posix())
    return sorted(set(paths))

def publish():
    r.scope(SLUG);qa=r.read(OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
    assert all(c['ok']for c in r.read(OUT/'native-media-checks.json'))
    paths=owned_paths()
    for name in paths:
        p=ROOT/name;assert p.is_file()and p.stat().st_size<100*1024**2
        if not name.startswith(r.PREFIX)and(r.STATIC/name).exists():assert p.read_bytes()==(r.STATIC/name).read_bytes(),name
    refs=r.m.refs();a,b,after=r.old.push(refs,paths,'Extend sports life story with fitness and skating')
    r.write(OUT/'publication.json',{'main':a,'author':b,'atomic':True,'force':False,'refsBefore':refs,'refsAfter':after,'otherAuthorsUnchanged':True});print(json.dumps({'main':a,'author':b}))

def preview():
    source=ROOT.parent/'Самолет - видеостудия/12-one-room-life'
    folder=ROOT/'content/meeting-2026-12-20/one-room-life';folder.mkdir(exist_ok=True)
    shutil.copyfile(source/'furnished-plan.webp',folder/'furnished-plan.webp')
    shutil.copyfile(source/'source/S3-coat-hook/S3-key-r01.png',folder/'coat-key.png')
    html='''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Мой вечер дома - однокомнатная</title><style>*{box-sizing:border-box}body{margin:0;background:#f8f6f0;color:#243f40;font:17px/1.5 system-ui}main{max-width:1120px;padding:32px 22px 64px;margin:auto}h1{font-size:clamp(34px,6vw,58px);line-height:1.08}img{width:100%;height:auto;display:block;border-radius:16px}.beats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;padding:0;list-style:none}.beats li{padding:18px;border-radius:16px;background:white}small{color:#5d7172}a{color:#086bc1}figure{margin:24px 0}figcaption{margin-top:10px;font-size:15px}@media(max-width:680px){.beats{grid-template-columns:1fr}}</style></head><body><main><p>Эко Бунино · однокомнатная</p><h1>Мой вечер дома</h1><p>От меблированного плана - к одному знакомому вечеру. Та же героиня: вернуться домой, оставить дела у двери, почитать и пригласить подругу на чай.</p><figure><img src="furnished-plan.webp" width="1920" height="1080" alt="Меблированный план: прихожая и гардеробная сверху, отдельная кухня слева, одна жилая комната справа"><figcaption>Вариант обустройства по архивному плану квартиры №283. Отделка и мебель не входят в показанное состояние лота без отделки. Размеры мебели расчетные; расстановку проверяем по выбранной квартире.</figcaption></figure><h2>История на 36 секунд</h2><ol class="beats"><li><small>0:00-0:04</small><br><b>Сначала понять квартиру</b><br>Три точки одного вечера: прихожая, комната и отдельная кухня.</li><li><small>0:04-0:10,6</small><br><b>Оставить день у двери</b><br>Героиня ставит сумку, снимает пальто и вешает его на крючок.</li><li><small>0:10,6-0:16</small><br><b>Время для себя</b><br>Садится на кушетку, открывает книгу и расслабляется.</li><li><small>0:16-0:22,72</small><br><b>Хочется позвать подругу</b><br>Отправляет приглашение. Следующая сцена - встреча у той же двери.</li><li><small>0:22,72-0:32,16</small><br><b>Чай и разговор</b><br>Две чашки на столе отдельной кухни. Девушки садятся напротив друг друга.</li><li><small>0:32,16-0:36</small><br><b>Узнать свою жизнь на плане</b><br>Тот же план и пройденный путь. Место для себя. И для тех, кого хочется позвать.</li></ol><h2>Первый художественный кадр</h2><figure><img src="coat-key.png" alt="Знакомая героиня в бордовом свитере подносит петлю темно-бирюзового пальто к крючку в прихожей"><figcaption>Ключевой постановочный кадр сцены с пальто. Следующая проверка - движение: зацеп петли, отпускание пальцев и опора ткани. Это изображение не является готовым рум-туром или приемкой анимации.</figcaption></figure><p>Исходник геометрии: <a href="https://samolet.ru/project/eko-bunino/flats/322558/">официальная карточка квартиры</a>, сохраненный снимок от19декабря2026. Текущие наличие, стоимость и сроки в этом материале не подтверждаются.</p><p><a href="../../../?demo=1&workspace=evgeniiz">Открыть презентацию Евгения</a> · <a href="../block6-sport-r03/index.html">Новая спортивная история</a></p></main></body></html>'''
    (folder/'index.html').write_text(html,encoding='utf-8')
    r.write(folder/'manifest.json',{'status':'plan-and-keyframe','finishedVideo':False,'planSha256':r.sha(folder/'furnished-plan.webp'),'keyframeSha256':r.sha(folder/'coat-key.png'),'secondsPlanned':36,'framesPlanned':900,'packetSha256':'3ded2448978374fb07619dc791197860f293a6a252e3e0a4cad2ee2a88424c00','roomCount':1,'kitchen':'separate','furniture':'illustrative arrangement','sourceLot':322558})
    for p in folder.iterdir():
        dest=r.STATIC/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)

def record():
    qa=r.read(OUT/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
    assert r.read(OUT/'public-author-document-check.json')['ok']and all(c['ok']for c in r.read(OUT/'public-media-checks.json'))
    doc=r.read(ROOT/r.DOC);refs=r.m.refs();assert json.loads(r.m.git('show',refs[r.AUTHOR]+':'+r.DOC))==doc
    tasks=ROOT/'openspec/changes/extend-life-context/tasks.md';text=tasks.read_text(encoding='utf-8')
    for line in ['Выбрать краткую постановку спорта и провести первое Gemma ревью.','Собрать новую версию с сохраненными исходными сценами.','Проверить визуально, технически и опубликовать только evgeniiz.','Объединить адресные предложения по другим фильмам в приоритетный список.']:text=text.replace('- [ ] '+line,'- [x] '+line)
    tasks.write_text(text,encoding='utf-8')
    tasks=ROOT/'openspec/changes/one-room-life-tour/tasks.md';text=tasks.read_text(encoding='utf-8').replace('- [ ] Проверить меблировку в масштабе и соответствие всех комнат исходному плану.','- [x] Проверить меблировку в масштабе и соответствие всех комнат исходному плану.').replace('- [ ] Подготовить постановочный пакет и первое Gemma ревью.','- [x] Подготовить постановочный пакет и первое Gemma ревью.');tasks.write_text(text,encoding='utf-8')
    p=OUT/'REPORT.md';p.write_text(p.read_text(encoding='utf-8').replace('Публичная приемка еще не выполнена.','Публичная приемка завершена:21проверка без ошибок. Публичный WebM совпадает по SHA и размеру с мастером. Другие авторские refs, граф и потребности сохранены.'),encoding='utf-8')
    paths=['tools/release-life-context.py','AGENTS.md','docs/handoff/START_HERE.md','docs/handoff/ONE_ROOM_LIFE_AND_SPORT_2026_12_20.md',(PKG/'all.html').relative_to(ROOT).as_posix(),(r.STATIC/(PKG/'all.html').relative_to(ROOT)).relative_to(ROOT).as_posix()]
    for folder in [ROOT/'content/meeting-2026-12-20/one-room-life',r.STATIC/'content/meeting-2026-12-20/one-room-life',ROOT/'openspec/changes/extend-life-context',ROOT/'openspec/changes/one-room-life-tour']:
        paths.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
    for name in ['REPORT.md','publication.json','public-checks.json','public-media-checks.json','public-author-document-check.json']:
        paths.append((OUT/name).relative_to(ROOT).as_posix())
    for p in (ROOT/'outputs/one-room-life-2026-12-20').glob('*.json'):
        if 'request'not in p.name:paths.append(p.relative_to(ROOT).as_posix())
    for name in paths:
        p=ROOT/name;assert p.is_file()and p.stat().st_size<100*1024**2
    a=r.m.create(refs['refs/heads/main'],sorted(set(paths)),'Record verified sports release and one-room plan');b=r.m.create(refs[r.AUTHOR],sorted(set(paths)),'Record one-room life story planning for Evgenii',a)
    for old,new in [(refs['refs/heads/main'],a),(refs[r.AUTHOR],b)]:
        assert set(r.m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(paths)
        for protected in ['workspaces','media','presentation-edits.json','index.html','video-review-data.json','video-chapters-data.js','content/video-chapters.json']:assert not r.m.git('diff',old,new,'--',protected)
    assert r.m.refs()==refs;r.m.git('push','--atomic','origin',a+':refs/heads/main',b+':'+r.AUTHOR);after=r.m.refs();assert all(v==after.get(k)for k,v in refs.items()if k not in ['refs/heads/main',r.AUTHOR]);r.old.advance(a,refs['refs/heads/main']);r.write(OUT/'acceptance-publication.json',{'main':a,'author':b,'metadataAndPlanOnly':True,'runtimeAndAuthorDocExact':True,'sportsPublicChecks':len(qa['checks']),'roomFilmFinished':False});print(json.dumps({'main':a,'author':b}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare_extra','publish','preview','record','overview']);globals()[p.parse_args().mode]()
