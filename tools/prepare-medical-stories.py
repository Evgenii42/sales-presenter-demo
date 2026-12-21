"""Prepare two medical-life storyboards and static layers, never presentation edits or video."""
import copy, hashlib, json, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEST = ROOT / 'content/meeting-2026-12-16/infrastructure-stories'
OUT = ROOT / 'outputs/infrastructure-films-2026-12-18'
DEST.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
doc = json.loads((ROOT / 'presentation-edits.json').read_text(encoding='utf-8'))
records = {json.loads(k)[1]: (k, v) for k, v in doc['scenes'].items() if k.startswith('[') and json.loads(k)[2] == 'brand'}
forest = 'media/brand/photo-36380eb4e973ec004fe9.webp'
boulevard = 'media/brand/photo-186880ad16c9ba94884e.webp'
facade = 'media/editor/1ebe8e63-f745-4e16-8de9-2353325beab4.webp'
walking = 'media/brand/photo-c560fa0d8451f8f213c7.webp'
pharmacy = 'media/infrastructure-pharmacy.webp'
clinic = 'content/meeting-2026-12-16/infrastructure-stories/medical-sources/clinic-hall-source.jpg'
reception = 'content/meeting-2026-12-16/infrastructure-stories/medical-sources/clinic-reception-source.jpg'
sources = {
    'pharmacy': 'https://gorzdrav.org/apteki/5699/',
    'clinic': 'https://pt.mos.ru/poliklinika/struktura/gbuz-troitskaya-gorodskaya-bolnitsa-dzm-filial-2/',
    'booking': 'https://pt.mos.ru/lechenie/pravila-zapisi-na-priem/',
    'mmkc': 'https://mmccdzm.ru/units/outpatient/',
    'mmkcContacts': 'https://mmccdzm.ru/contacts/',
    'knowledge': 'content/brand-2026-12-01/sources/knowledge-base.md:377',
}
asset_roles = {
    forest: 'Real project source photo, identified by brand manifest. Not a medical facility.',
    boulevard: 'Real project source photo, identified by brand manifest. Not a route map.',
    facade: 'Author-selected actual project storefront image: coffee and parcel pickup. Does NOT depict a verified pharmacy storefront.',
    walking: 'Real project courtyard path/benches/giraffe sculpture per source manifest. Not an asserted route to the named pharmacy.',
    pharmacy: 'Existing general pharmacy life illustration. NOT a photograph of Gor zdrav 2473 or any named provider.',
    clinic: 'Actual exterior photo linked by official current clinic branch-2 page, original filename 1k.jpg, 500x333. No new building generation.',
    reception: 'Actual reception photo linked by official current clinic branch-2 page, original filename 2k.jpg, 500x333.',
}

def scene(id, seconds, caption, fact, photos, evidence, tag='', treatment='cover'):
    return {'id': id, 'seconds': seconds, 'frames': seconds * 25, 'caption': caption,
            'projectLink': fact, 'photos': photos, 'tag': tag, 'evidence': [sources[x] for x in evidence],
            'treatment': treatment, 'practicalPurpose': '', 'sourceEvidence': []}

films = [
    {'id': 'medical-everyday', 'targetScene': 'E04.1', 'title': 'Аптечные дела рядом с домом',
     'need': 'Повседневные аптечные покупки',
     'managerCopy': 'В Эко Бунино работают аптеки на первых этажах. Например, официальный сайт Горздрава указывает аптеку №2473 на проспекте Куприна, 34/2. Насколько для вас важны такие дела по пути домой? Покажите короткий ролик, затем выберите нужный адрес на карте и посмотрите путь от рассматриваемого корпуса. Изображение внутри аптеки иллюстрирует ситуацию, а не конкретный филиал. Наличие товара и актуальные часы клиент проверяет у аптеки; менеджер не рекомендует лекарства.',
     'scenes': [
        scene('evening', 4, 'Зайти по делу. Вернуться к своему вечеру.', 'Аптеки уже работают на первых этажах Эко Бунино', [boulevard], ['knowledge']),
        scene('pharmacy', 6, 'Аптека на проспекте Куприна', 'Горздрав №2473: проспект Куприна, 34/2', [forest, pharmacy], ['pharmacy'], 'Слева - Эко Бунино; справа - иллюстрация посещения', 'pharmacy-card'),
        scene('route', 6, 'Удобно ли зайти по пути домой?', 'Проверим путь от выбранного корпуса Эко Бунино', [walking, boulevard], ['pharmacy', 'knowledge']),
        scene('choose', 4, 'Какие дела вы хотите решать рядом?', 'Учтем важные сервисы при выборе квартиры', [boulevard, walking, forest], ['knowledge']),
     ]},
    {'id': 'medical-visit', 'targetScene': 'E04.2', 'title': 'Плановый прием: знать адрес и путь',
     'need': 'Поликлиника и медицинские учреждения',
     'managerCopy': 'Если важен путь на плановый прием, рассмотрим конкретное учреждение. В Коммунарке работает филиал №2 Поликлиники Троицкая на Фитаревской, 27с1: на официальной странице описаны взрослое и детское отделения. ММКЦ Коммунарка - другая организация: его амбулаторный корпус расположен на Сосенском Стане, 8с1, корпус 5. Уточните, какое учреждение и услуга нужны клиенту, затем проверьте запись, документы и вход на официальном сайте и постройте маршрут от выбранного корпуса. Покупка квартиры не означает автоматическое прикрепление или прием без записи; не обещайте доступность услуги, бесплатность или отсутствие очередей.',
     'scenes': [
        scene('plans', 4, 'Визит к врачу - в своем расписании', 'Из Эко Бунино - к нужному вам учреждению', [boulevard], ['clinic']),
        scene('clinic', 6, 'Поликлиника в Коммунарке', 'Филиал №2: Фитаревская, 27с1', [clinic, reception], ['clinic'], 'Поликлиника Троицкая · филиал 2', 'clinic-cards'),
        scene('before', 6, 'Запись, адрес и вход - до выхода из дома', 'Маршрут на Фитаревскую, 27с1 проверим от вашего корпуса', [reception], ['booking', 'clinic'], 'Филиал №2 Поликлиники Троицкая', 'single-card'),
        scene('choose', 4, 'Важен удобный путь на прием?', 'Сравним маршрут от выбранного корпуса Эко Бунино', [forest, clinic, reception], ['clinic'], '', 'final-cards'),
     ]},
]
manifest = json.loads((ROOT / 'content/brand-2026-12-01/manifest.json').read_text(encoding='utf-8'))
by_path = {p['path']: p for p in manifest['photographs']}
font = ROOT / 'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Medium.otf'
f = ImageFont.truetype(str(font), 36); small = ImageFont.truetype(str(font), 25); label = ImageFont.truetype(str(font), 21)

def metadata(path):
    p = ROOT / path
    with Image.open(p) as im: dims = list(im.size)
    return {'path': path, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'dimensions': dims,
            'role': asset_roles[path], 'projectSourceManifest': by_path.get(path, {}).get('sources', []),
            'sourceUrl': 'https://pt.mos.ru/upload/img/' + ('1k.jpg' if path == clinic else '2k.jpg') if path in [clinic, reception] else None}

def framed(photo, path, box):
    # Keep modest official originals legible instead of full-width enlargement.
    x, y, w, h = box
    im = Image.open(ROOT / path).convert('RGB'); im.thumbnail((w, h), Image.Resampling.LANCZOS)
    photo.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))

for film in films:
    folder = DEST / film['id']; folder.mkdir(exist_ok=True)
    film['durationSeconds'] = sum(s['seconds'] for s in film['scenes']); film['frames'] = film['durationSeconds'] * 25
    film['sourceRecordKey'], original = records[film['targetScene']]
    film['originalRecord'] = copy.deepcopy(original)
    film['originalRecordSha256'] = hashlib.sha256(json.dumps(original, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    film['evidenceCheckedOn'] = '2026-12-18'
    film['managerOnlyLimits'] = 'No medical advice. Confirm provider, appointment/attachment, unit, entry, service availability, timetable and actual route separately. No universal minutes, automatically granted attachment or guaranteed free access. Static frames are sources, not rendered film acceptance.'
    for s in film['scenes']:
        photo = Image.new('RGB', (1536, 746), '#172e58')
        if s['treatment'] == 'pharmacy-card':
            photo.paste(ImageOps.fit(Image.open(ROOT / forest).convert('RGB'), (744, 746), Image.Resampling.LANCZOS), (0, 0))
            photo.paste(ImageOps.fit(Image.open(ROOT / pharmacy).convert('RGB'), (780, 746), Image.Resampling.LANCZOS), (756, 0))
            pd = ImageDraw.Draw(photo)
            pd.rounded_rectangle((40, 310, 700, 485), radius=20, fill='#172e58')
            pd.text((66, 340), 'Горздрав №2473', font=f, fill='white')
            pd.text((66, 400), 'Проспект Куприна, 34/2', font=small, fill='white')
        elif s['treatment'] == 'clinic-cards':
            framed(photo, clinic, (150, 140, 540, 360)); framed(photo, reception, (840, 140, 540, 360))
        elif s['treatment'] == 'single-card':
            bg = ImageOps.fit(Image.open(ROOT / boulevard).convert('RGB'), (1536, 746), Image.Resampling.LANCZOS)
            photo = Image.blend(bg, photo, 0.6); framed(photo, reception, (485, 130, 566, 377))
        elif s['treatment'] == 'final-cards':
            photo.paste(ImageOps.fit(Image.open(ROOT / forest).convert('RGB'), (744, 746), Image.Resampling.LANCZOS), (0, 0))
            framed(photo, clinic, (775, 55, 350, 240)); framed(photo, reception, (1150, 270, 350, 240))
        else:
            n = len(s['photos']); gap = 12; w = (1536 - gap * (n - 1)) // n
            for j, p in enumerate(s['photos']):
                photo.paste(ImageOps.fit(Image.open(ROOT / p).convert('RGB'), (w, 746), Image.Resampling.LANCZOS), (j * (w + gap), 0))
        layer = Image.new('RGBA', (1536, 746)); d = ImageDraw.Draw(layer)
        for y in range(500, 746): d.line((0, y, 1536, y), fill=(8, 28, 53, int(230 * (y - 500) / 246)))
        assert d.textlength(s['caption'], font=f) < 1425, s['caption']
        assert d.textlength(s['projectLink'], font=small) < 1425, s['projectLink']
        assert 'ё' not in s['caption'] + s['projectLink'] and '—' not in s['caption'] + s['projectLink']
        d.text((52, 620), s['caption'], font=f, fill='white'); d.text((52, 682), s['projectLink'], font=small, fill='white')
        if s['tag']:
            tw = d.textlength(s['tag'], font=label); d.rounded_rectangle((28, 26, tw + 56, 70), radius=12, fill=(8, 28, 53, 225)); d.text((42, 36), s['tag'], font=label, fill='white')
        for key, im in [('preparedPhoto', photo), ('captionLayer', layer), ('preview', Image.alpha_composite(photo.convert('RGBA'), layer).convert('RGB'))]:
            path = folder / (s['id'] + '-' + key + '-medical-product.png'); im.save(path); s[key] = path.relative_to(ROOT).as_posix()
        s['sourceMetadata'] = [metadata(p) for p in s['photos']]
        s['sourceEvidence'] = [{'assertion': s['projectLink'], 'source': u, 'checkedOn': '2026-12-18'} for u in s['evidence']]
        s['practicalPurpose'] = {'evening': 'Connect actual first-floor services to the everyday evening.', 'pharmacy': 'Identify a real official pharmacy address; distinguish life illustration.', 'route': 'Ask for the actual building and journey instead of invented minutes.', 'plans': 'Present the healthcare journey as part of life, without outcome promises.', 'clinic': 'Locate an existing municipal provider using actual official photos.', 'before': 'Prevent confusion between municipal polyclinic and clinical center.', 'choose': 'Move from life criterion to choosing a suitable building/apartment.'}[s['id']]

data = {'status': 'prepared_not_rendered', 'width': 1536, 'height': 746, 'fps': 25,
        'scope': 'stage five only; two medical stories; school/daycare originals untouched',
        'motion': 'Native Resolve. Photos may move gently; caption layer fixed. No baked motion here.',
        'naming': 'Every PNG ends in nonnumeric words medical-product to prevent Fusion sequence detection and distinguish the final product captions from earlier cache entries.',
        'sources': sources, 'baseRevision': doc['revision'], 'films': films}
(DEST / 'medical-plan.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
sheet = Image.new('RGB', (1536, 4 * 395), 'white'); sd = ImageDraw.Draw(sheet)
for col, film in enumerate(films):
    for row, s in enumerate(film['scenes']):
        x = col * 768; y = row * 395; im = Image.open(ROOT / s['preview']); im.thumbnail((768, 373)); sheet.paste(im, (x, y)); sd.text((x + 5, y + 375), film['id'] + ' ' + str(s['seconds']) + 's', fill='black')
sheet.save(OUT / 'medical-contact.jpg', quality=94)
prompt = {'status': 'DEFERRED_GPU_USED_BY_WAN_NOT_REVIEWED', 'model': 'gemma4-local-review',
          'instruction': 'First local Gemma text-only review, no score. Review these two 20s films: four scenes 4/6/6/4sec, fixed captions and practical real-estate life connection. Flag only factual overclaim, confusing organization/photo identity, unreadable caption amount, missing action or weak sales transition. Pharmacy image is explicitly an illustration, actual pharmacy address verified. Clinic photos are actual branch-2 site images. No guarantee of free care/attachment/queues/travel minutes. Text review cannot validate final video or motion. Return blockers and concrete edits in <=200 words.',
          'films': [{k: v for k, v in x.items() if k not in ['originalRecord']} for x in films]}
(OUT / 'gemma-medical-review-request-pending.json').write_text(json.dumps(prompt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Prepared', [(x['id'], x['targetScene'], x['durationSeconds']) for x in films])
