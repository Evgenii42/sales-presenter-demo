"""Scoped, repeatable merge from the immutable published author snapshots."""
import copy, hashlib, json, re, subprocess, uuid
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/merged-infrastructure-2026-12-16'
sources = json.loads((OUT / 'sources.json').read_text(encoding='utf-8'))
doc = json.loads((ROOT / 'presentation-edits.json').read_text(encoding='utf-8'))
before = copy.deepcopy(doc)
def scene_id(key):
    try: return json.loads(key)[1]
    except (ValueError, TypeError): return key.split(':', 1)[-1]
def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
def active_key(sid, src, accent=0):
    return json.dumps(['eko-bunino', sid, 'brand', '', accent, src], ensure_ascii=False, separators=(',', ':'))

maria_custom = ['C-2f02afe5-ab06-495c-b426-e67fdc190aa3', 'C-8db79db0-270e-424c-beaf-d1e64ae5c145']
intros = ['C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65', 'C-f9506daf-e28b-57df-9c15-0d336f3ba34a', 'C-714bba27-6e70-51c0-9ee5-5127d06ad08a', 'C-28478cb9-c68b-5efe-b2ea-617bc1c3b184']
records, provenance = {}, {}
for key, value in sources['marial']['doc']['scenes'].items():
    sid = scene_id(key)
    if sid in ['U07', 'U07R', *maria_custom] or re.fullmatch(r'E0[1-4]\.\d+', sid):
        records[key] = copy.deepcopy(value)
        provenance[key] = 'marial'
        # Definitions reflect the completed slide, rather than the old placeholder.
        if key.startswith('$slide:'):
            authored = next(r for k, r in sources['marial']['doc']['scenes'].items() if k.startswith('[') and scene_id(k) == sid)
            records[key]['fields']['title'] = authored['fields']['title'].strip()

# Hide obsolete author working markers without losing their original records.
skipped = set(sources['marial']['doc'].get('skipped', []))
raw_skip = sources['marial']['doc'].get('layout', {}).get('skipped-slides', [])
if isinstance(raw_skip, str): raw_skip = json.loads(raw_skip)
skipped.update(x for x in raw_skip if re.fullmatch(r'E0[1-4]\.\d+', x))
for key, record in records.items():
    if 'УДАЛИТЬ' in record.get('fields', {}).get('title', ''):
        skipped.add(scene_id(key))

intro_copy = [
    ('Для детей', 'Посмотрим, как устроить учебу и занятия ребенка рядом с домом: школа, детский сад, кружки и семейный досуг.', 'Уточните возраст ребенка и интересующие занятия. Покажите школу, сад и кружки; условия приема проверяйте отдельно.', 'В материалах авторов указаны открытая школа на 825 мест и три работающих детских сада. Прием и наличие мест уточняются в учреждении; покупка квартиры не гарантирует зачисление.'),
    ('Спорт и прогулки', 'Пробежка у леса, тренировка или вечер на льду. Посмотрим, какие занятия можно включить в свою неделю.', 'Уточните привычный вид активности. Покажите лес, фитнес и арену; далее выбранная история продолжится по порядку.', 'Лесные маршруты, фитнес и ледовая арена представлены в материалах бренда. Расписание, доступность маршрутов, стоимость и время пути проверяйте для конкретного адреса.'),
    ('Магазины, сервисы и работа дома', 'Продукты, кофе и получение заказов можно вписать между делами. Если работаете дома, посмотрим и места для переключения после рабочего дня.', 'Начните с привычных покупок и сервисов. О работе дома говорите, если клиент подтвердил этот сценарий; наличие интересующего сервиса проверяйте на карте.', 'Материалы авторов показывают коммерцию и пункты выдачи на первых этажах, торговые центры в окружении и возможности для отдыха. Это обзор района, а не обещание конкретного состава арендаторов.'),
    ('Здоровье и повседневные дела', 'Посмотрим аптеки и медицинские учреждения, места для прогулок и общения. Выберем то, чем будете пользоваться вы или ваши близкие.', 'Уточните, какие учреждения и услуги важны. Возраст и цель покупки не предполагайте; маршрут и порядок обращения проверяйте отдельно.', 'В материалах есть аптеки и стоматология в квартале, центр «Коммунарка» и социальные сервисы в окружении. Профиль приема, прикрепление, доступность и маршрут требуют отдельной проверки.'),
]
for i, sid in enumerate(intros):
    for key, value in sources['nikitas']['doc']['scenes'].items():
        if scene_id(key) != sid: continue
        record = copy.deepcopy(value)
        title, intro, action, proof = intro_copy[i]
        record.setdefault('fields', {}).update({'title': title, 'context': '', 'intro': intro, 'needsMode': 'none', 'manager-cue': intro, 'manager-cue-action': action, 'manager-cue-proof': proof})
        records[key] = record
        provenance[key] = 'nikitas-adapted'

# Matching existing native slot semantics preserves already saved meeting answers.
choices = ['Школа и детские сады', 'Спорт и прогулки', 'Магазины и сервисы', 'Поликлиники и аптеки']
fields = {'needsMode': 'question', 'question': 'Что важно рядом с домом?', 'infer-known-needs': 'yes'}
for i, (label, sid) in enumerate(zip(choices, intros), 1):
    fields['choice-' + str(i)] = label
    fields['next-' + str(i)] = sid
records['$screen:U07'] = {'fields': fields, 'objects': [], 'images': {}}
provenance['$screen:U07'] = 'merged'

# Stable entry artwork for every answer, including the original native image aliases.
root_key = next(k for k in records if k.startswith('[') and scene_id(k) == 'U07' and json.loads(k)[4] == 0)
root_record = copy.deepcopy(records[root_key])
root_record['fields'].update({'manager-cue': 'Школа, тренировка, покупки или забота о близких. Посмотрим места, которыми вы будете пользоваться в течение недели.', 'manager-cue-action': 'Уже названные потребности отмечены. Подтвердите выбор или измените его: можно пройти несколько историй, после них будет общий итог.', 'manager-cue-proof': 'На схемах и фотографиях показаны объекты из материалов бренда. Уточняйте их текущую работу, условия посещения и маршрут от выбранного корпуса; планируемые объекты отделяйте от открытых.'})
aliases = {json.loads(k)[5] for k in records if k.startswith('[') and scene_id(k) == 'U07'}
for n in range(5):
    for src in aliases:
        k = active_key('U07', src, n)
        records[k] = copy.deepcopy(root_record)
        provenance[k] = 'marial-entry-with-nikita-choices'

# Private guidance follows the actual authored frame, not its old numeric meaning.
for key, record in records.items():
    sid = scene_id(key)
    if not key.startswith('[') or sid in ['U07', *intros] or sid in skipped: continue
    f = record.setdefault('fields', {})
    title = f.get('title', '').strip()
    f['title'] = title
    if sid == 'U07R':
        f.update({'manager-cue': 'Какие из показанных мест войдут в вашу обычную неделю? Зафиксируем главное и посмотрим, как устроены двор и окружение дома.', 'manager-cue-action': 'Подведите итог только по пройденным историям. Если остались выбранные направления, сначала завершите их; затем переходите к шестому этапу.', 'manager-cue-proof': 'Сохраненные потребности доступны в общей карточке. Конкретные маршруты, режим работы и условия посещения уточняйте по выбранному корпусу и учреждениям.'})
    else:
        # Reuse concrete brand facts in the private reference, rather than a generic source link.
        intro = f.get('intro', '').strip()
        speech = re.split(r'(?<=[.!?])\s+', intro)[0] if intro else title + '.'
        facts = [v.strip() for k, v in f.items() if k.startswith('slide-meta-') and k.endswith('-text') and v.strip()]
        reference = '\n'.join('• ' + text for text in facts) or intro.split('\n\n')[0]
        action = 'Уточните, подходит ли этот сценарий клиенту. При необходимости откройте карту и проверьте путь от выбранного корпуса.'
        caveat = 'Время пути, режим работы, стоимость и условия посещения уточняйте для выбранного объекта.'
        if re.search('школ|детск.*сад', title.lower()):
            action = 'Уточните возраст и класс ребенка, покажите расположение на изображении. Отдельно проверьте прием, места и путь от выбранного корпуса.'
            caveat = 'Планируемые учреждения отделяйте от работающих. Покупка квартиры не гарантирует зачисление; условия приема проверяются в учреждении.'
        elif re.search('здоров|помощ|аптек|медицин', title.lower()):
            action = 'Уточните, какое учреждение и профиль помощи важны. Покажите расположение и проверьте удобство пути от выбранного корпуса.'
            caveat = 'Состав специалистов, порядок обращения, прикрепление и расписание проверяются в выбранном учреждении.'
        elif re.search('шопинг|покуп|магазин|заказ|сервис|выбирать привычное', title.lower()):
            action = 'Уточните привычные покупки и сервисы. Покажите их на изображении; интересующий магазин или пункт выдачи найдите на карте.'
        elif re.search('спорт|прогул|природа|лес|увлечен|коньк|льд|вечер|побед|приключен|перезагрузка', title.lower()):
            action = 'Свяжите место с названным клиентом занятием. Уточните удобное время и формат посещения, при необходимости проверьте маршрут.'
        f.update({'manager-cue': speech, 'manager-cue-action': action, 'manager-cue-proof': reference + '\n\n' + caveat})

links = list(sources['marial']['doc']['layout']['story-links-five'])
for i, sid in enumerate(intros, 1):
    links = [e for e in links if not e.startswith('U07|E0' + str(i) + '.1|')]
    links += [f'U07|{sid}|answer{i}', f'{sid}|E0{i}.1|any']
# Keep explicit skipped nodes in the stored graph so restoring them is possible.
doc['scenes'].update(records)
doc['layout']['story-links-five'] = links
old_skips = doc['layout'].get('skipped-slides', [])
if isinstance(old_skips, str): old_skips = json.loads(old_skips)
doc['layout']['skipped-slides'] = sorted(set(old_skips) | skipped)
doc['revision'] = str(uuid.uuid4())
doc['updatedAt'] = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

assets = []
for key, record in records.items():
    for src in re.findall(r'media/editor/[a-zA-Z0-9_.-]+', json.dumps(record)):
        if any(x['path'] == src for x in assets): continue
        target = ROOT / src
        candidates = ['marial', 'nikitas'] if provenance[key].startswith('marial') else ['nikitas', 'marial']
        for owner in candidates:
            result = subprocess.run(['git', 'show', sources[owner]['sha'] + ':' + src], cwd=ROOT, capture_output=True)
            if result.returncode == 0: break
        else: raise RuntimeError('Missing source media ' + src)
        if target.exists() and target.read_bytes() != result.stdout: raise RuntimeError('Media collision ' + src)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(result.stdout)
        assets.append({'path': src, 'sha256': hashlib.sha256(result.stdout).hexdigest(), 'source': owner})

unrelated = [k for k, v in before['scenes'].items() if k not in records and doc['scenes'].get(k) != v]
assert not unrelated
dump(ROOT / 'presentation-edits.json', doc)
dump(OUT / 'change.json', {'sourceRefs': {k: {'sha': v['sha'], 'ref': v['ref']} for k, v in sources.items()}, 'records': records, 'provenance': provenance, 'intros': intros, 'mariaCustom': maria_custom, 'skipped': sorted(skipped), 'links': links, 'assets': assets, 'preservedUnrelatedRecords': len(before['scenes']) - len(set(before['scenes']) & set(records))})
print(json.dumps({'records': len(records), 'assets': len(assets), 'skipped': sorted(skipped), 'unrelatedChanges': unrelated}))
