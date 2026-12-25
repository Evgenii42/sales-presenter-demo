"""Activate six inspected movies; preserve cursor, finishing films, graphs and other authors."""
import copy,datetime,hashlib,json,math,shutil,subprocess,uuid
from pathlib import Path
R=Path(__file__).resolve().parents[1]
B='3f41b33eae7f96bd92a2d527bd53df76532819cb'
O=R/'content/review-2026-12-25/hybrid-quality'
FF=Path('C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools')
base=json.loads(subprocess.check_output(['git','show',B+':presentation-edits.json'],cwd=R))
assert json.loads((R/'presentation-edits.json').read_bytes())==base,'Fresh main content changed'
assert not (O/'receipt.json').exists(),'Immutable release exists'
d=copy.deepcopy(base);plans=json.loads((O/'plans.json').read_bytes());inventory=json.loads((R/'test-results/panel-all-media-before-hybrid/manifest.json').read_bytes())
rows=[]
for plan in plans['movies']:
    sid=plan['scene'];frame=next(v for v in inventory['frames'] if v['scene']==sid);k=frame['frameKey']
    data=(O/'delivery'/(plan['id']+'.webm')).read_bytes();assert len(data)<=8*1024**2
    sha=hashlib.sha256(data).hexdigest();src='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'quality-hybrid:'+sha))+'.webm'
    probe=json.loads(subprocess.check_output([str(FF/'ffprobe.exe'),'-v','error','-show_format','-show_streams','-of','json',str(O/'delivery'/(plan['id']+'.webm'))]))
    assert len(probe['streams'])==1 and probe['streams'][0]['codec_type']=='video'
    assert probe['streams'][0]['width']==1280 and probe['streams'][0]['height']==720 and probe['streams'][0]['avg_frame_rate']=='25/1'
    assert abs(float(probe['format']['duration'])-plan['seconds'])<.05
    subprocess.run([str(FF/'ffmpeg.exe'),'-v','error','-xerror','-i',str(O/'delivery'/(plan['id']+'.webm')),'-f','null','NUL'],check=True,capture_output=True)
    previous=d['scenes'][k]['images']['hero']['src'];d['scenes'][k]['images']['hero']['src']=src
    start=0;chapters=[]
    for s in plan['scenes']:chapters.append([start/25,s['title']]);start+=s['frames']
    d['scenes'][k]['fields']['media-chapters-hero']='\n'.join(f'{math.ceil(t)//60:02}:{math.ceil(t)%60:02} {title[:50]}' for t,title in chapters)
    for pre in ['', 'outputs/eco-bunino-hugo/static/']:
        p=R/(pre+src);p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():assert p.read_bytes()==data
        else:p.write_bytes(data)
    rows.append({'scene':sid,'key':k,'version':plan['id'],'previous':previous,'src':src,'sha256':sha,'bytes':len(data),'seconds':plan['seconds'],'frames':plan['frames'],'chapters':chapters,'fullDecode':True})
restored=copy.deepcopy(d)
for v in rows:
    k=v['key'];restored['scenes'][k]['images']['hero']['src']=base['scenes'][k]['images']['hero']['src'];restored['scenes'][k]['fields']['media-chapters-hero']=base['scenes'][k]['fields']['media-chapters-hero']
assert restored==base
d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
for pre in ['', 'outputs/eco-bunino-hugo/static/']:(R/(pre+'presentation-edits.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(O/'receipt.json').write_text(json.dumps({'base':B,'revision':d['revision'],'movies':rows,'changedKeys':[v['key'] for v in rows],'allOtherContentExactlyPreserved':True,'audioAdded':False,'manuallyInspectedEncodedContacts':True},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'revision':d['revision'],'movies':len(rows),'bytes':sum(v['bytes'] for v in rows),'allOtherContentExactlyPreserved':True}))
