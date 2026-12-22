"""Inventory only immutable published assets needed to continue on a different computer."""
import datetime, hashlib, json, pathlib, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/handoff/ffmpeg'

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def save(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf-8')
def media(value):
    result=set()
    if isinstance(value,dict):
        for item in value.values():result|=media(item)
    elif isinstance(value,list):
        for item in value:result|=media(item)
    elif isinstance(value,str) and value.startswith('media/') and '\n' not in value and ' ' not in value:
        result.add(value.split('?',1)[0].split('#',1)[0])
    return result

refs={r:s for s,r in (x.split() for x in git('ls-remote','origin','refs/heads/main','refs/heads/codex/edit/*').decode().splitlines())}
head=refs['refs/heads/main'];tree={}
for row in git('ls-tree','-r','-z',head).split(b'\0'):
    if row:
        attrs,path=row.split(b'\t',1);tree[path.decode()]=attrs.decode().split()[2]
catalog=json.loads(git('show',head+':content/video-chapters.json'))['chapters']
cases=[('current-agreed','main',head,'presentation-edits.json',True),
       ('evgenii-archive','codex/edit/evgeniiz-archive-2026-12-21',refs['refs/heads/codex/edit/evgeniiz-archive-2026-12-21'],'workspaces/evgeniiz-archive-2026-12-21/presentation-edits.json',False),
       ('previous-main-clean-r05','main-history','d43faf1b01d0a56f801ece55b3301eaacb14dbff','presentation-edits.json',False)]
assets=set();stories=[];movies={}
for name,ref,sha,path,active in cases:
    data=git('show',sha+':'+path);doc=json.loads(data);inputs=media(doc);assets|=inputs
    case_tree={p:a.split()[2] for a,p in (line.split('\t',1) for line in git('ls-tree','-r',sha).decode().splitlines())}
    assert all(tree.get(p)==case_tree.get(p) and p in tree for p in inputs), 'Source collision or missing input in '+name
    stories.append({'id':name,'ref':ref,'commit':sha,'path':path,'active':active,'revision':doc['revision'],
        'sha256':hashlib.sha256(data).hexdigest(),'records':len(doc['scenes']),
        'purpose':'Active agreed story; active author copies share this content' if active else 'Historical/archived content; do not promote automatically'})
    for key,record in doc['scenes'].items():
        for target,image in record.get('images',{}).items():
            src=image.get('src','')
            if not src.endswith(('.webm','.mp4')):continue
            item=movies.setdefault(src,{'path':src,'records':[],'chapters':catalog.get(src,[])})
            scene=json.loads(key)[1] if key.startswith('[') else key.split(':',1)[-1]
            item['records'].append({'story':name,'scene':scene,'recordKey':key,'target':target,
                'title':record.get('fields',{}).get('title',''),
                'authoredChapters':record.get('fields',{}).get('media-chapters-'+target)})
missing=sorted(assets-tree.keys());assert not missing,'Inputs absent from published main: '+repr(missing)
result={'schemaVersion':1,'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'frozenMain':head,
    'refs':refs,'stories':stories,'assets':[{'path':p,'gitBlob':tree[p]} for p in sorted(assets)],
    'videos':[movies[p]|{'gitBlob':tree[p]} for p in sorted(movies)],
    'limits':['References are published Git masters, not a claim that external studio source layers were imported.',
              'Current agreed content is Friday plus 7–9. Clean r05 and illustrated Evgenii are historical alternatives.',
              'Read original authored JSON for manager text, arrow positions, questions and graph; catalog is only an index.']}
save(OUT/'catalog.json',result)
source=next(x for x in result['videos'] if any(r['story']=='current-agreed' and r['scene']=='B07C' for r in x['records']))
save(OUT/'example.timeline.json',{'schemaVersion':1,'fps':25,'size':[1920,1080],'audio':'preserve',
    'purpose':'Two-second local montage check, not a movie approved for publication',
    'clips':[{'source':source['path'],'gitBlob':source['gitBlob'],'inFrame':0,'outFrame':50,'title':'Конструкция дома — проверка монтажа'}]})
print('Published Git inputs:',len(assets),'unique movies:',len(movies),'story revisions:',len(stories))
