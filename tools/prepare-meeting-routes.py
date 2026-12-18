"""Connect the supplied route videos and apply the meeting's fourth-stage flow."""
import copy, datetime, hashlib, json, os, pathlib, subprocess, sys, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/meeting-routes-2026-12-18'
OUT.mkdir(parents=True, exist_ok=True)

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8')

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def parts(key):
    try:
        value = json.loads(key)
        return value if isinstance(value, list) and len(value) >= 6 else None
    except ValueError:
        return None

sha = git('rev-parse', 'origin/main').strip()
old = json.loads(git('show', sha + ':presentation-edits.json'))
assert old == json.loads((ROOT / 'presentation-edits.json').read_text(encoding='utf-8')), 'Refresh and preserve current main first'
doc = copy.deepcopy(old)
registry = json.loads((ROOT / 'workspace-registry.json').read_text(encoding='utf-8'))
sources = {'final': {'sha': sha, 'path': 'presentation-edits.json'}}
for name in ['nikitas', 'marial']:
    author = next(w for w in registry['workspaces'] if w['id'] == name)
    sources[name] = {'sha': git('rev-parse', 'origin/' + author['ref']).strip(), 'path': author['path']}

def records(ident):
    return [(key, value) for key, value in doc['scenes'].items() if (p := parts(key)) and p[0] == 'eko-bunino' and p[1] == ident and p[2] == 'brand']

def first(ident):
    return next((key, value) for key, value in records(ident) if parts(key)[4] == 0)

manifest = json.loads((ROOT / 'content/meeting-2026-12-16/manifest.json').read_text(encoding='utf-8'))
media = []
for i, ident in enumerate(['U05', 'T01.1', 'T02.1']):
    source = next(f for f in manifest['files'] if f['sourceName'].startswith(f'{i+1:02} ') and f['sourceName'].endswith('.webm'))
    path = ROOT / 'content/meeting-2026-12-16' / source['path']
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256']
    dest = 'media/editor/' + str(uuid.uuid5(uuid.NAMESPACE_URL, source['sha256'])) + '.webm'
    if (ROOT / dest).exists():
        assert (ROOT / dest).read_bytes() == data
    else:
        (ROOT / dest).write_bytes(data)
    media.append({'scene': ident, 'source': 'content/meeting-2026-12-16/' + source['path'], 'src': dest, 'sha256': source['sha256'], 'bytes': len(data), 'duration': [11,14,13][i]})

# The still is an exact supplied-video frame, not a newly invented road scheme.
sys.path.insert(0, str(pathlib.Path(os.environ['TEMP']) / 'samolet-video-audit-deps'))
import imageio_ffmpeg
still = 'media/editor/' + str(uuid.uuid5(uuid.NAMESPACE_URL, media[2]['sha256'] + ':12s:webp')) + '.webp'
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-v', 'error', '-y', '-ss', '12', '-i', str(ROOT / media[2]['src']), '-frames:v', '1', '-c:v', 'libwebp', '-quality', '90', str(ROOT / still)], check=True)
media.append({'scene': 'T02.2', 'source': media[2]['source'], 'sourceTimestamp': 12, 'src': still, 'sha256': hashlib.sha256((ROOT / still).read_bytes()).hexdigest()})

changed = set()
for item in media:
    ident = item['scene']
    _, base = first(ident)
    value = copy.deepcopy(base)
    fields = value['fields']
    fields['manager-archive-route-proof'] = fields.get('manager-cue-proof', '')
    # Existing photograph captions/coordinates cannot be placed over a different map.
    value['objects'] = []
    value['captions'] = []
    value['positions'] = {}
    for key in list(fields):
        if key.startswith(('slide-meta-', 'overlay-layer-')):
            del fields[key]
    fields['intro'] = ''
    fields['context'] = ''
    value['images'] = {'hero': {'src': item['src'], 'fit': 'contain'}}
    if item['src'].endswith('.webm'):
        value['images']['hero'].update(kind='video', muted=True, loop=False)
    if ident == 'U05':
        fields.update(title='Дорога в будни', intro='Из Эко Бунино можно выбирать разные пути в город.', **{
            'manager-cue': 'Из Эко Бунино можно выбирать разные пути в город. На машине посмотрим выезды и дороги, на общественном транспорте — остановки и путь к метро. Как вы обычно добираетесь?',
            'manager-cue-title': 'Дорога в будни',
            'manager-cue-action': 'Покажите общий обзор, затем подтвердите привычный способ поездки. Можно выбрать оба: истории пройдут последовательно и вернутся к общему итогу. Личный адрес и остальные потребности сохраняются в запросе.',
            'manager-cue-proof': 'Обзор связывает квартал с метро и выездом к МКАД. «Сосенки» отмечены как перспектива, а не работающая станция. Для личного маршрута уточните корпус, адрес и время поездки; карта доступна сразу, отдельного обязательного экрана для нее нет.'})
    elif ident == 'T01.1':
        fields.update(**{
            'manager-cue': 'Сначала посмотрим, как пройти к остановкам и куда идут автобусы. Затем — путь к метро по экотропе. Какой из этих маршрутов подходит для ваших поездок?',
            'manager-cue-proof': 'В ролике сначала показаны подходы к остановкам 971 и 917, затем направления к метро и экотропа. На финале можно остановиться и обсудить подходящий путь. Время в ролике ориентировочное: например, до «Бунинской аллеи» указано 16 минут, в PDF от 16 ноября — 20–22. Личную поездку проверяем на карте целиком, с подходом и ожиданием.'})
    elif ident == 'T02.1':
        fields.update(**{
            'manager-cue': 'На машине можно выехать на проспект Куприна и Калужское шоссе. Покажу действующий выезд и дороги, которые только проектируются. Затем проверим вашу поездку в привычное время.',
            'manager-cue-proof': 'В ролике действующий выезд показан сплошной линией, проектируемые дороги — пунктиром. Не обещайте будущие выезды как доступные сегодня. На видео до МКАД указано около 10 минут, в PDF от 16 ноября — 15; это не подтвержденный расчет для адреса клиента. Откройте карту, выберите корпус и обычное время выезда.'})
        intro_id = 'C-9801a55d-1994-5211-9bf4-36ab9405d2b1'
        fields['manager-archive-auto-intro'] = first(intro_id)[1]['fields'].get('manager-cue', '')
    elif ident == 'T02.2':
        fields.update(intro='Пунктиром показаны проектируемые дороги. Для сегодняшних поездок ориентируемся на действующие выезды.', **{
            'manager-cue-proof': 'Этот план — финальный кадр переданного автомобильного ролика. Сплошная линия показывает действующий путь, пунктир — проектируемые дороги. План не подтверждает открытие или срок строительства участка. Текущий маршрут клиента проверяем отдельно по карте.'})
    for key, _ in records(ident):
        doc['scenes'][key] = copy.deepcopy(value)
        changed.add(key)

morning = 'C-22011da3-ab2e-403f-b854-d548a013ab38'
wayhome = 'C-183f44b0-a1ad-4bcd-b049-608e721403da'
removed = ['C-790df492-b65b-504d-aaa4-b4586c612ae8', 'C-9801a55d-1994-5211-9bf4-36ab9405d2b1', 'U06']
screen = doc['scenes']['$screen:U05']['fields']
screen['next-1'] = 'T01.1'
screen['next-2'] = 'T02.1'
for key in list(screen):
    if key.endswith('-3'):
        del screen[key]
changed.add('$screen:U05')
# Keep the useful morning question on the existing morning slide, rather than losing it.
doc['scenes']['$slide:' + morning]['fields'].update(copy.deepcopy(old['scenes']['$screen:U06']['fields']))
changed.add('$slide:' + morning)
links = ['U05|T01.1|answer1', 'U05|T02.1|answer2']
for chain in [['T01.1','T01.2','T01.3',morning], ['T02.1','T02.2','T02.3','T02.4','T02.5','T02.6',morning], [morning,wayhome,'U07']]:
    links.extend(a + '|' + b + '|any' for a,b in zip(chain, chain[1:]))
doc['layout']['route-links'] = links
doc['layout']['skipped-slides'] = list(dict.fromkeys([*old['layout'].get('skipped-slides', []), *removed]))

stage_ids = {'U05','U06',morning,wayhome,*removed,*['T01.'+str(i) for i in range(1,4)],*['T02.'+str(i) for i in range(1,7)]}
for key, value in doc['scenes'].items():
    p = parts(key)
    if p and p[1] in stage_ids and p[1] not in removed:
        value['fields']['manager-cue-action-display'] = 'collapsed'
        changed.add(key)

doc.update(revision=str(uuid.uuid4()), updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
for key in set(old['scenes']) | set(doc['scenes']):
    if key not in changed:
        assert old['scenes'].get(key) == doc['scenes'].get(key), key
for key in set(old['layout']) | set(doc['layout']):
    if key not in ['route-links','skipped-slides']:
        assert old['layout'].get(key) == doc['layout'].get(key), key
save('final-before.json', old)
save('candidate.json', doc)
save('change.json', {'sources': sources, 'media': media, 'changedKeys': sorted(changed), 'skipped': removed, 'links': links, 'morning': morning, 'wayhome': wayhome, 'preserved': ['stages 1–3 and 5–10', 'author refs and base snapshots', 'retired slide records', 'map controls and private meeting storage']})
(ROOT / 'presentation-edits.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'changedRecords':len(changed), 'media':len(media), 'revision':doc['revision']}, ensure_ascii=False))
