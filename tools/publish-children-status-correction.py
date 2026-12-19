"""Guarded follow-up for explicit user instruction: no extra visible draft labels."""
import copy,hashlib,importlib.util,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('release',ROOT/'tools/release-children-drafts.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
m=r.m;refs=r.read(r.OUT/'unlabelled-refs-before.json');assert m.refs()==refs
before=r.read(r.OUT/'unlabelled-before.json');d=r.read(r.OUT/'candidate.json');qa=r.read(r.OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
for f in r.FILMS:
 key=next(k for k in d['scenes']if r.sid(k)==f['scene']);assert d['scenes'][key]['images']['hero']['src']==f['src'];assert 'Черновик'not in d['scenes'][key]['fields']['title'];assert hashlib.sha256((ROOT/f['src']).read_bytes()).hexdigest()==f['sha256']
 a=copy.deepcopy(d['scenes'][key]);a['fields']['title']=before['scenes'][key]['fields']['title'];a['fields']['manager-cue-proof']=before['scenes'][key]['fields']['manager-cue-proof'];assert a==before['scenes'][key]
stripped=copy.deepcopy(d);stripped['scenes']=before['scenes'];stripped['revision']=before['revision'];stripped['updatedAt']=before['updatedAt'];assert stripped==before
oldgallery=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'));gallery=r.read(ROOT/'video-review-data.json');ids={f['id']for f in r.FILMS};assert gallery['current']==oldgallery['current'];assert [i for i in gallery['latest']if i['id']not in ids]==[i for i in oldgallery['latest']if i['id']not in ids]
owned=[r.DOC,r.PREFIX+r.DOC,'tools/remove-children-status.py','tools/publish-children-status-correction.py','tools/release-children-drafts.py','tools/check-children-drafts.cjs']
for n in ['video-review.js','video-review-data.json']:owned.extend([n,r.PREFIX+n])
owned.extend(p.relative_to(ROOT).as_posix()for p in r.CHANGE.rglob('*')if p.is_file())
for n in ['unlabelled-refs-before.json','unlabelled-scope-checks.json','local-checks.json','gemma-adjudication.md','REPORT.md']:owned.append((r.OUT/n).relative_to(ROOT).as_posix())
owned.extend(p.relative_to(ROOT).as_posix()for p in r.OUT.glob('local-*.jpg'))
for p in owned:
 if not p.startswith(r.PREFIX)and(ROOT/r.PREFIX/p).exists():assert(ROOT/p).read_bytes()==(ROOT/r.PREFIX/p).read_bytes()
oldrelease=r.read(r.OUT/'publication.json');r.write(r.OUT/'initial-publication.json',oldrelease)
main,author,after=r.guarded_push(refs,sorted(set(owned)),'Remove extra visible status labels from school and garden per user request')
r.write(r.OUT/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'visibleStatusLabels':False,'onlyScenes':['E01.1','E01.3'],'exactMediaAndChapters':True,'otherAuthorsUnchanged':True,'initialRelease':oldrelease,'refsBefore':refs,'refsAfter':after});print(json.dumps({'main':main,'author':author,'visibleStatusLabels':False}))
