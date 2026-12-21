"""Queue only the two new delivery films via the native Resolve MCP."""
import argparse,json,pathlib
parser=argparse.ArgumentParser();parser.add_argument('--variant',default='');args=parser.parse_args()
assert not args.variant or args.variant.isalnum()
suffix='-'+args.variant if args.variant else ''
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/route-video-production-2026-12-18'
SRC=ROOT/'content/meeting-2026-12-16/route-additions'
targets=[('06 General practical routes','04-general-routes'+suffix,1500),('02 Future extension','02-future'+suffix,400)]
for _,name,_ in targets:assert not (OUT/'resolve-renders'/(name+'.mp4')).exists(),'Do not overwrite an existing export'
assert not (SRC/('Route-additions'+suffix+'.drp')).exists()
script="""pm=resolve.GetProjectManager()
p=pm.GetCurrentProject()
assert p.GetName()=='Samolet Routes additions 2026-12-18' and not p.IsRenderingInProgress()
assert p.GetTimelineCount()==5
assert p.SetCurrentRenderMode(1)
assert p.SetCurrentRenderFormatAndCodec('mp4','H264')
"""+'plan='+repr(targets)+'\noutput='+repr((OUT/'resolve-renders').as_posix())+'\nbackup='+repr((SRC/('Route-additions'+suffix+'.drp')).as_posix())+"""
jobs=[]
for name,filename,frames in plan:
    line=next(p.GetTimelineByIndex(i) for i in range(1,6) if p.GetTimelineByIndex(i).GetName()==name)
    assert line.GetStartFrame()==0 and line.GetEndFrame()==frames
    assert p.SetCurrentTimeline(line)
    settings={'TargetDir':output,'CustomName':filename,'SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1536,'FormatHeight':746,'FrameRate':25,'NetworkOptimization':True}
    assert p.SetRenderSettings(settings)
    job=p.AddRenderJob()
    assert job
    jobs.append({'id':job,'timeline':name,'filename':filename,'frames':frames})
assert pm.SaveProject()
assert pm.ExportProject(p.GetName(),backup)
assert p.StartRendering([j['id'] for j in jobs],False)
result={'jobs':jobs,'backup':backup,'rendering':p.IsRenderingInProgress()}
"""
(OUT/('resolve-practical-export'+suffix+'-requests.json')).write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':30}}]),encoding='utf-8')
print('Native export requests prepared; final delivery is subsequently WebM VP9')
