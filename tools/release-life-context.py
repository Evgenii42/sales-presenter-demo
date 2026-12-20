"""One sports film, exact authored context, fresh atomic refs. No branch reset."""
import argparse,copy,importlib.util,json,pathlib,re,shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('narrative',ROOT/'tools/release-narrative-blocks.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
SLUG='block6-sport-r03';OUT,PKG=r.locations(SLUG)
SOURCE=ROOT.parent/'Самолет - видеостудия/11-block6-environment/r03'
REVIEW=ROOT/'outputs/life-context-2026-12-20'
PORTAL=ROOT/'content/meeting-2026-12-20/increment-5-7'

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
    prior=ROOT/'content/meeting-2026-12-20/block6-environment-r02/index.html'
    text=prior.read_text(encoding='utf-8');assert film['previousSrc']in text
    text=text.replace(film['previousSrc'],film['src'])
    text=text.replace('<body>','<body><p style="padding:1rem">Спортивная история обновлена: двор, XFIT Point и ледовая арена. <a href="index.html">Главы нового фильма</a></p>',1)
    (PKG/'all.html').write_text(text,encoding='utf-8')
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

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare_extra','publish']);globals()[p.parse_args().mode]()
