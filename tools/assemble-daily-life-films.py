"""Build five native Resolve/Fusion timelines from reviewed, static source layers."""
import json, os, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-19/infrastructure-courtyard'
OUT=ROOT/'outputs/meeting-stage-five-six-2026-12-19/production'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
plan=json.loads((SRC/'motion-plan.json').read_bytes())
for seconds in [12,14]:
 p=OUT/f'neutral-{seconds}.mp4'
 if not p.exists():subprocess.run([ff,'-hide_banner','-v','error','-f','lavfi','-i',f'color=c=0xEEF5FF:s=1920x932:r=25:d={seconds}','-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',str(p)],check=True)
for film in plan['films']:
 for shot in film['shots']:
  for k in ['background','foreground','caption']:shot[k]=(ROOT/shot[k]).as_posix()
script="""pm=resolve.GetProjectManager();old=pm.GetCurrentProject()
assert not old or not old.IsRenderingInProgress()
name='Samolet Daily Life 2026-12-19'
assert pm.LoadProject(name) is None,'Inspect existing project before repeating'
p=pm.CreateProject(name);assert p
assert p.SetSetting('timelineResolutionWidth','1920') and p.SetSetting('timelineResolutionHeight','932')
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
for index,film in enumerate(plan['films'],1):
    frames=film['frames'];seconds=frames//25
    media=mp.ImportMedia([outdir+'/neutral-'+str(seconds)+'.mp4']);assert len(media)==1
    line=mp.CreateEmptyTimeline(str(index).zfill(2)+' '+film['id']);assert line and line.SetStartTimecode('00:00:00:00')
    item=mp.AppendToTimeline([{'mediaPoolItem':media[0],'startFrame':0,'endFrame':frames,'recordFrame':0,'trackIndex':1,'mediaType':1}])[0]
    assert item.GetDuration()==frames and line.GetEndFrame()==frames
    comp=item.AddFusionComp();assert comp;comp.Lock()
    try:
        pages=[]
        for shot in film['shots']:
            tag=shot['id'].replace('-','_');bg=loader(comp,shot['background'],'Background_'+tag,frames)
            photo=loader(comp,shot['foreground'],'Photo_'+tag,frames)
            tr=comp.AddTool('Transform');tr.SetAttrs({'TOOLS_Name':'NativePhotoMotion_'+tag});assert tr.ConnectInput('Input',photo)
            # Bounded expressions avoid accidental keys at the current Fusion frame.
            u='min(max((time-'+str(shot['start'])+')/'+str(shot['frames']-1)+',0),1)'
            tr.Size.SetExpression('1+0.025*('+u+')');tr.SetInput('Center',{1:.5,2:.5})
            page=merge(comp,bg,tr,'PhotoOverBackground_'+tag)
            cap=loader(comp,shot['caption'],'Caption2x_'+tag,frames)
            resize=comp.AddTool('BetterResize');resize.SetAttrs({'TOOLS_Name':'TextDownsample_'+tag});assert resize.ConnectInput('Input',cap)
            resize.SetInput('Width',1920);resize.SetInput('Height',932)
            pages.append(merge(comp,page,resize,'NativeCaption_'+tag))
            line.AddMarker(shot['start'],'Blue',shot['title'],shot['detail'],1)
        output=pages[0]
        for i,page in enumerate(pages[1:],1):
            at=film['shots'][i]['start'];output=merge(comp,output,page,'NativeDissolve_'+str(i))
            output.Blend.SetExpression('min(max((time-'+str(at-3)+')/6,0),1)')
        bridge=merge(comp,comp.FindTool('MediaIn1'),output,'TimelineMediaBridge')
        bridge.SetInput('Blend',1);assert comp.FindTool('MediaOut1').ConnectInput('Input',bridge)
    finally:comp.Unlock()
    assert p.SetCurrentTimeline(line)
    assert item.LoadFusionCompByName(item.GetFusionCompNameList()[0]);resolve.OpenPage('fusion')
    comp=item.GetFusionCompByIndex(1);comp.StartUndo('Activate native daily life composition')
    bridge=comp.FindTool('TimelineMediaBridge');bridge.SetInput('Blend',.999);bridge.SetInput('Blend',1);comp.EndUndo(True);resolve.OpenPage('edit')
    assert item.ExportFusionComp(srcdir+'/'+film['id']+'.comp',1)
    lines.append((line,film['id']))
assert pm.SaveProject() and pm.ExportProject(p.GetName(),srcdir+'/Daily-life.drp')
assert p.SetCurrentRenderMode(1) and p.SetCurrentRenderFormatAndCodec('mp4','H264')
jobs=[]
for line,ident in lines:
    assert p.SetCurrentTimeline(line)
    assert p.SetRenderSettings({'TargetDir':outdir,'CustomName':ident+'-native','SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1920,'FormatHeight':932,'FrameRate':25,'NetworkOptimization':True})
    job=p.AddRenderJob();assert job;jobs.append(job)
assert p.StartRendering(jobs,False)
result={'project':p.GetName(),'jobs':jobs,'timelines':[{'name':line.GetName(),'frames':line.GetEndFrame()}for line,ident in lines],'backup':srcdir+'/Daily-life.drp'}
"""
path=OUT/'assemble-requests.json';assert not path.exists(),'Inspect receipt before repeating'
path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(path)
