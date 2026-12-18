"""Prepare bounded native Resolve MCP montage requests; never select a foreign project."""
import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-additions'
OUT=ROOT/'outputs/route-video-production-2026-12-18'
data=json.loads((SRC/'layers.json').read_text(encoding='utf-8'))
story=json.loads((SRC/'storyboard.json').read_text(encoding='utf-8'))
sequence=[(ident,next(v['frames'] for v in data['clips'] if v['id']==ident)) for ident in story['mainSequence']]
expected=sum(frames for ident,frames in sequence)
names={'01-city':'01 City destinations','02-future':'02 Future extension','04-stadiums':'04 Stadiums','05-interests':'05 Other interests'}
plan=[]
for v in data['clips']:
    row=dict(v);row['name']=names[v['id']]
    row['background']=(ROOT/v['background']).with_suffix('.mov').as_posix()
    row['animation']=(ROOT/v['animation']).as_posix()
    row['labels']=[dict(x,file=(ROOT/x['file']).with_suffix('.mov').as_posix()) for x in v['labels']]
    plan.append(row)
script="""pm=resolve.GetProjectManager()
p=pm.GetCurrentProject()
assert p.GetName()=='Samolet Routes additions 2026-12-18' and not p.IsRenderingInProgress()
mp=p.GetMediaPool()
"""+'plan='+ascii(plan)+'\nsequence='+repr(sequence)+'\nexpectedFrames='+str(expected)+"""
receipts=[]
created={}
def imported(path):
    items=mp.ImportMedia([path])
    assert len(items)==1,path
    assert items[0].SetClipProperty('Data Level','Full')
    return items[0]
def layer(item,track,start,end):
    count=end-start+1
    # This installed Resolve 21.2 build uses an exclusive source end frame.
    # Verify the actual duration; do not assume the older inclusive convention.
    items=mp.AppendToTimeline([{'mediaPoolItem':item,'startFrame':0,'endFrame':count,'recordFrame':start,'trackIndex':track,'mediaType':1}])
    assert len(items)==1
    assert items[0].GetDuration()==count,(items[0].GetDuration(),count)
for row in plan:
    found=[p.GetTimelineByIndex(i) for i in range(1,p.GetTimelineCount()+1) if p.GetTimelineByIndex(i).GetName()==row['name']]
    assert len(found)==0,'Do not repeat a completed assembly'
    timeline=mp.CreateEmptyTimeline(row['name'])
    assert timeline and timeline.SetStartTimecode('00:00:00:00')
    layer(imported(row['background']),1,0,row['frames']-1)
    assert timeline.SetTrackName('video',1,'Background and source note')
    assert timeline.AddTrack('video')
    assert timeline.SetTrackName('video',2,'Animated route - regenerate from storyboard')
    anim=imported(row['animation'])
    items=mp.AppendToTimeline([{'mediaPoolItem':anim,'startFrame':0,'endFrame':row['frames'],'recordFrame':0,'trackIndex':2,'mediaType':1}])
    assert len(items)==1 and items[0].GetDuration()==row['frames']
    marked=set()
    for i,label in enumerate(row['labels']):
        assert timeline.AddTrack('video')
        assert timeline.SetTrackName('video',i+3,' / '.join(label['text'])[:70])
        layer(imported(label['file']),i+3,label['start'],label['end'])
        if label['start'] not in marked:
            assert timeline.AddMarker(label['start'],'Blue',label['text'][0],'Source: '+label['source'],1)
            marked.add(label['start'])
    assert timeline.GetEndFrame()==row['frames'],(timeline.GetEndFrame(),row['frames'])
    receipts.append({'name':timeline.GetName(),'frames':timeline.GetEndFrame(),'videoTracks':timeline.GetTrackCount('video'),'audioTracks':timeline.GetTrackCount('audio')})
    created[row['id']]=timeline
general=mp.CreateEmptyTimeline('06 General practical routes')
assert general and general.SetStartTimecode('00:00:00:00')
at=0
for ident,frames in sequence:
    source=created[ident].GetMediaPoolItem()
    assert source
    layer(source,1,at,at+frames-1)
    assert general.AddMarker(at,'Blue',ident,'Editable nested scene',1)
    at+=frames
assert general.GetEndFrame()==expectedFrames
receipts.append({'name':general.GetName(),'frames':general.GetEndFrame(),'nestedScenes':3})
assert pm.SaveProject()
result={'project':p.GetName(),'timelines':receipts}
"""
(OUT/'resolve-assemble-requests.json').write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared native montage requests')
