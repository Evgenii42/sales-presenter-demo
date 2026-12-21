"""Guarded four-record update; publish without changing any other author content."""
import argparse,copy,datetime,hashlib,importlib.util,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/maria-courtyard-film-rebuild-2026-12-19';SRC=ROOT/'content/meeting-2026-12-19/maria-courtyard-rebuild'
spec=importlib.util.spec_from_file_location('publication',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.OUT=OUT
SCOPE={'S61.1','S62.1','S63.1','S64.1'}
def prepare():
 m.guard();assert not(OUT/'candidate.json').exists(),'Do not overwrite prepared migration';before=m.read(OUT/'before.json');d=copy.deepcopy(before);films={f['scene']:f for f in m.read(SRC/'story-plan.json')['films']};media={r['scene']:r for r in m.read(OUT/'media.json')};changed=[]
 for k,r in d['scenes'].items():
  if not k.startswith('[')or m.sid(k)not in SCOPE:continue
  sid=m.sid(k);film=films[sid];item=media[sid];f=r.setdefault('fields',{});f.update({'title':film['title'],'manager-cue':film['cue'],'manager-cue-action':film['cueAction'],'manager-cue-action-display':'collapsed','manager-cue-proof':film['proof'],'route-review':'v1','video-autostart-delay-ms':'2000'})
  r['images']['hero'].update({'src':item['path'],'fit':'contain','kind':'video','muted':True,'loop':False,'autoplay':False});changed.append(k)
 assert len(changed)==4
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();m.write(OUT/'candidate.json',d);m.write(OUT/'plan.json',dict(revision=d['revision'],changedKeys=changed,media=list(media.values()),source=m.read(OUT/'source-head.json'),refsBefore=m.read(OUT/'refs-before.json')))
 for p in [ROOT/m.PATH,ROOT/m.PREFIX/m.PATH]:m.write(p,d)
 for item in media.values():p=ROOT/m.PREFIX/item['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/item['path']).read_bytes())
 print(json.dumps({'revision':d['revision'],'changedRecords':len(changed)}))
def verify():
 before,d,plan=m.read(OUT/'before.json'),m.read(OUT/'candidate.json'),m.read(OUT/'plan.json');checks=[]
 def check(name,value):checks.append(dict(name=name,ok=bool(value)));assert value,name
 changed={k for k in set(before['scenes'])|set(d['scenes'])if before['scenes'].get(k)!=d['scenes'].get(k)}
 check('Exactly four existing film records change',changed==set(plan['changedKeys'])and len(changed)==4 and all(m.sid(k)in SCOPE for k in changed))
 check('All other scenes, slides and authored arrows remain exact',all(d['scenes'].get(k)==r for k,r in before['scenes'].items()if k not in changed))
 check('Entire graph, visibility and block order remain exact',before['layout']==d['layout'])
 check('Author fallback matches candidate',m.read(ROOT/m.PATH)==d and m.read(ROOT/m.PREFIX/m.PATH)==d)
 ref=plan['refsBefore']['refs/heads/main']
 for p in ['presentation-edits.json',m.PREFIX+'presentation-edits.json','workspace-registry.json','team-state.json','workspaces/evgeniiz/base.json','team/accepted/evgeniiz.json','workspaces/nikitas/presentation-edits.json','workspaces/zhanna/presentation-edits.json','workspaces/marial/presentation-edits.json']:
  check('Preserved '+p,(ROOT/p).read_bytes().replace(b'\r\n',b'\n')==m.git('show',ref+':'+p).replace(b'\r\n',b'\n'))
 oldpaths={r['images']['hero']['src']for k,r in before['scenes'].items()if k.startswith('[')and r.get('images',{}).get('hero',{}).get('kind')=='video'}
 check('Every earlier video remains byte-identical',all(m.git('hash-object',str(ROOT/p)).decode().strip()==m.git('rev-parse',plan['refsBefore'][m.AUTHOR]+':'+p).decode().strip()for p in oldpaths))
 for item in plan['media']:check('New delivery exact '+item['id'],hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'])
 manifest=m.read(SRC/'source-manifest.json');check('Fifteen authored photo compositions exported',len(manifest)==15);check('Forty-two source arrows retained',sum(x['geometry']['arrowCount']for x in manifest)==42)
 check('Every source photo matches frozen author override',all(x['photoSha256']==hashlib.sha256((ROOT/x['actualPhoto']).read_bytes()).hexdigest()for x in manifest))
 m.write(OUT/'scope-checks.json',dict(checks=checks,errors=[]));print(json.dumps({'passed':len(checks),'errors':[]}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','verify','publish']);args=p.parse_args()
 if args.mode=='publish':m.verify=verify;m.publish('Restore Maria courtyard photographs, registered arrows and resident life details in Evgenii films')
 else:globals()[args.mode]()
