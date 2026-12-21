"""Freeze fresh refs and replace only T01.3's immutable video in Evgenii's document."""
import copy,datetime,importlib.util,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('scoped_publish',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.OUT=ROOT/'outputs/metro-label-spacing-2026-12-19';m.SCOPE={'T01.3'}
assert not (m.OUT/'candidate.json').exists(),'Do not repeat over a prepared migration'
refs=m.refs();m.write(m.OUT/'refs-before.json',refs)
for sha in [refs['refs/heads/main'],refs[m.AUTHOR]]:m.git('fetch','origin',sha)
assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main']
before=json.loads(m.git('show',refs[m.AUTHOR]+':'+m.PATH));m.write(m.OUT/'before.json',before)
d=copy.deepcopy(before);media=m.read(m.OUT/'media.json');changed=[]
for key,value in d['scenes'].items():
 if key.startswith('[')and m.sid(key)=='T01.3':
  value['images']['hero']['src']=media['path'];changed.append(key)
assert len(changed)==1
d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
m.write(m.OUT/'candidate.json',d);m.write(m.OUT/'plan.json',{'scope':['T01.3'],'changedKeys':changed,'revision':d['revision'],'media':[media],'refsBefore':refs,'authorPath':m.PATH,'purpose':'Separate overlapping Novatorskaya and Novomoskovskaya station labels only'})
m.write(ROOT/m.PATH,d);m.write(ROOT/m.PREFIX/m.PATH,d)
target=ROOT/m.PREFIX/media['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/media['path']).read_bytes())
m.verify()
