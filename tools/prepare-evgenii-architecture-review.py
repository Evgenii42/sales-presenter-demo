"""Package the existing lobby renderer and source renders for author-only review."""
import copy
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'content/pilot-2026-12-24/evgenii-panel-review'
STUDIO = Path('C:/Users/ZEA/Documents/ChatGPT/Самолет - видеостудия/16-architecture-acoustics-technology')
OUT = PACK / 'lobby'


def prepare():
    OUT.mkdir(exist_ok=True)
    for folder in ['inputs', 'sketch-series']:
        shutil.copytree(STUDIO / 'delivery-series4' / folder, OUT / folder, dirs_exist_ok=True)
    p = json.loads((STUDIO / 'delivery-series4/04-lobby-r01.json').read_text(encoding='utf-8-sig'))
    p.update(id='lobby-panel-r02', frames=725, seconds=29)
    p['scenes'][0].update(title='Панорамные окна и стеклянные двери', sub='Входы без ступеней и порогов')
    p['scenes'][3].update(title='Лифты доставят на нужный этаж', sub='Удобный путь от входа к квартире')
    p['scenes'][4].update(title='С прогулки домой налегке', sub='Коляску можно оставить на первом этаже')
    (OUT / 'lobby-panel-r02.json').write_text(json.dumps(p, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    renderer = OUT / 'sketch-series/assets/technical.js'
    code = renderer.read_text(encoding='utf-8')
    # Remove the editorial footer from user-supplied lobby renders.
    a = code.index(" g.globalAlpha=alpha*.94;g.fillStyle='#203949'")
    b = code.index('\n g.restore()', a)
    code = code[:a] + code[b:]
    # A descriptive view caption has no fabricated arrow target.
    code = code.replace("g.globalAlpha=alpha*p;g.lineCap", "if(!shot.noArrow){g.globalAlpha=alpha*p;g.lineCap")
    code = code.replace("g.shadowBlur=0;g.globalAlpha=alpha*a;", "}g.shadowBlur=0;g.globalAlpha=alpha*a;")
    renderer.write_text(code, encoding='utf-8')
    inputs = PACK / 'stories/inputs'
    for filename in ['photo-2fb0e3924b0fdd9e0a9c.webp', 'photo-2b8bef4f2d4f7fa6499f.webp', 'photo-391bb54200e55324d85d.webp']:
        shutil.copyfile(inputs / filename, OUT / 'inputs' / filename)
    first = copy.deepcopy(p)
    first.update(id='architecture-facades-panel-r01', width=1600, height=778)
    first['scenes'] = [
        dict(src='inputs/photo-2fb0e3924b0fdd9e0a9c.webp', title='Краски леса на фасадах', sub='Оттенки охры и терракоты', frames=175, motif='mop', caption=[24, 26], target=[0, 0], noArrow=True),
        dict(src='inputs/photo-2b8bef4f2d4f7fa6499f.webp', title='Эстетика природы в каждой детали', sub='Фактуры дерева и кирпича на фасадах', frames=175, motif='mop', caption=[24, 26], target=[0, 0], noArrow=True),
    ]
    first.update(frames=350, seconds=14)
    (OUT / (first['id'] + '.json')).write_text(json.dumps(first, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    views = copy.deepcopy(first)
    views.update(id='architecture-views-panel-r01', frames=150, seconds=6)
    views['scenes'] = [dict(src='inputs/photo-391bb54200e55324d85d.webp', title='Пейзажи за окном — часть интерьера', sub='Лес рядом с домом', frames=150, motif='mop', caption=[24, 26], target=[0, 0], noArrow=True)]
    (OUT / (views['id'] + '.json')).write_text(json.dumps(views, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Prepared lobby, facade introduction and window view')


if __name__ == '__main__':
    prepare()
