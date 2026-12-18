"""Apply reviewed, immutable video derivatives without changing story copy or graph."""
import argparse,copy,datetime,hashlib,json,pathlib,uuid

ROOT=pathlib.Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('plan',type=pathlib.Path);args=parser.parse_args()
plan=json.loads(args.plan.read_text(encoding='utf-8'));out=ROOT/plan['receiptDirectory'];out.mkdir(parents=True,exist_ok=True)
assert not (out/'applied.json').exists(),'Reconcile the existing release instead of applying twice'
document=ROOT/'presentation-edits.json';raw=document.read_bytes();before=json.loads(raw);doc=copy.deepcopy(before)
assert before['revision']==plan['baseRevision'] and hashlib.sha256(raw).hexdigest()==plan['baseDocumentSha256'],'Reconcile newer edits first'
deltaPath=ROOT/'outputs/infrastructure-films-2026-12-18/applied-stories.json'
oldDelta=json.loads(deltaPath.read_text(encoding='utf-8'));delta=copy.deepcopy(oldDelta)
assert oldDelta['revision']==before['revision']
allowed={'E02.1','E02.3','E03.1','E03.2','E04.1','E04.2'};seen=set();changes=[]
for row in plan['replacements']:
    ident=row['id'];assert ident in allowed and ident not in seen;seen.add(ident)
    source=(ROOT/row['source']).resolve();assert source.is_relative_to(ROOT.resolve()) and source.suffix=='.webm'
    data=source.read_bytes();digest=hashlib.sha256(data).hexdigest();assert digest==row['sha256']
    previous=oldDelta['media'][ident];assert row['seconds']==previous['duration'] and row['frames']==round(row['seconds']*25)
    keys=[key for key in oldDelta['changedKeys'] if json.loads(key)[1]==ident];assert len(keys)==1
    key=keys[0];hero=doc['scenes'][key]['images']['hero'];assert hero['src']==previous['src']
    dest='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'infrastructure-reviewed-derivative:'+digest))+'.webm'
    target=ROOT/dest
    if target.exists():assert target.read_bytes()==data
    else:target.write_bytes(data)
    hero['src']=dest
    delta['media'][ident]={**previous,'src':dest,'sha256':digest}
    changes.append({'id':ident,'key':key,'before':previous['src'],'after':dest,'sha256':digest,'reason':row['reason']})
assert changes
check=copy.deepcopy(doc)
for row in changes:check['scenes'][row['key']]['images']['hero']['src']=row['before']
assert check==before,'Copy, metadata, graph and unrelated media must remain exact'
(out/'before.json').write_bytes(raw)
(out/'previous-six-film-receipt.json').write_text(json.dumps(oldDelta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();delta['revision']=doc['revision']
temp=document.with_suffix('.derivative.tmp');temp.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');temp.replace(document)
deltaPath.write_text(json.dumps(delta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
receipt={'baseRevision':before['revision'],'revision':doc['revision'],'changes':changes,'storyCopyAndGraphUnchanged':True}
(out/'applied.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False),flush=True)
