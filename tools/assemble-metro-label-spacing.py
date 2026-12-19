"""Import the immutable native project into a new name and replace only one Loader."""
import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1];SRC=ROOT/'content/meeting-2026-12-19/evgenii-routes/metro-label-spacing';OUT=ROOT/'outputs/metro-label-spacing-2026-12-19'
script="""pm=resolve.GetProjectManager();old=pm.GetCurrentProject()
assert not old or not old.IsRenderingInProgress()
if old:assert pm.SaveProject()
name='Samolet Metro Label Spacing 2026-12-19'
assert pm.LoadProject(name) is None,'Inspect existing project before repeating'
"""+'source='+repr((SRC.parent/'metro-paths-v2/Metro-final.drp').as_posix())+'\nsrcdir='+repr(SRC.as_posix())+'\noutdir='+repr(OUT.as_posix())+"""
assert pm.ImportProject(source,name)
p=pm.LoadProject(name);assert p
line=next(p.GetTimelineByIndex(i)for i in range(1,p.GetTimelineCount()+1)if p.GetTimelineByIndex(i).GetName()=='Metro connections and personal address 22s');assert line and p.SetCurrentTimeline(line)
item=line.GetItemListInTrack('video',1)[0];comp=item.GetFusionCompByIndex(1);assert comp
node=comp.FindTool('BKLCaption');assert node
node.SetInput('Clip',srcdir+'/bkl-caption.png',1)
assert item.LoadFusionCompByName(item.GetFusionCompNameList()[0]);resolve.OpenPage('fusion')
comp.StartUndo('Activate spaced station caption');bridge=comp.FindTool('TimelineMediaBridge');bridge.SetInput('Blend',.999);bridge.SetInput('Blend',1);comp.EndUndo(True);resolve.OpenPage('edit')
assert item.ExportFusionComp(srcdir+'/metro-label-spacing.comp',1)
assert pm.SaveProject() and pm.ExportProject(name,srcdir+'/Metro-label-spacing.drp')
assert p.SetCurrentRenderMode(1) and p.SetCurrentRenderFormatAndCodec('mp4','H264')
assert p.SetRenderSettings({'TargetDir':outdir,'CustomName':'metro-final-native','SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1920,'FormatHeight':932,'FrameRate':25,'NetworkOptimization':True})
job=p.AddRenderJob();assert job and p.StartRendering([job],False)
result={'project':name,'job':job,'frames':line.GetEndFrame(),'changedLoader':node.GetInput('Clip',1),'nodes':len(comp.GetToolList(False))}
"""
req=OUT/'assemble-request.json';assert not req.exists();req.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],indent=2),encoding='utf-8')
