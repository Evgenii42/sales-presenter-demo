"""One missing main video opt-in; preserve media and all other authored content."""
import copy,datetime,json,subprocess,uuid
from pathlib import Path
R=Path(__file__).resolve().parents[1]
base='3794dafde99d02eacc4ba689b703ec0db3c29e0d'
before=json.loads(subprocess.check_output(['git','show',base+':presentation-edits.json'],cwd=R))
assert json.loads((R/'presentation-edits.json').read_bytes())==before
d=copy.deepcopy(before)
keys=[k for k in d['scenes'] if k.startswith('[') and json.loads(k)[1]=='U07R' and json.loads(k)[4]==0]
assert len(keys)==1
k=keys[0];assert d['scenes'][k]['images']['hero']['kind']=='video'
assert 'route-review' not in d['scenes'][k]['fields']
d['scenes'][k]['fields']['route-review']='v1'
restored=copy.deepcopy(d);del restored['scenes'][k]['fields']['route-review'];assert restored==before
d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
for pre in ['', 'outputs/eco-bunino-hugo/static/']:(R/(pre+'presentation-edits.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
o=R/'content/review-2026-12-25/arena-autoplay';o.mkdir(parents=True,exist_ok=True)
inventory=json.loads((R/'test-results/panel-all-media-before-hybrid/manifest.json').read_bytes())
movies=[v for v in inventory['frames'] if v['kind']=='video']
missing=[v['scene'] for v in movies if before['scenes'][v['frameKey']].get('fields',{}).get('route-review')!='v1'];assert missing==['U07R']
assert all(d['scenes'][v['frameKey']]['fields']['route-review']=='v1' for v in movies)
(o/'receipt.json').write_text(json.dumps({'base':base,'revision':d['revision'],'key':k,'field':'route-review','value':'v1','activeScenes':len(inventory['frames']),'activeMovies':len(movies),'missingBefore':missing,'movies':[{'scene':v['scene'],'src':v['source']} for v in movies]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'changedFields':1,'activeMovies':len(movies),'missingBefore':missing,'revision':d['revision']}))
