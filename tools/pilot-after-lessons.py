"""Guarded main-only replacement; preserve complete original records and graph."""
import copy
import json
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = '6020b46b8e480fe332acd9b2c5238b03d9cbbd49'
doc = json.loads((root / 'presentation-edits.json').read_text(encoding='utf-8'))
old = json.loads(subprocess.check_output(['git', 'show', base + ':presentation-edits.json'], cwd=root))
assert doc == old, 'Main content changed since the reviewed baseline'
ids = ['E01.4', 'C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d', 'E01.5',
       'C-37b672ba-1e3c-4c7f-a868-d5c5ad8afdfb', 'E01.6',
       'C-8db79db0-270e-424c-beaf-d1e64ae5c145']
key = '["eko-bunino","E01.4","brand","",0,"media/infrastructure-clubs.webp"]'
record = doc['scenes'][key]
fields = record['fields']
for name in list(fields):
    if name.startswith('slide-meta-'):
        fields[name] = ''
fields.update({
    'title': 'После уроков: занятия и прогулки', 'intro': '', 'context': '',
    'manager-cue-title': 'После уроков: занятия и прогулки',
    'manager-cue': 'После школы можно заняться творчеством дома, выйти поиграть в футбол или пойти на каток. Для любимой секции можно рассмотреть и соседние районы — Коммунарку и Южное Бутово. А на выходных выбрать прогулку всей семьей. Какие занятия хочется сохранить после переезда?',
    'manager-cue-proof': '• В «Альфе» есть хореографический класс, мастерская живописи, робототехника и оборудование для 3D-печати.\n• На территории образовательного комплекса — футбольное поле, беговые дорожки и игровые площадки; в квартале — дворовые тренажеры.\n• «Самолет Арена»: около 4 000 м², ледовое поле — 1 800 м². Есть школа фигурного катания, хоккейные тренировки, массовое катание, прокат и заточка коньков, раздевалки и кафе.\n• № 971 до метро «Коммунарка» — от 15 минут; № 917 до «Бунинской аллеи» — от 15 минут, без подхода и ожидания. Бутовская линия соединяется с Серпуховско-Тимирязевской на «Улице Старокачаловской».',
    'manager-cue-action': 'Еще идеи для выходных: в «Мореоне» на Голубинской улице, 16, работают аквапарк и термы. В Остафьеве — музей и усадебный парк. В квартале можно выбрать сеанс массового катания с прокатом коньков.',
    'manager-cue-action-display': 'collapsed', 'route-review': 'v1',
    'video-autostart-delay-ms': '0',
    'media-chapters-hero': '00:00 Занятия дома\n00:06 Футбол во дворе\n00:10 Первые шаги на льду\n00:16 Качели после прогулки\n00:20 Секции в соседнем районе\n00:27 Выходной у пруда\n00:32 Все в одном квартале'
})
record.update({'objects': [], 'positions': {}, 'captions': [], 'images': {'hero': {
    'src': 'media/editor/3b9255d9-c366-4ad7-a87e-45d3e739bfef.webm', 'fit': 'contain',
    'kind': 'video', 'muted': True, 'loop': False}}})
for scene in ids[1:]:
    if scene not in doc['layout']['skipped-slides']:
        doc['layout']['skipped-slides'].append(scene)
# Preserve the reachable authored graph; skipped nodes transparently retain its exit.
# Cutting E01.4's edge would orphan archived nodes and fail the graph validator.
doc['revision'] = str(uuid.uuid4())
doc['updatedAt'] = datetime.now(timezone.utc).isoformat()
ledger = {'baseline': base, 'scenes': {k: v for k, v in old['scenes'].items()
          if any(scene in k for scene in ids)}, 'layout': copy.deepcopy(old['layout']),
          'newRevision': doc['revision'], 'newFrame': record}
out = root / 'content/pilot-2026-12-24/after-lessons'
out.mkdir(parents=True, exist_ok=True)
(out / 'replacement.json').write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for path in ['presentation-edits.json', 'outputs/eco-bunino-hugo/static/presentation-edits.json']:
    (root / path).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Applied only E01.4 and five skip flags; original graph retained:', doc['revision'])
