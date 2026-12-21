"""Create a separate native Resolve project with registered authored annotations."""
import json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[1];SRC=ROOT/'content/meeting-2026-12-19/maria-courtyard-rebuild';OUT=ROOT/'outputs/maria-courtyard-film-rebuild-2026-12-19'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();plan=json.loads((SRC/'motion-plan.json').read_bytes())
for seconds in sorted({int(f['seconds'])for f in plan['films']}):
 path=OUT/f'neutral-{seconds}.mp4'
 if not path.exists():subprocess.run([ff,'-v','error','-f','lavfi','-i',f'color=c=0xEEF4F9:s=1920x1080:r=25:d={seconds}','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',str(path)],check=True)
for film in plan['films']:
 for shot in film['shots']:
  for key in ['photo','annotations','header']:shot[key]=(ROOT/shot[key]).as_posix()
script="""pm=resolve.GetProjectManager();old=pm.GetCurrentProject()
assert not old or not old.IsRenderingInProgress()
if old and old.GetName()=='Untitled Project':
 assert old.GetTimelineCount()==0 and not old.GetMediaPool().GetRootFolder().GetClipList(),'Do not leave a populated unsaved project'
elif old:assert pm.SaveProject()
name='Samolet Maria Courtyard Detail 2026-12-19'
assert pm.LoadProject(name) is None,'Inspect existing project before repeating'
p=pm.CreateProject(name);assert p
assert p.SetSetting('timelineResolutionWidth','1920') and p.SetSetting('timelineResolutionHeight','1080')
assert p.SetSetting('timelineFrameRate','25') and p.SetSetting('timelinePlaybackFrameRate','25')
mp=p.GetMediaPool()
"""+'plan='+ascii(plan)+'\noutdir='+repr(OUT.as_posix())+'\nsrcdir='+repr(SRC.as_posix())+"""
def loader(comp,path,name,frames):
 n=comp.AddTool('Loader');n.SetAttrs({'TOOLS_Name':name});n.SetInput('Clip',path,1)
 for k,v in [('GlobalIn',0),('GlobalOut',frames-1),('ClipTimeStart',0),('ClipTimeEnd',0),('HoldLastFrame',frames)]:n.SetInput(k,v)
 return n
def merge(comp,bg,fg,name):
 n=comp.AddTool('Merge');n.SetAttrs({'TOOLS_Name':name});assert n.ConnectInput('Background',bg) and n.ConnectInput('Foreground',fg);return n
lines=[]
for i,film in enumerate(plan['films'],1):
 frames=film['frames'];media=mp.ImportMedia([outdir+'/neutral-'+str(int(film['seconds']))+'.mp4']);assert len(media)==1
 line=mp.CreateEmptyTimeline(str(i).zfill(2)+' '+film['id']);assert line and line.SetStartTimecode('00:00:00:00')
 item=mp.AppendToTimeline([{'mediaPoolItem':media[0],'startFrame':0,'endFrame':frames,'recordFrame':0,'trackIndex':1,'mediaType':1}])[0]
 assert item.GetDuration()==frames and line.GetEndFrame()==frames
 comp=item.AddFusionComp();assert comp;comp.Lock()
 try:
  pages=[]
  for shot in film['shots']:
   tag=shot['id'].replace('-','_');photo=loader(comp,shot['photo'],'Photo_'+tag,frames);annotations=loader(comp,shot['annotations'],'RegisteredMariaAnnotations_'+tag,frames)
   linked=merge(comp,photo,annotations,'RegisteredParent_'+tag)
   linked.Blend.SetExpression('min(max((time-'+str(shot['start']+3)+')/7,0),1)')
   motion=comp.AddTool('Transform');motion.SetAttrs({'TOOLS_Name':'LinkedPhotoAndArrowMotion_'+tag});assert motion.ConnectInput('Input',linked)
   u='min(max((time-'+str(shot['start'])+')/'+str(shot['frames']-1)+',0),1)';motion.Size.SetExpression('1+0.008*('+u+')');motion.SetInput('Center',{1:.5,2:.5})
   header=loader(comp,shot['header'],'Heading_'+tag,frames);pages.append(merge(comp,motion,header,'Scene_'+tag))
   line.AddMarker(shot['start'],'Blue',shot['title'],shot['detail'],1)
  output=pages[0]
  for k,page in enumerate(pages[1:],1):
   at=film['shots'][k]['start'];output=merge(comp,output,page,'NativeDissolve_'+str(k));output.Blend.SetExpression('min(max((time-'+str(at-3)+')/6,0),1)')
  bridge=merge(comp,comp.FindTool('MediaIn1'),output,'TimelineMediaBridge');bridge.SetInput('Blend',1);assert comp.FindTool('MediaOut1').ConnectInput('Input',bridge)
 finally:comp.Unlock()
 assert p.SetCurrentTimeline(line) and item.LoadFusionCompByName(item.GetFusionCompNameList()[0]);resolve.OpenPage('fusion')
 comp=item.GetFusionCompByIndex(1);comp.StartUndo('Activate registered courtyard scene');bridge=comp.FindTool('TimelineMediaBridge');bridge.SetInput('Blend',.999);bridge.SetInput('Blend',1);comp.EndUndo(True);resolve.OpenPage('edit')
 assert item.ExportFusionComp(srcdir+'/'+film['id']+'.comp',1);lines.append((line,film['id']))
assert pm.SaveProject() and pm.ExportProject(p.GetName(),srcdir+'/Maria-courtyard-detail.drp')
assert p.SetCurrentRenderMode(1) and p.SetCurrentRenderFormatAndCodec('mp4','H264')
jobs=[]
for line,ident in lines:
 assert p.SetCurrentTimeline(line)
 assert p.SetRenderSettings({'TargetDir':outdir,'CustomName':ident+'-native','SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1920,'FormatHeight':1080,'FrameRate':25,'NetworkOptimization':True})
 job=p.AddRenderJob();assert job;jobs.append(job)
assert p.StartRendering(jobs,False)
result={'project':p.GetName(),'jobs':jobs,'timelines':[{'name':line.GetName(),'frames':line.GetEndFrame()}for line,ident in lines],'backup':srcdir+'/Maria-courtyard-detail.drp'}
"""
path=OUT/'assemble-requests.json';assert not path.exists(),'Inspect existing native receipt before repeating';path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(path)
