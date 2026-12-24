"""Prepare immutable movies for the Evgenii review, without changing authored JSON."""
import copy
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'content/pilot-2026-12-24/evgenii-panel-review'
BASE = ROOT / 'content/pilot-2026-12-24/infrastructure-clean'
FILMS = PACK / 'stories'


def data(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def source(path):
    dst = FILMS / 'inputs' / Path(path).name
    if not dst.exists():
        candidate = ROOT / 'outputs/eco-bunino-hugo/static' / path
        if candidate.exists():
            shutil.copyfile(candidate, dst)
        else:
            dst.write_bytes(subprocess.check_output(['git', 'show', '993b3af:' + path], cwd=ROOT))
    return 'inputs/' + dst.name


def supplied(key):
    from PIL import Image
    row = next(r for r in data(PACK / 'supplied/sources.json') if key in r['file'])
    dst = FILMS / 'inputs' / (key + '.webp')
    im = Image.open(PACK / 'supplied' / row['file']).convert('RGB')
    im.thumbnail((1800, 1200))
    im.save(dst, quality=92)
    return 'inputs/' + dst.name


def shot(src, title, seconds=5, art=None, **extra):
    return dict(src=src, title=title, frames=round(seconds * 25), art=art or [], **extra)


def plan(sid, scenes):
    n = sid.lower().replace('.', '-') + '-panel-r01'
    p = dict(id=n, scene=sid, frames=sum(s['frames'] for s in scenes), scenes=scenes)
    p['seconds'] = p['frames'] / 25
    (FILMS / 'delivery' / (n + '.json')).write_text(json.dumps(p, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return n


def prepare():
    for folder in ['code', 'delivery', 'inputs/fonts']:
        (FILMS / folder).mkdir(parents=True, exist_ok=True)
    for f in ['render.js', 'build.cjs']:
        shutil.copyfile(BASE / 'code' / f, FILMS / 'code' / f)
    for p in (BASE / 'inputs').glob('*'):
        if p.is_file():
            shutil.copyfile(p, FILMS / 'inputs' / p.name)
    for p in (BASE / 'inputs/fonts').glob('*.otf'):
        shutil.copyfile(p, FILMS / 'inputs/fonts' / p.name)
    renderer = FILMS / 'code/render.js'
    c = renderer.read_text(encoding='utf-8')
    # Fill the movie, rather than baking blank margins around portrait photographs.
    c = c.replace('k=Math.min(box[2]/im.width,box[3]/im.height)', 'k=(s.fit===\'contain\'?Math.min:Math.max)(box[2]/im.width,box[3]/im.height)')
    c = c.replace("for(const a of s.art||[])art(a,t);titlePill(s.title)", "for(const a of s.art||[])art(a,t);titlePill(s.title)")
    renderer.write_text(c, encoding='utf-8')
    jobs = []
    for sid, old, titles in [
        ('E02.1', 'E02.1-pills-r03', ['Выйти из дома — и оказаться у леса', 'Пройтись по зеленой аллее под любимый трек', 'Встретиться и обсудить с друзьями прошедший день']),
        ('E02.3', 'E02.3-pills-r03', ['Посетить тренажерный зал в квартале', 'Устроить разминку во дворе', 'Покататься на коньках с друзьями и близкими']),
        ('E03.1', 'E03.1-pills-r03', ['Кофе перед первым созвоном', 'Купить нужное по пути', 'Выйти на короткую прогулку']),
    ]:
        scenes = copy.deepcopy(data(BASE / 'delivery' / (old + '.json'))['scenes'])
        for s, title in zip(scenes, titles):
            s['title'] = title
        if sid == 'E02.3':
            scenes[0]['src'] = supplied('S7WoZcmHiJdpgA')
            scenes[0]['art'] = []
        jobs.append(plan(sid, scenes))

    jobs.append(plan('E03.2', [
        shot(supplied('DsgQCnIJWO8Gdw'), 'Обновить гардероб и сменить обстановку на выходных', 5),
        shot('inputs/E03.2-1.webp', 'Пройтись по магазинам и сделать паузу на кофе', 6,
             [dict(kind='cup', x=.23, y=.66, start=1.2, end=5.8, scale=.6)]),
    ]))
    pharmacy = copy.deepcopy(data(BASE / 'delivery/E04.1-health-r06.json')['scenes'])
    pharmacy[0] = shot('inputs/photo-186880ad16c9ba94884e.webp', 'Найти нужное лекарство рядом', 5)
    pharmacy[1]['title'] = 'Пример интерьера аптеки «Горздрав»'
    pharmacy[2]['title'] = 'Аптека в квартале · Куприна, 34/2'
    pharmacy[2]['frames'] = 100
    jobs.append(plan('E04.1', pharmacy))
    jobs.append(plan('E04.2', [
        shot('inputs/clinic-exterior-official.jpg', 'Плановый визит — без сложной дороги', 7),
        shot(supplied('ycYBGvdn_LN7Sw'), 'К профильным специалистам — в клинический центр', 7),
    ]))
    # The daycare has a gym and music room. Avoid a dubious isolated climbing-wall claim.
    jobs.append(plan('E01.3', [
        shot(source('media/brand/photo-7437391e59a835b701f2.webp'), 'Играть, учиться и открывать новое', 5),
        shot(source('media/deck/daycare.webp'), 'Гимнастический и музыкальный залы', 6),
    ]))
    jobs.append(plan('S62.2', [
        shot(source('media/brand/photo-186880ad16c9ba94884e.webp'), 'Промчаться с ветерком по аллее', 4.5,
             [dict(kind='trail', x=.55, y=.78, start=.6, end=4.4, scale=1.2)]),
        shot(source('media/brand/photo-186880ad16c9ba94884e.webp'), 'Пешком или на самокате — в другую часть квартала', 4.5,
             [dict(kind='trail', x=.67, y=.72, start=.6, end=4.4, scale=1.2)]),
    ]))
    jobs.append(plan('S62.3', [shot(source('media/deck/woods.webp'), 'Проводить каждый день на свежем воздухе', 7,
        [dict(kind='birds', x=.76, y=.22, start=.6, end=6.9, scale=.8)])]))
    jobs.append(plan('S64.2', [
        shot(source('media/brand/photo-36380eb4e973ec004fe9.webp'), 'Лесные маршруты для двоих', 4.5,
             [dict(kind='trail', x=.47, y=.8, start=.5, end=4.4, scale=.9)]),
        shot(source('media/brand/photo-36380eb4e973ec004fe9.webp'), 'Питомец набегался — вы перезагрузились', 4.5,
             [dict(kind='birds', x=.73, y=.24, start=.5, end=4.4, scale=.9)]),
    ]))
    jobs.append(plan('S65.1', [
        shot(source('media/brand/photo-39a172dcfdb8f624d9ac.webp'), 'Беседка для встреч со старыми друзьями', 5),
        shot(source('media/brand/photo-c560fa0d8451f8f213c7.webp'), 'Гулять от рассвета до вечера по ровным дорожкам', 5),
    ]))
    jobs.append(plan('S65.2', [
        shot(source('media/brand/photo-5ab33855ab7f6af1c664.webp'), 'Посидеть рядом, поговорить по душам', 5,
             [dict(kind='cup', x=.78, y=.67, start=.6, end=4.9, scale=.8)]),
        shot(source('media/brand/photo-5ab33855ab7f6af1c664.webp'), 'Место для простых радостей — в вашем дворе', 5,
             [dict(kind='book', x=.77, y=.7, start=.6, end=4.9, scale=.6)]),
    ]))
    # Paired statements use a continuous shot rather than repeating the same photo.
    for n in jobs:
        p = FILMS / 'delivery' / (n + '.json')
        obj = data(p)
        if len(obj['scenes']) == 2 and obj['scenes'][0]['src'] == obj['scenes'][1]['src']:
            obj['continuousPhoto'] = True
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (PACK / 'render-jobs.json').write_text(json.dumps(jobs, indent=2) + '\n', encoding='utf-8')
    print('Prepared', len(jobs), 'immutable movies')


if __name__ == '__main__':
    prepare()
