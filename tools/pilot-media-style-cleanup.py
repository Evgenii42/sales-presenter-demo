"""Final main-only editorial/media pass, with recoverable exact before records."""
import copy
import json
import math
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = 'e29d02a2ec9a33c51cd2b7f58963e69b359f76de'
doc = json.loads((root / 'presentation-edits.json').read_text(encoding='utf-8'))
old = json.loads(subprocess.check_output(['git', 'show', base + ':presentation-edits.json'], cwd=root))
assert doc == old, 'Main content changed since the frozen candidate'
inventory = json.loads((root / 'test-results/active-main-media-after-lessons/manifest.json').read_text(encoding='utf-8'))
frames = {row['scene']: row for row in inventory['frames']}
changes = {}
infra = json.loads((root / 'content/pilot-2026-12-24/infrastructure-clean/release.json').read_text(encoding='utf-8'))
warm = json.loads((root / 'content/pilot-2026-12-24/warm-media/release.json').read_text(encoding='utf-8'))
chapter_catalog = json.loads((root / 'content/video-chapters.json').read_text(encoding='utf-8'))['chapters']

def remember(key):
    if key not in changes:
        changes[key] = copy.deepcopy(old['scenes'].get(key))

for item in infra + warm:
    key = frames[item['scene']]['frameKey']
    assert key in doc['scenes'], ('Missing exact native common frame', key)
    record = doc['scenes'][key]
    assert record['images']['hero']['src'] == frames[item['scene']]['source']
    remember(key)
    record['images']['hero'].update({'src': item['path'], 'kind': 'video', 'fit': 'contain', 'muted': True, 'loop': False})
    record['fields']['video-autostart-delay-ms'] = '0'
    if item in warm and 'media-chapters-hero' not in record['fields']:
        # UUID changes cannot depend on a tab's cached legacy filename catalogue.
        # The existing editable text format accepts whole seconds; seek after each cut.
        chapters = chapter_catalog[item['originalPath']]
        record['fields']['media-chapters-hero'] = '\n'.join(
            f'{math.ceil(time)//60:02}:{math.ceil(time)%60:02} {title}' for time, title in chapters)
    if item['scene'] == 'E04.1':
        record['fields']['media-chapters-hero'] = '00:00 Пример филиала «Горздрав»\n00:06 Подойти к стойке\n00:14 Получить заказ\n00:18 Аптека в квартале'
    if item['scene'] == 'E04.2':
        record['fields']['media-chapters-hero'] = '00:00 Поликлиника на Фитаревской\n00:08 К стойке информации\n00:16 К своему кабинету'
    # Author captions, positions and objects are preserved byte-for-byte as data.
    for prop in ['captions', 'objects', 'positions']:
        assert record.get(prop) == old['scenes'][key].get(prop)

for scene in ['P01', 'P02', 'U01', 'U05', 'T01.1', 'T01.2', 'T02.1', 'T02.2', 'B06']:
    key = frames[scene]['frameKey']
    remember(key)
    doc['scenes'][key]['fields']['intro'] = ''
    doc['scenes'][key]['fields']['context'] = ''

assert doc['layout'] == old['layout']
for key, value in old['scenes'].items():
    if key not in changes:
        assert doc['scenes'][key] == value, key
doc['revision'] = str(uuid.uuid4())
doc['updatedAt'] = datetime.now(timezone.utc).isoformat()
for name in ['presentation-edits.json', 'outputs/eco-bunino-hugo/static/presentation-edits.json']:
    (root / name).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
receipt = {'base': base, 'revision': doc['revision'], 'before': changes,
           'after': {key: doc['scenes'][key] for key in changes}, 'graphUnchanged': True}
(root / 'content/pilot-2026-12-24/infrastructure-clean/replacement.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Applied', len(changes), 'owned native frame records. Graph and other records unchanged.')
