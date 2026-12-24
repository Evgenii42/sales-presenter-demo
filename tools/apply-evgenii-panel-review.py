"""One-shot author-only editorial patch. Never updates main or accepted author bases."""
import copy
import datetime
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import uuid

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'content/pilot-2026-12-24/evgenii-panel-review'
STATIC = ROOT / 'outputs/eco-bunino-hugo/static'
DOC = Path('workspaces/evgeniiz/presentation-edits.json')
FROZEN = '993b3af999599f69210fd3fa6a70eb7144d34e26'


def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def records(d, sid):
    for k, v in d['scenes'].items():
        if k.startswith('['):
            a = json.loads(k)
            if a[1] == sid and a[4] == 0:
                yield k, v
        elif k == '$slide:' + sid:
            yield k, v


def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    assert not (PACK / 'release.json').exists(), 'Preserve the immutable prepared release'
    before = json.loads(subprocess.check_output(['git', 'show', FROZEN + ':' + DOC.as_posix()], cwd=ROOT))
    assert load(ROOT / DOC) == before
    d = copy.deepcopy(before)
    movies = []
    changed = set()

    def asset(p, kind):
        content = p.read_bytes()
        h = hashlib.sha256(content).hexdigest()
        suffix = '.webm' if kind == 'video' else '.webp'
        rel = 'media/editor/' + str(uuid.uuid5(uuid.NAMESPACE_URL, 'evgenii-panel-review:' + h)) + suffix
        for root in [ROOT, STATIC]:
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                assert dst.read_bytes() == content
            else:
                dst.write_bytes(content)
        return rel, h

    def movie(sid, file, chapters):
        p = PACK / file
        assert p.stat().st_size <= 8 * 1024**2, file
        rel, h = asset(p, 'video')
        lines = '\n'.join(f'{int(math.ceil(t))//60:02}:{int(math.ceil(t))%60:02} {label[:50]}' for t, label in chapters)
        for k, v in records(d, sid):
            v.setdefault('images', {})['hero'] = dict(src=rel, fit='contain', kind='video', muted=True, loop=False)
            f = v.setdefault('fields', {})
            f['media-chapters-hero'] = lines
            f['video-autostart-delay-ms'] = '0'
            changed.add(k)
        movies.append(dict(scene=sid, source=file, path=rel, sha256=h, bytes=p.stat().st_size, chapters=chapters))

    versions = {
        'E02.1': 'e02-1-panel-r02', 'E02.3': 'e02-3-panel-r02', 'E03.1': 'e03-1-panel-r01',
        'E03.2': 'e03-2-panel-r01', 'E04.1': 'e04-1-panel-r02', 'E04.2': 'e04-2-panel-r01',
        'E01.3': 'e01-3-panel-r01', 'S62.2': 's62-2-panel-r01', 'S62.3': 's62-3-panel-r01',
        'S64.2': 's64-2-panel-r02', 'S65.1': 's65-1-panel-r01', 'S65.2': 's65-2-panel-r01',
    }
    for sid, version in versions.items():
        p = load(PACK / 'stories/delivery' / (version + '.json'))
        n = 0
        chapters = []
        for shot in p['scenes']:
            chapters.append([n / 25, shot['title'][:50]])
            n += shot['frames']
        movie(sid, 'stories/delivery/' + version + '.webm', chapters)
    p = load(PACK / 'acoustics/acoustics-r05.json')
    acoustic_chapters = ['Личная жизнь', 'Воздушный шум', 'Межквартирная стена', 'Герметичные стыки', 'Внутренние перегородки', 'Ударный шум', 'Соединения конструкций', 'Упругий слой пола', 'Больше спокойствия дома']
    movie('S71.1', 'acoustics/acoustics-r05.webm', [[s['startFrame']/25, name] for s, name in zip(p['scenes'], acoustic_chapters)])
    movie('S76.2', 'lobby/lobby-panel-r02.webm', [[0, 'Окна и вход'], [5, 'Навигация в лобби'], [10, 'Места для отдыха'], [15, 'Лифты'], [19, 'Колясочная'], [24, 'Велосипеды']])
    movie('B06', 'montage/b06-clean-opening-r01.webm', [[0, 'Качели'], [2.28, 'Игровая площадка'], [4.2, 'Отдых в тени'], [6.44, 'Лесная прогулка']])
    movie('T02.2', 'montage/t02-2-routes-only-r01.webm', [[0, 'В Москву и во Внуково'], [5.52, 'Велосипеды и пруды'], [9.92, 'Парковка у дома'], [13.92, 'В центр на метро']])
    movie('T01.2', 'montage/t01-2-routes-only-r02.webm', [[0, 'Путь до метро'], [3.8, 'Две линии'], [7.44, 'МГУ'], [11.28, 'Центр Москвы'], [15.88, 'Три вокзала'], [20.2, 'Строящиеся Сосенки'], [23.32, 'Схема Троицкой линии'], [29.88, 'Перспективы развития']])
    movie('B07', 'montage/b07-facades-views-r02.webm', [[0, 'Краски леса'], [7, 'Фактуры фасада'], [14, 'Кондиционеры'], [21, 'Каркас'], [31, 'Стена и утепление'], [42, 'Окна'], [48.8, 'Пейзажи за окном']])

    titles = {
        'U05': 'Из Эко Бунино можно выбирать разные пути в город',
        'C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65': 'От первого утренника до выпускного — в одном квартале',
        'C-f9506daf-e28b-57df-9c15-0d336f3ba34a': 'Утром — в спортзал, вечером — на коньки',
        'C-714bba27-6e70-51c0-9ee5-5127d06ad08a': 'За покупками — на первый этаж',
        'C-28478cb9-c68b-5efe-b2ea-617bc1c3b184': 'Забота о здоровье начинается у дома',
        'E04.1': 'Аптеки у вашего дома', 'E04.2': 'Плановый визит — без сложной дороги',
        'B06': 'Выйти во двор — оказаться в парке', 'S61.1': 'Двор интересен в любое время года',
        'S61.2': 'Площадки, понятные малышам и интересные старшим', 'S61.3': 'Папа, мама, я — спортивная семья',
        'S61.4': 'После ужина — на семейную прогулку', 'S61.5': 'Ваш семейный парк приключений',
        'S61.6': 'Безопасность на каждом шагу', 'S62.1': 'Заряжайтесь энергией во дворе',
        'S62.2': 'Прокатиться по велодорожкам на велосипеде или самокате',
        'S62.3': 'Лесные прогулки с пользой для здоровья', 'S64.1': 'Площадка для собак — место встречи хвостатых друзей',
        'S64.2': 'На прогулку в лес — с лучшим компаньоном', 'S65.1': 'Аллея для спокойных прогулок и встреч',
        'S65.2': 'Любимая книга — на свежем воздухе', 'B07': 'Фасады в стиле самой природы',
        'S71.1': 'Больше, чем просто квадратные метры', 'S76.2': 'Приятно возвращаться домой',
    }
    for sid, title in titles.items():
        for k, v in records(d, sid):
            v.setdefault('fields', {}).update(title=title)
            if 'manager-cue-title' in v['fields']:
                v['fields']['manager-cue-title'] = title
            changed.add(k)

    from PIL import Image
    for sid, key in [
        ('C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65', 'OAt-XMGnTOdwqw'),
        ('C-f9506daf-e28b-57df-9c15-0d336f3ba34a', 'NoLZZ1XpgBw0og'),
        ('C-714bba27-6e70-51c0-9ee5-5127d06ad08a', 'bnSsEKAaw9ApVw'),
    ]:
        row = next(r for r in load(PACK / 'supplied/sources.json') if key in r['file'])
        p = PACK / 'stories/inputs' / (key + '.webp')
        im = Image.open(PACK / 'supplied' / row['file']).convert('RGB')
        im.thumbnail((1800, 1200))
        im.save(p, quality=92)
        rel, _ = asset(p, 'image')
        for k, v in records(d, sid):
            v.setdefault('images', {})['hero'] = dict(src=rel, fit='cover')
            changed.add(k)

    # One shared arena beat after the selected infrastructure branches; no duplicate in block 6.
    arena = next(v for k, v in records(d, 'S62.4') if k.startswith('['))['images']['hero']
    for k, v in records(d, 'U07R'):
        v['images']['hero'] = copy.deepcopy(arena)
        v['objects'] = []
        v['captions'] = []
        f = v['fields']
        f.update(title='На коньки — в «Самолет Арену»', **{'media-chapters-hero': '00:00 На лед вместе', 'video-autostart-delay-ms': '0', 'manager-cue': 'В квартале есть «Самолет Арена»: здесь можно кататься на коньках вместе с друзьями и близкими. Теперь перейдем к дворам и прогулкам у дома.'})
        for field in list(f):
            if field.startswith('slide-meta-'):
                f[field] = ''
        changed.add(k)
    if 'S62.4' not in d['layout']['skipped-slides']:
        d['layout']['skipped-slides'].append('S62.4')
    for k, v in records(d, 'S71.1'):
        v['fields']['manager-cue'] = 'Сначала посмотрим, как стена ослабляет воздушный шум и почему важны стыки. Затем разберем ударный шум от шагов и принцип упругого слоя под стяжкой. Перегородки внутри квартиры — 80 мм, железобетонное перекрытие — 200 мм.'
    for k, v in records(d, 'E04.2'):
        v['fields']['manager-cue'] = 'Для планового приема есть поликлиника на Фитаревской, 27с1. Отдельно покажем многопрофильный клинический центр «Коммунарка» — это другое учреждение. В ролике оставим здания, без проходных кадров коридора и стойки.'
        v['fields']['manager-cue-proof'] += '\n• ММКЦ «Коммунарка»: Сосенский Стан, 8. Официальные подразделения и адреса: https://mmccdzm.ru/contacts/. Фото клинического центра передано в материалах для этой редакции.'
    for k, v in records(d, 'T01.2'):
        v['fields']['manager-cue-proof'] += '\nИсточники фотографий и лицензии: https://github.com/Evgenii42/sales-presenter-demo/blob/codex/edit/evgeniiz/content/pilot-2026-12-24/evgenii-panel-review/route-credits.html. В этой редакции фотографии кадрированы; схема метро сохранена без обрезки.'
    # Connect the existing label edges to their actual photo regions in the 1000x1000 object space.
    arrows = {
        '059598c1-c35e-459b-b9b3-a61b2d054d1e': (147, 396, 0, 116),
        'c4c46495-7906-47a8-a152-c27d52fdc423': (511, 286, -149, 61),
        '0145d110-02b6-4dc7-b9f1-762410a3757f': (568, 431, -108, 89),
        'ffe5e024-a70f-4847-8e2d-07e5a424d99d': (782, 553, 67, -13),
    }
    for k, v in d['scenes'].items():
        if k.startswith('[') and json.loads(k)[1] == 'U01':
            touched = False
            for o in v.get('objects', []):
                if o['id'] in arrows:
                    o.update(zip(['x', 'y', 'w', 'h'], arrows[o['id']]))
                    touched = True
            if touched:
                changed.add(k)
    assert set(d['scenes']) == set(before['scenes'])
    assert all(v == d['scenes'][k] for k, v in before['scenes'].items() if k not in changed)
    assert all(d['layout'][k] == v for k, v in before['layout'].items() if k != 'skipped-slides')
    d['revision'] = str(uuid.uuid4())
    d['updatedAt'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for root in [ROOT, STATIC]:
        write(root / DOC, d)
    write(PACK / 'release.json', dict(workspace='evgeniiz', parent=FROZEN, revision=d['revision'], manualAcceptance='pending', changedKeys=sorted(changed), movies=movies, titleChanges=titles, mainUnchanged=True))
    print('Prepared author-only revision:', d['revision'], 'records:', len(changed), 'movies:', len(movies))


if __name__ == '__main__':
    main()
