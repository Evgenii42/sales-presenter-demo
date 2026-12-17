"""Apply the reviewed fourth-stage delta, preserving every unrelated record."""
import copy,datetime,hashlib,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-additions'
OUT=ROOT/'outputs/route-video-production-2026-12-18'
old=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
assert old==json.loads((ROOT/'presentation-edits.json').read_text(encoding='utf-8')),'Current document changed: compare instead of overwriting'
for path,digest in json.loads((OUT/'protected-hashes.json').read_text()).items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
doc=copy.deepcopy(old);replacements=json.loads((SRC/'copy.json').read_text(encoding='utf-8'))
story=json.loads((SRC/'storyboard.json').read_text(encoding='utf-8'))
media={};changed=[]
outputs=[{'id':story['mainOutput'],'scenes':story['mainScenes'],'seconds':story['mainSeconds']},{'id':story['futureOutput'],'scenes':['T01.3'],'seconds':16}]
for clip in outputs:
    source=SRC/(clip['id']+'.webm');data=source.read_bytes();sha=hashlib.sha256(data).hexdigest()
    target='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,sha))+'.webm'
    if (ROOT/target).exists():assert (ROOT/target).read_bytes()==data
    else:(ROOT/target).write_bytes(data)
    for ident in clip['scenes']:
        media[ident]={'src':target,'bytes':len(data),'sha256':sha,'duration':clip['seconds'],'source':source.relative_to(ROOT).as_posix()}
for key,rec in doc['scenes'].items():
    try:parts=json.loads(key)
    except ValueError:continue
    if not isinstance(parts,list) or len(parts)<6 or parts[0]!='eko-bunino' or parts[2]!='brand' or parts[1] not in replacements:continue
    ident=parts[1];fields=rec.setdefault('fields',{})
    if ident in media:
        fields['manager-archive-route-preproduction']='Полные исходные поля этого кадра сохранены в outputs/route-video-production-2026-12-18/before.json.'
        for field in list(fields):
            if field.startswith(('slide-meta-','overlay-layer-')):del fields[field]
        rec['captions']=[];rec['objects']=[];rec['positions']={}
        rec['images']={'hero':{'src':media[ident]['src'],'fit':'contain','kind':'video','muted':True,'loop':False}}
    fields.update(replacements[ident]);changed.append(key)
assert set(replacements)=={json.loads(k)[1] for k in changed}
assert doc['layout']==old['layout']
for k,v in old['scenes'].items():
    if k not in changed:assert doc['scenes'][k]==v,k
    if k.startswith('[') and json.loads(k)[1] in ['U05','T01.1','T02.1']:
        assert {a:b for a,b in doc['scenes'][k].items() if a!='fields'}=={a:b for a,b in v.items() if a!='fields'},k
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(ROOT/'presentation-edits.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'change.json').write_text(json.dumps({'revision':doc['revision'],'changedKeys':changed,'media':media,'protectedVisuals':['U05','T01.1','T02.1'],'scope':'stage-four-final-only'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'records':len(changed),'newVideos':len(media),'revision':doc['revision']}))
