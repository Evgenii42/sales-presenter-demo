"""Prepare bounded native MCP requests for six separate stage-five films."""
import argparse,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1];SRC=ROOT/'content/meeting-2026-12-16/infrastructure-stories';OUT=ROOT/'outputs/infrastructure-films-2026-12-18';PROJECT='Samolet Six Infrastructure Stories 2026-12-18'
parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['assemble','render']);args=parser.parse_args();plan=json.loads((SRC/'story-plan.json').read_text(encoding='utf-8'))
films=[]
for f in plan['films']:
 at=0;rows=[]
 for s in f['scenes']:
  rows.append(dict(start=at,frames=s['frames'],photo=(ROOT/s['preparedPhoto']).as_posix(),caption=(ROOT/s['captionLayer']).as_posix(),title=s['caption']));at+=s['frames']
 assert at==f['frames']
 films.append(dict(id=f['id'],title=f['title'],frames=at,scenes=rows))
if args.phase=='assemble':
 script="""pm=resolve.GetProjectManager();old=pm.GetCurrentProject()
assert old is None or (old.GetName()=='Untitled Project' and old.GetTimelineCount()==0)
"""+'assert '+repr(PROJECT)+' not in pm.GetProjectListInCurrentFolder()\np=pm.CreateProject('+repr(PROJECT)+');assert p\n'+"""
for key,val in {'timelineFrameRate':'25','timelinePlaybackFrameRate':'25','timelineResolutionWidth':'1536','timelineResolutionHeight':'746'}.items():assert p.SetSetting(key,val)
mp=p.GetMediaPool()
"""+'source='+repr((ROOT/'outputs/route-motion-2026-12-18/neutral-30s.mp4').as_posix())+'\nfilms='+ascii(films)+"""
receipts=[]
for film in films:
 media=mp.ImportMedia([source]);assert len(media)==1
 t=mp.CreateEmptyTimeline(film['id']);assert t and t.SetStartTimecode('00:00:00:00')
 it=mp.AppendToTimeline([{'mediaPoolItem':media[0],'startFrame':0,'endFrame':film['frames'],'recordFrame':0,'trackIndex':1,'mediaType':1}])[0]
 assert it.GetDuration()==film['frames']
 comp=it.AddFusionComp();assert comp
 comp.Lock()
 try:
  def loaded(path,name):
   node=comp.AddTool('Loader');node.SetAttrs({'TOOLS_Name':name});node.SetInput('Clip',path,1)
   node.SetInput('GlobalIn',0);node.SetInput('ClipTimeStart',0);node.SetInput('ClipTimeEnd',0);node.SetInput('HoldLastFrame',film['frames']);node.SetInput('GlobalOut',film['frames']-1)
   return node
  def keys(node,name,values):
   assert node.AddModifier(name,'BezierSpline');node.SetInput(name,values[0][1],0)
   for frame,value in values:node.SetInput(name,value,frame)
  pages=[]
  for i,s in enumerate(film['scenes']):
   photo=loaded(s['photo'],'Photo_'+str(i));tr=comp.AddTool('Transform');tr.SetAttrs({'TOOLS_Name':'PhotoMotion_'+str(i)});assert tr.ConnectInput('Input',photo)
   keys(tr,'Size',[(s['start'],1.005),(s['start']+s['frames']-1,1.04)])
   caption=loaded(s['caption'],'Caption_'+str(i));page=comp.AddTool('Merge');page.SetAttrs({'TOOLS_Name':'CaptionOverPhoto_'+str(i)})
   assert page.ConnectInput('Background',tr) and page.ConnectInput('Foreground',caption)
   page.SetInput('Blend',1);pages.append(page)
   assert t.AddMarker(s['start'],'Blue',s['title'],'Static captions; native photo motion',1)
  output=pages[0]
  for i,page in enumerate(pages[1:],1):
   merge=comp.AddTool('Merge');merge.SetAttrs({'TOOLS_Name':'SceneCrossfade_'+str(i)});assert merge.ConnectInput('Background',output) and merge.ConnectInput('Foreground',page)
   at=film['scenes'][i]['start'];keys(merge,'Blend',[(at-4,0),(at+4,1)]);output=merge
 finally:comp.Unlock()
 comp.StartUndo('Bind finished story to actual timeline')
 bridge=comp.AddTool('Merge');bridge.SetAttrs({'TOOLS_Name':'TimelineMediaBridge'})
 assert bridge.ConnectInput('Background',comp.FindTool('MediaIn1')) and bridge.ConnectInput('Foreground',output)
 bridge.SetInput('Blend',0.999);bridge.SetInput('Blend',1)
 assert comp.FindTool('MediaOut1').ConnectInput('Input',bridge);comp.EndUndo(True)
 receipts.append({'film':film['id'],'frames':t.GetEndFrame(),'nodes':len(comp.GetToolList(False))})
assert pm.SaveProject()
result={'project':p.GetName(),'films':receipts}
"""
else:
 script='pm=resolve.GetProjectManager();p=pm.GetCurrentProject()\nassert p.GetName()=='+repr(PROJECT)+' and not p.IsRenderingInProgress()\n'+'plans='+ascii(films)+'\nsource='+repr(SRC.as_posix())+'\noutput='+repr(OUT.as_posix())+"""
assert resolve.OpenPage('deliver')
assert p.SetCurrentRenderMode(1) and p.SetCurrentRenderFormatAndCodec('mp4','H264')
jobs=[]
for f in plans:
 t=next(p.GetTimelineByIndex(i) for i in range(1,p.GetTimelineCount()+1) if p.GetTimelineByIndex(i).GetName()==f['id']);assert p.SetCurrentTimeline(t) and t.GetEndFrame()==f['frames']
 it=t.GetItemListInTrack('video',1)[0];assert it.ExportFusionComp(source+'/'+f['id']+'/'+f['id']+'.comp',1)
 assert p.SetRenderSettings({'TargetDir':output,'CustomName':f['id']+'-story-native','SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1536,'FormatHeight':746,'FrameRate':25,'NetworkOptimization':True})
 job=p.AddRenderJob();assert job;jobs.append({'id':job,'film':f['id'],'frames':f['frames']})
assert pm.SaveProject()
assert pm.ExportProject(p.GetName(),source+'/Six-infrastructure-stories.drp')
assert p.StartRendering([j['id'] for j in jobs],False)
result={'project':p.GetName(),'jobs':jobs}
"""
path=OUT/('six-stories-'+args.phase+'-requests.json');assert not path.exists()
path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2),encoding='utf-8');print(path)
