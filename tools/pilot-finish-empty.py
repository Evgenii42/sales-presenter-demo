"""Install reviewed immutable media in main; preserve every historical frame."""
import copy
import hashlib
import json
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = '23ab8366fbfb99ed46c3219b1cb3ea616345091c'
doc = json.loads((root / 'presentation-edits.json').read_text(encoding='utf-8'))
old = json.loads(subprocess.check_output(['git', 'show', base + ':presentation-edits.json'], cwd=root))
assert doc == old, 'Main content changed since the frozen candidate'
package = root / 'content/pilot-2026-12-24/finish-empty'
media = json.loads((package / 'release.json').read_text(encoding='utf-8'))
ids = ['C-ddaf33da-1f4d-5c89-a43b-6a3653c1e6b3', 'C-8b625ad7-d90d-5367-a3a1-b5c55dc96031',
       'C-3398c474-79c1-5899-86b0-cb361f12b130', 'C-611a4a8c-f423-5f57-b22a-dd9e4225a110']
cues = [
    'Здесь показана чистовая «Оптимум 3.5» на примере Пригорода. Сначала посмотрите на пустую комнату и ее отделку. Затем контуром добавим кухню, устроим гостиную и выберем место для кровати. Какую мебель вы хотели бы взять с собой, а какую подобрать заново?',
    'В предчистовой отделке показаны подготовленные поверхности. Сначала наметим кухню, затем спальню и место для техники в санузле. Финишные покрытия и мебель выбираем под свой ремонт. Какой результат вы хотите получить к переезду?',
    'Пустое пространство позволяет начать с вашего сценария жизни. Нарисуем место для встреч за общим столом и отдельную зону сна. После планировки можно считать объем работ, материалы и бюджет ремонта.'
]
proofs = [
    'Исходные визуализации чистовой «Оптимум 3.5» предоставлены на примере проекта Пригород. В ролике выбраны пустые ракурсы кухни, гостиной и спальни. Кухонный гарнитур, техника, диван, кровать и другие белые контуры — идея обустройства; они не входят автоматически в отделку. Комплектацию Эко Бунино описывают материалы выбранного предложения.',
    'Предоставленные рендеры предчистовой отделки показывают подготовленные поверхности и электрические точки. Финишные покрытия выбираются для ремонта. Белые контуры кухни, кровати и стиральной машины показывают возможное обустройство, а не включенную мебель или подтвержденные размеры расстановки.',
    'Предоставленные рендеры помещений без отделки. Белые контуры стола, стульев и кровати показывают возможные зоны будущего интерьера. Для сравнения вариантов учитываем цену квартиры, объем и бюджет ремонта, срок переезда.'
]
chapters = ['00:00 Кухня по своему вкусу\n00:08 Будущая гостиная\n00:16 Место для кровати',
            '00:00 Проект кухни\n00:08 Спальня\n00:16 Техника в санузле',
            '00:00 Место для встреч\n00:08 Зона сна']
changed = []
for i, (scene, item) in enumerate(zip(ids, media)):
    payload = (root / item['path']).read_bytes()
    assert hashlib.sha256(payload).hexdigest() == item['sha256']
    definition = '$slide:' + scene
    original = doc['scenes'][definition]['images']['hero']['src']
    old_key = json.dumps(['eko-bunino', scene, 'brand', '', 0, original], separators=(',', ':'))
    assert old_key in doc['scenes'], ('Missing exact active frame', old_key)
    frame = copy.deepcopy(doc['scenes'][old_key])
    frame['images']['hero'] = {'src': item['path'], 'kind': 'video', 'fit': 'contain', 'muted': True, 'loop': False}
    frame['fields'].update({'intro': '', 'context': '', 'route-review': 'v1', 'video-autostart-delay-ms': '0'})
    if i < 3:
        frame['fields'].update({'manager-cue': cues[i], 'manager-cue-proof': proofs[i], 'media-chapters-hero': chapters[i]})
        if i == 0:
            frame['fields']['title'] = 'Чистовая «Оптимум 3.5» · пример Пригорода'
    else:
        # Seek after the existing ten-frame crossfade, not to the previous plan's tail.
        frame['fields']['media-chapters-hero'] = '00:00 Студия · 23,5 м²\n00:19 1-комнатная · 32,8 м²\n00:37 2-комнатная · 53,8 м²\n00:55 3-комнатная · 78,8 м²'
    frame.update({'objects': [], 'positions': {}, 'captions': []})
    doc['scenes'][definition] = copy.deepcopy(frame)
    new_key = json.dumps(['eko-bunino', scene, 'brand', '', 0, item['path']], separators=(',', ':'))
    assert new_key not in doc['scenes']
    doc['scenes'][new_key] = frame
    changed.append({'scene': scene, 'definitionKey': definition, 'beforeDefinition': old['scenes'][definition],
                    'retainedPriorFrameKey': old_key, 'newFrameKey': new_key, 'media': item})
doc['revision'] = str(uuid.uuid4())
doc['updatedAt'] = datetime.now(timezone.utc).isoformat()
assert doc['layout'] == old['layout']
for key, value in old['scenes'].items():
    if key not in ['$slide:' + scene for scene in ids]:
        assert doc['scenes'][key] == value, key
for name in ['presentation-edits.json', 'outputs/eco-bunino-hugo/static/presentation-edits.json']:
    (root / name).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(package / 'replacement.json').write_text(json.dumps({'base': base, 'revision': doc['revision'], 'changes': changed}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Installed four movies; all prior frame records, graphs and other scene definitions retained.', doc['revision'])
