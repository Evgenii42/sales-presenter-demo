"""One-time guarded stage-five update. Retain all other records and original media."""
import copy,datetime,hashlib,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/stage-five-transcript-2026-12-18'
patch=json.loads((OUT/'two-video-patch.json').read_text(encoding='utf-8'))
opening=json.loads((OUT/'opening-proposal.json').read_text(encoding='utf-8'))
path=ROOT/'presentation-edits.json';doc=json.loads(path.read_text(encoding='utf-8'))
assert doc['revision']==patch['baseRevision'],'Reconcile fresh user edits instead of overwriting'
assert not (OUT/'applied.json').exists(),'Do not repeat a frozen content update'
before=copy.deepcopy(doc);changed=[];media=[]
for row in patch['records']:
 record=doc['scenes'][row['key']]
 digest=hashlib.sha256(json.dumps(record,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 assert digest==row['beforeSha256'] and record==row['before']
 source=ROOT/row['source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sourceSha256']
 target=ROOT/row['delivery']
 if target.exists():assert target.read_bytes()==source.read_bytes()
 else:target.write_bytes(source.read_bytes())
 doc['scenes'][row['key']]=copy.deepcopy(row['after']);changed.append(row['key'])
 media.append({'id':row['id'],'src':row['delivery'],'seconds':row['seconds'],'sha256':row['sourceSha256']})
for key,record in doc['scenes'].items():
 if not key.startswith('['):continue
 ident=json.loads(key)
 if ident[1]!='U07' or ident[2]!='brand':continue
 f=record.setdefault('fields',{})
 f.update(opening['fields'])
 for name in opening['removeFields']:f.pop(name,None)
 f['manager-archive-meeting-intro']='Точная исходная запись сохранена в outputs/stage-five-transcript-2026-12-18/before.json.'
 changed.append(key)
assert doc['layout']==patch['layoutPatch']['before']
doc['layout']=copy.deepcopy(patch['layoutPatch']['after'])
assert all(v==doc['scenes'][k] for k,v in before['scenes'].items() if k not in changed)
assert set(doc['scenes'])==set(before['scenes'])
assert all(before['layout'][k]==doc['layout'][k] for k in before['layout'] if k not in ['story-links-five','skipped-slides'])
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(OUT/'before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
protected={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'workspaces').glob('**/*.json')}
(OUT/'protected-hashes.json').write_text(json.dumps(protected,indent=2)+'\n',encoding='utf-8')
path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'applied.json').write_text(json.dumps({'revision':doc['revision'],'baseRevision':before['revision'],'changedKeys':changed,'media':media,'layout':patch['layoutPatch']['changedEdges'],'skippedAdded':patch['layoutPatch']['newSkipped']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Applied only stage5:',doc['revision'],len(changed),'records; two original videos copied without conversion')
