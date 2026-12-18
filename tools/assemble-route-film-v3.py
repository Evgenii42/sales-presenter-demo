"""Prepare native Resolve MCP assembly/export calls for the new photo film only."""
import argparse,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3';OUT=ROOT/'outputs/route-film-v3-2026-12-18'
story=json.loads((SRC/'storyboard.json').read_text(encoding='utf-8'))
parser=argparse.ArgumentParser();parser.add_argument('action',choices=['assemble','export','status']);args=parser.parse_args()
name='Samolet Route Photos 2026-12-18'
plan=[dict(id=x['id'],path=(OUT/(x['id']+'-source-'+x.get('sourceVariant',story['sourceVariant'])+'.mp4')).as_posix(),frames=x['seconds']*25,title=x['title']) for x in story['scenes']]
common='pm=resolve.GetProjectManager()\nname='+repr(name)+'\n'
if args.action=='assemble':
 assert all(pathlib.Path(x['path']).exists() for x in plan),'Source scene clips must be rendered first'
 script=common+"""previous=pm.GetCurrentProject()
assert not previous or not previous.IsRenderingInProgress()
p=pm.CreateProject(name)
assert p,'New own project was not created; inspect before retrying'
assert p.SetSetting('timelineResolutionWidth','1536')
assert p.SetSetting('timelineResolutionHeight','746')
assert p.SetSetting('timelineFrameRate','25')
assert p.SetSetting('timelinePlaybackFrameRate','25')
mp=p.GetMediaPool()
t=mp.CreateEmptyTimeline('01 Faster illustrated routes')
assert t and t.SetStartTimecode('00:00:00:00')
"""+'plan='+ascii(plan)+"""
at=0
rows=[]
for scene in plan:
    media=mp.ImportMedia([scene['path']])
    assert len(media)==1
    # Source H.264 is explicitly limited-range video, unlike old full-range Animation MOV.
    assert media[0].SetClipProperty('Data Level','Video')
    items=mp.AppendToTimeline([{'mediaPoolItem':media[0],'startFrame':0,'endFrame':scene['frames'],'recordFrame':at,'trackIndex':1,'mediaType':1}])
    assert len(items)==1 and items[0].GetDuration()==scene['frames']
    assert t.AddMarker(at,'Blue',scene['title'],'Editable copy/photos: route-film-v3/storyboard.json',1)
    rows.append({'id':scene['id'],'start':at,'frames':scene['frames']})
    at+=scene['frames']
assert at==1100 and t.GetStartFrame()==0 and t.GetEndFrame()==1100
assert t.SetTrackName('video',1,'Photo graphics - editable JSON sources')
assert pm.SaveProject()
result={'project':p.GetName(),'frames':t.GetEndFrame(),'scenes':rows}
"""
elif args.action=='export':
 assert not (SRC/'Route-photos-v3.drp').exists()
 assert not (OUT/'route-photos-v3-native.mp4').exists()
 script=common+"""p=pm.GetCurrentProject()
assert p and p.GetName()==name and not p.IsRenderingInProgress()
t=p.GetCurrentTimeline()
assert t.GetEndFrame()==1100
assert p.SetCurrentRenderMode(1)
assert p.SetCurrentRenderFormatAndCodec('mp4','H264')
"""+'settings='+repr(dict(TargetDir=OUT.as_posix(),CustomName='route-photos-v3-native',SelectAllFrames=True,ExportVideo=True,ExportAudio=False,FormatWidth=1536,FormatHeight=746,FrameRate=25,NetworkOptimization=True))+'\nbackup='+repr((SRC/'Route-photos-v3.drp').as_posix())+"""
assert p.SetRenderSettings(settings)
job=p.AddRenderJob()
assert job
assert pm.SaveProject()
assert pm.ExportProject(name,backup)
assert p.StartRendering([job],False)
result={'project':name,'job':job,'rendering':p.IsRenderingInProgress(),'backup':backup}
"""
else:
 script=common+"""p=pm.GetCurrentProject()
assert p and p.GetName()==name
jobs=p.GetRenderJobList()
result={'project':name,'rendering':p.IsRenderingInProgress(),'jobs':[{'id':x['JobId'],'status':p.GetRenderJobStatus(x['JobId'])} for x in jobs]}
"""
path=OUT/('resolve-photo-'+args.action+'-requests.json')
assert not path.exists(),'Inspect the previous request and receipt before repeating a native mutation'
path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2),encoding='utf-8')
print(path)
