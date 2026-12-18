"""Prepare one guarded native Resolve/Fusion assembly and render request."""
import json, os, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-19/evgenii-routes';OUT=ROOT/'outputs/evgenii-route-review-2026-12-19'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
for seconds in [30,18]:
 p=OUT/f'neutral-{seconds}.mp4'
 if not p.exists():subprocess.run([ff,'-hide_banner','-v','error','-f','lavfi','-i',f'color=c=0xF4F6FC:s=1536x746:r=25:d={seconds}','-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',str(p)],check=True)
city=json.loads((SRC/'city-motion-plan.json').read_bytes());future=json.loads((SRC/'future-motion-plan.json').read_bytes())
for scene in city['scenes']:
 scene['base']=(ROOT/scene['base']).as_posix()
 for photo in scene['photos']:photo['path']=(ROOT/photo['path']).as_posix()
for key in ['local','network','labels','header']:future[key]=(ROOT/future[key]).as_posix()
name='Samolet Evgenii Routes 2026-12-19'
script="""pm=resolve.GetProjectManager();old=pm.GetCurrentProject()
assert not old or not old.IsRenderingInProgress()
assert pm.LoadProject("""+repr(name)+""") is None,'Inspect existing project before repeating assembly'
p=pm.CreateProject("""+repr(name)+""");assert p
assert p.SetSetting('timelineResolutionWidth','1536') and p.SetSetting('timelineResolutionHeight','746')
assert p.SetSetting('timelineFrameRate','25') and p.SetSetting('timelinePlaybackFrameRate','25')
mp=p.GetMediaPool()
"""+'city='+ascii(city)+'\nfuture='+ascii(future)+'\noutdir='+repr(OUT.as_posix())+'\nsrcdir='+repr(SRC.as_posix())+"""
def key(node,name,values):
    assert node.AddModifier(name,'BezierSpline')
    node.SetInput(name,values[0][1],0)
    for frame,value in values:node.SetInput(name,value,frame)
def loader(comp,path,name,frames):
    node=comp.AddTool('Loader');node.SetAttrs({'TOOLS_Name':name});node.SetInput('Clip',path,1)
    node.SetInput('GlobalIn',0);node.SetInput('GlobalOut',frames-1);node.SetInput('ClipTimeStart',0);node.SetInput('ClipTimeEnd',0);node.SetInput('HoldLastFrame',frames)
    return node
def merge(comp,bg,fg,name):
    node=comp.AddTool('Merge');node.SetAttrs({'TOOLS_Name':name});assert node.ConnectInput('Background',bg) and node.ConnectInput('Foreground',fg);return node
def timeline(name,seconds):
    media=mp.ImportMedia([outdir+'/neutral-'+str(seconds)+'.mp4']);assert len(media)==1
    line=mp.CreateEmptyTimeline(name);assert line and line.SetStartTimecode('00:00:00:00')
    item=mp.AppendToTimeline([{'mediaPoolItem':media[0],'startFrame':0,'endFrame':seconds*25,'recordFrame':0,'trackIndex':1,'mediaType':1}])[0]
    assert item.GetDuration()==seconds*25 and line.GetEndFrame()==seconds*25
    comp=item.AddFusionComp();assert comp;return line,item,comp
def finish(comp,out):
    # Keep Resolve's timeline MediaIn attached; otherwise renders can bypass Fusion.
    bridge=merge(comp,comp.FindTool('MediaIn1'),out,'TimelineMediaBridge');bridge.SetInput('Blend',.999);bridge.SetInput('Blend',1)
    assert comp.FindTool('MediaOut1').ConnectInput('Input',bridge)
line,item,comp=timeline('01 Clean destination stories 30s',30);comp.Lock()
try:
    pages=[]
    for scene in city['scenes']:
        tag=scene['id'].replace('-','_');page=loader(comp,scene['base'],'Base_'+tag,750)
        for i,photo in enumerate(scene['photos']):
            image=loader(comp,photo['path'],'Photo_'+tag+'_'+str(i),750)
            tr=comp.AddTool('Transform');tr.SetAttrs({'TOOLS_Name':'PhotoMotion_'+tag+'_'+str(i)});assert tr.ConnectInput('Input',image)
            tr.SetInput('Pivot',{1:photo['pivot'][0],2:photo['pivot'][1]});tr.SetInput('Center',{1:.5,2:.5})
            key(tr,'Size',[(scene['start'],1),(scene['start']+scene['frames']-1,1.035)])
            reveal=merge(comp,page,tr,'Reveal_'+tag+'_'+str(i))
            if photo['fadeFrames']:key(reveal,'Blend',[(photo['start'],0),(photo['start']+photo['fadeFrames'],1)])
            else:reveal.SetInput('Blend',1)
            page=reveal
        pages.append(page)
    output=pages[0]
    for i,page in enumerate(pages[1:],1):
        output=merge(comp,output,page,'ChapterTransition_'+str(i));at=city['scenes'][i]['start'];key(output,'Blend',[(at-4,0),(at+4,1)])
    finish(comp,output)
finally:comp.Unlock()
assert item.ExportFusionComp(srcdir+'/clean-city.comp',1)
for s in city['scenes']:line.AddMarker(s['start'],'Blue',s['title'],'Static graphic sources; native Fusion photo animation',1)
line2,item2,comp2=timeline('02 Project to Moscow metro 18s',18);comp2.Lock()
try:
    network=loader(comp2,future['network'],'GeographicMetroNetwork',450)
    camera=comp2.AddTool('Transform');camera.SetAttrs({'TOOLS_Name':'GeographicCameraPullback'});assert camera.ConnectInput('Input',network)
    px,py=future['pivot'];camera.SetInput('Pivot',{1:px,2:py})
    u='min(max((time-125)/225,0),1)';ease='('+u+'*'+u+'*(3-2*'+u+'))'
    size='16^(1-'+ease+')';camera.Size.SetExpression(size)
    camera.Center.SetExpression('Point(0.5+('+str(.5-px)+')*(1-'+ease+'),0.5+('+str(.5-py)+')*(1-'+ease+'))')
    local=loader(comp2,future['local'],'LocalProjectMapHighResolution',450)
    resize=comp2.AddTool('BetterResize');resize.SetAttrs({'TOOLS_Name':'RetinaDownsample'});assert resize.ConnectInput('Input',camera);resize.SetInput('Width',1536);resize.SetInput('Height',746)
    move=comp2.AddTool('Transform');move.SetAttrs({'TOOLS_Name':'HighResolutionLocalMapCamera'});assert move.ConnectInput('Input',local)
    move.Size.SetExpression('('+size+')/16');move.Center.SetExpression('Point(0.5+('+str(px-.5)+')*'+ease+',0.5+('+str(py-.5)+')*'+ease+')')
    output=merge(comp2,resize,move,'LocalToNetworkReveal');output.Blend.SetExpression('1-min(max((time-175)/100,0),1)')
    labels=loader(comp2,future['labels'],'NetworkOrientationLabels',450)
    output=merge(comp2,output,labels,'ShowInterchangesAfterPullback');key(output,'Blend',[(0,0),(325,0),(350,1)])
    header=loader(comp2,future['header'],'GeographyTitleAndStatus',450);output=merge(comp2,output,header,'StableGeographicLegend')
    finish(comp2,output)
finally:comp2.Unlock()
assert item2.ExportFusionComp(srcdir+'/future-map.comp',1)
for at,label in [(0,'Project, Sosenki, Novomoskovskaya'),(125,'Pull back to the full geographic metro network'),(350,'BKL and MCC connections; final hold')]:line2.AddMarker(at,'Green',label,'Native Fusion camera, one geographic coordinate system',1)
assert pm.SaveProject()
assert pm.ExportProject(p.GetName(),srcdir+'/Evgenii-routes.drp')
assert p.SetCurrentRenderMode(1) and p.SetCurrentRenderFormatAndCodec('mp4','H264')
jobs=[]
for timeline,name in [(line,'clean-city-native-r3'),(line2,'future-map-native-r5')]:
    assert p.SetCurrentTimeline(timeline)
    activeItem=timeline.GetItemListInTrack('video',1)[0];activeItem.LoadFusionCompByName(activeItem.GetFusionCompNameList()[0]);resolve.OpenPage('fusion');activeComp=activeItem.GetFusionCompByIndex(1)
    activeComp.StartUndo('Activate native composition after assembly');bridge=activeComp.FindTool('TimelineMediaBridge');bridge.SetInput('Blend',.999);bridge.SetInput('Blend',1);activeComp.EndUndo(True);resolve.OpenPage('edit')
    assert p.SetRenderSettings({'TargetDir':outdir,'CustomName':name,'SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1536,'FormatHeight':746,'FrameRate':25,'NetworkOptimization':True})
    job=p.AddRenderJob();assert job;jobs.append(job)
assert p.StartRendering(jobs,False)
result={'project':p.GetName(),'jobs':jobs,'timelines':[{'name':line.GetName(),'frames':line.GetEndFrame(),'nodes':len(comp.GetToolList(False))},{'name':line2.GetName(),'frames':line2.GetEndFrame(),'nodes':len(comp2.GetToolList(False))}],'backup':srcdir+'/Evgenii-routes.drp'}
"""
path=OUT/'assemble-requests.json';assert not path.exists(),'Inspect existing receipt before repeating'
path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(path)
