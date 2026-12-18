"""Write verified medical source receipts and a non-applied graph proposal. No network/GPU calls."""
import hashlib, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/infrastructure-films-2026-12-18'; OUT.mkdir(exist_ok=True)
doc_bytes = (ROOT / 'presentation-edits.json').read_bytes(); doc = json.loads(doc_bytes)
sources = [
    {'id': 'local-pharmacy', 'url': 'https://gorzdrav.org/apteki/5699/', 'publisher': 'Official Gor zdrav pharmacy chain site', 'checkedOn': '2026-12-18', 'quotedFact': 'ГОРЗДРАВ Аптека №2473', 'facts': {'name': 'Горздрав №2473', 'addressAsPublished': 'г. Москва, п. Сосенское, пр-т Куприна, д. 34/2', 'hoursAsPublished': 'Пн-Вс с 08:00 до 22:00', 'status': 'Current operating-location page, not a future project'}, 'filmUse': 'Specific address, not travel time or medicine recommendation. Hours are manager context and not baked into film.', 'limits': 'No matching real storefront photo obtained. Illustration explicitly separated from named-provider fact. Official address punctuation 34/2 preserved; do not silently map to another building.'},
    {'id': 'municipal-clinic-two', 'url': 'https://pt.mos.ru/poliklinika/struktura/gbuz-troitskaya-gorodskaya-bolnitsa-dzm-filial-2/', 'publisher': 'ГБУЗ Поликлиника Троицкая ДЗМ', 'checkedOn': '2026-12-18', 'quotedFact': 'Филиал № 2 – Поликлиника поселка Коммунарка', 'facts': {'name': 'Поликлиника Троицкая, филиал №2', 'addressNormalized': 'Москва, Коммунарка, Фитаревская, 27с1', 'status': 'Current branch page describes adult and child outpatient departments'}, 'images': [{'url': 'https://pt.mos.ru/upload/img/1k.jpg', 'local': 'content/meeting-2026-12-16/infrastructure-stories/medical-sources/clinic-hall-source.jpg', 'actualSubject': 'Exterior aerial photo of branch 2, despite local shorthand hall'}, {'url': 'https://pt.mos.ru/upload/img/2k.jpg', 'local': 'content/meeting-2026-12-16/infrastructure-stories/medical-sources/clinic-reception-source.jpg', 'actualSubject': 'Branch 2 information desk and reception'}], 'limits': '500x333 official originals. Public source attribution is recorded; no explicit open reuse license found on source page. Do not equate public availability with an open license. No new patients or doctors generated.'},
    {'id': 'clinic-booking', 'url': 'https://pt.mos.ru/lechenie/pravila-zapisi-na-priem/', 'publisher': 'ГБУЗ Поликлиника Троицкая ДЗМ', 'checkedOn': '2026-12-18', 'quotedFact': 'через раздел Госуслуг на портале', 'facts': {'bookingChannels': ['ЕМИАС', 'mos.ru', '122', 'information desk'], 'limits': 'Page distinguishes primary self-booking from specialist/exam access. Film does not make access promises or prescribe care.'}},
    {'id': 'municipal-clinic-four', 'url': 'https://pt.mos.ru/poliklinika/kontakty/filial-4/', 'publisher': 'ГБУЗ Поликлиника Троицкая ДЗМ', 'checkedOn': '2026-12-18', 'quotedFact': 'Филиал № 4', 'facts': {'addressNormalized': 'Москва, Коммунарка, Александры Монаховой, 96к1', 'hoursAsPublished': 'Mon-Fri 08:00-20:00; Sat09:00-15:00; Sunday09:00-14:00 HOME CALLS only', 'status': 'Current contact page'}, 'filmUse': 'Alternative manager context only, not additional client text. Sunday is not represented as regular appointments.'},
    {'id': 'mmkc-outpatient', 'url': 'https://mmccdzm.ru/units/outpatient/', 'publisher': 'ММКЦ Коммунарка ДЗМ', 'checkedOn': '2026-12-18', 'quotedFact': 'На территории - корпус 5', 'facts': {'name': 'Амбулаторный корпус ММКЦ Коммунарка', 'address': 'Москва, ул. Сосенский Стан, 8с1', 'onSiteBuilding': '5', 'status': 'Current operating unit page with departments and entry/route information'}, 'filmUse': 'Manager distinguishes this clinical center from municipal polyclinic. Client text only explains they are different organizations.', 'limits': 'Unit page gives a working-time string; omitted from film because it is not the time of every service. Verify actual department, appointment, entry, accessibility and route.'},
    {'id': 'mmkc-contacts', 'url': 'https://mmccdzm.ru/contacts/', 'publisher': 'ММКЦ Коммунарка ДЗМ', 'checkedOn': '2026-12-18', 'quotedFact': 'Колл-центр работает до 20:00', 'facts': {'phone': '+7 (495) 744-07-03', 'siteMainAddress': 'ул. Сосенский Стан, д.8, п.Коммунарка,Москва'}, 'limits': 'Main organization address does not replace department/building and entrance confirmation.'},
    {'id': 'project-first-floors', 'path': 'content/brand-2026-12-01/sources/knowledge-base.md:377', 'publisher': 'User-provided project knowledge base', 'checkedOn': '2026-12-18', 'facts': {'services': 'Source lists operating pharmacies, stores, salons, cafes and parcel pickup on first floors.'}, 'limits': 'Source line305 calls MMKC a polyclinic and contains old 4.1km/bus971 route. These are NOT reused as current facts. Dentistry/labs on brand content sheet are filling prompts, not confirmed tenants. No source supports automatic medical attachment merely by buying an apartment.'},
]
for source in sources:
    for asset in source.get('images', []):
        asset['sha256'] = hashlib.sha256((ROOT / asset['local']).read_bytes()).hexdigest()
medical_ids = ['E04.1','E04.2','E04.3','C-ab341196-326b-438c-a086-362e16604eb8','E04.4','E04.5','C-d19a4ab8-0445-43f6-ac9b-0eae4f0fd066','E04.6','E04.7','E04.8']
records = {}
for key, value in doc['scenes'].items():
    if not key.startswith('['): continue
    parsed = json.loads(key)
    if parsed[1] in medical_ids and parsed[2] == 'brand': records.setdefault(parsed[1], {'key': key, 'title': value.get('fields', {}).get('title', ''), 'record': value})
targets = ['E02.1','E02.3','E03.1','E03.2','E04.1','E04.2']
edges = [x.split('|') for x in doc['layout']['story-links-five']]
reachable = {'U07'}
while True:
    fresh = reachable | {b for a,b,*_ in edges if a in reachable}
    if fresh == reachable: break
    reachable = fresh
skip_candidates = ['C-26802937-401a-4334-ad13-ceb792967849','E02.4','C-a36d4532-2166-49eb-ab1d-61593be5818d','E02.6','E02.7','E02.8','C-12af9bea-2c36-4ccb-a6fa-49ddf3b79c53','E03.4','E03.5','E03.6','E03.7','E04.3','C-ab341196-326b-438c-a086-362e16604eb8','E04.5','C-d19a4ab8-0445-43f6-ac9b-0eae4f0fd066','E04.7','E04.8']
existing = doc['layout']['skipped-slides']; after = existing + [x for x in skip_candidates if x not in existing]
def visible_chain(start, skips):
    result=[]; visited=set(); cur=start
    while cur != 'U07R':
        assert cur not in visited, ('cycle',cur)
        visited.add(cur)
        if cur not in skips: result.append(cur)
        nexts=[b for a,b,*_ in edges if a==cur]
        assert len(nexts)==1, ('not single chain',cur,nexts)
        cur=nexts[0]
    return result+['U07R']
proposal = {'status': 'PROPOSAL_ONLY_NOT_APPLIED', 'baseRevision': doc['revision'], 'beforeDocumentSha256': hashlib.sha256(doc_bytes).hexdigest(),
            'rationale': 'Six new films, two per selected category; keep supplied daycare/school originals. E04.1/E04.2 already adjacent: no graph edges need changing. No content deleted.',
            'targets': targets, 'allTargetsReachableInExistingGraph': all(x in reachable for x in targets),
            'graphEdgesUnchanged': True, 'existingSkipped': existing, 'skippedAdded': [x for x in after if x not in existing],
            'layoutAfter': {'skipped-slides': after}, 'expectedVisibleChains': {x: visible_chain(x, after) for x in ['E02.1','E03.1','E04.1']},
            'requiredBeforeApply': 'Parent approves six final films, checks current content revision, runs actual PresenterEditsModel validator on clone and two-window sequence/needs tests. This graph-only read is not runtime acceptance.',
            'preservation': 'Skip only: every old record, metadata/photo/caption position, source graph and author ref remain. Child branch and other stages untouched.'}
assert proposal['allTargetsReachableInExistingGraph']
research = {'checkedOn': '2026-12-18', 'status': 'primary_sources_researched_static_sources_prepared_not_final_video', 'scope': 'Stage five medical two-film source package only', 'baseRevision': doc['revision'], 'sources': sources, 'medicalBranchRecords': records, 'graphProposal': proposal,
            'firstGemma': 'Deferred at parent request: shared GPU reserved for Wan. Pending review prompt saved, no response fabricated.',
            'editorialFindings': ['Do not treat MMKC as attached local polyclinic.', 'Do not promise dentistry/labs inside project based on filling list.', 'Keep practical route/action and link to apartment choice.', 'Avoid age-based assumptions: pharmacy/local service questions can matter to different households.', 'Official image reuse license not identified; use is an attributed prototype source, not a claim of open licensing.']}
(OUT/'medical-context-research.json').write_text(json.dumps(research, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
(OUT/'six-film-graph-proposal.json').write_text(json.dumps(proposal, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('Medical research:', len(sources), 'sources; graph proposal:',len(proposal['skippedAdded']),'new skipped, zero edge changes')
