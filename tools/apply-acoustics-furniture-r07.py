"""Activate four reviewed movies only in Evgenii; preserve all other records."""
import copy
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import uuid

ROOT=Path(__file__).resolve().parents[1]
PACK=ROOT/'content/pilot-2026-12-24/acoustics-furniture-r07'
PARENT='0e201bf5d151cf56f2b13b0d72783fd83d23f716'
DOC='workspaces/evgeniiz/presentation-edits.json'
FF='C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/'


def encode(d):
    return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def main():
    assert not (PACK/'release.json').exists(),'Immutable release already prepared'
    baseline=json.loads(subprocess.check_output(['git','show',PARENT+':'+DOC],cwd=ROOT))
    assert json.loads((ROOT/DOC).read_bytes())==baseline
    doc=copy.deepcopy(baseline)
    versions=[
        ('S71.1','acoustics-story-r07-web','media/editor/fbee0d5d-271f-5b6a-81b5-db5531ac3015.webm'),
        ('C-ddaf33da-1f4d-5c89-a43b-6a3653c1e6b3','01-finished-sized-r03','media/editor/978745e7-0343-5428-ac70-cce0a34d10e9.webm'),
        ('C-8b625ad7-d90d-5367-a3a1-b5c55dc96031','02-prefinish-sized-r03','media/editor/074c3047-ecef-54fe-a238-e3d4bda436d9.webm'),
        ('C-3398c474-79c1-5899-86b0-cb361f12b130','03-without-finish-sized-r03','media/editor/8863a502-b7b2-5261-8ff3-44b8569b65e8.webm'),
    ]
    rows=[]
    for sid,version,oldsrc in versions:
        p=PACK/(version+'.webm');data=p.read_bytes();assert len(data)<=8*1024**2,(version,len(data))
        sha=hashlib.sha256(data).hexdigest();rel='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'acoustics-furniture-r07:'+sha))+'.webm'
        probe=json.loads(subprocess.check_output([FF+'ffprobe.exe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
        assert len(probe['streams'])==1 and probe['streams'][0]['codec_type']=='video'
        subprocess.run([FF+'ffmpeg.exe','-v','error','-xerror','-i',str(p),'-an','-f','null','NUL'],check=True,capture_output=True)
        framekeys=[k for k,v in doc['scenes'].items() if k.startswith('[') and v.get('images',{}).get('hero',{}).get('src')==oldsrc]
        assert len(framekeys)==1,(sid,framekeys)
        oldkey=framekeys[0];assert json.loads(oldkey)[1]==sid
        definition='$slide:'+sid
        if definition in doc['scenes']:
            a=json.loads(oldkey);a[-1]=rel;key=json.dumps(a,ensure_ascii=False,separators=(',',':'))
            assert key not in doc['scenes'];doc['scenes'][key]=copy.deepcopy(doc['scenes'][oldkey])
            targets=[doc['scenes'][key],doc['scenes'][definition]]
        else:
            key=oldkey;targets=[doc['scenes'][key]]
        plan=json.loads((PACK/(version+'.json')).read_bytes());start=0;chapters=[]
        for shot in plan['scenes']:
            chapters.append([start/25,shot['title'][:50]]);start+=shot['frames']
        import math
        for v in targets:
            v['images']['hero']['src']=rel
            v['fields']['media-chapters-hero']='\n'.join(f'{math.ceil(t)//60:02}:{math.ceil(t)%60:02} {title}' for t,title in chapters)
        for pre in ['', 'outputs/eco-bunino-hugo/static/']:
            q=ROOT/(pre+rel);q.parent.mkdir(parents=True,exist_ok=True)
            if q.exists():assert q.read_bytes()==data
            else:q.write_bytes(data)
        rows.append(dict(scene=sid,version=version,key=key,definitionKey=definition if definition in doc['scenes'] else None,retainedPriorFrameKey=oldkey,previous=oldsrc,path=rel,bytes=len(data),sha256=sha,seconds=float(probe['format']['duration']),width=probe['streams'][0]['width'],height=probe['streams'][0]['height'],frames=start,chapters=chapters,fullDecode=True))
    changed=[k for k in baseline['scenes'] if baseline['scenes'][k]!=doc['scenes'][k]]
    added=[k for k in doc['scenes'] if k not in baseline['scenes']]
    assert len(changed)==4 and len(added)==3 and doc['layout']==baseline['layout']
    for key in changed:
        a=copy.deepcopy(baseline['scenes'][key]);b=copy.deepcopy(doc['scenes'][key])
        a['images']['hero']['src']=b['images']['hero']['src'];a['fields']['media-chapters-hero']=b['fields']['media-chapters-hero'];assert a==b
    for r in rows:
        if r['key'] in added:
            a=copy.deepcopy(baseline['scenes'][r['retainedPriorFrameKey']]);b=doc['scenes'][r['key']]
            a['images']['hero']['src']=b['images']['hero']['src'];a['fields']['media-chapters-hero']=b['fields']['media-chapters-hero'];assert a==b
    doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    for pre in ['', 'outputs/eco-bunino-hugo/static/']:(ROOT/(pre+DOC)).write_bytes(encode(doc))
    release=dict(workspace='evgeniiz',parent=PARENT,revision=doc['revision'],manualAcceptance='pending',movies=rows,changedKeys=changed,addedKeys=added)
    (PACK/'release.json').write_bytes(encode(release));print('Author-only patch:',len(changed),'records; revision',doc['revision'])


if __name__=='__main__':
    main()
