"""Author true native Fusion animation and chapter transitions through Resolve MCP."""
import argparse,json,pathlib
parser=argparse.ArgumentParser();parser.add_argument('--life',action='store_true');args=parser.parse_args()
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-motion-v4';OUT=ROOT/'outputs/route-motion-2026-12-18'
plan=json.loads((SRC/('motion-plan-life.json' if args.life else 'motion-plan.json')).read_text(encoding='utf-8'))
for scene in plan['scenes']:
 scene['base']=(ROOT/scene['base']).as_posix()
 for photo in scene['photos']:photo['path']=(ROOT/photo['path']).as_posix()
script="""pm=resolve.GetProjectManager();p=pm.GetCurrentProject()
assert p.GetName()=='Samolet Route Motion 2026-12-18' and not p.IsRenderingInProgress()
assert p.GetTimelineCount()==3,'Inspect previous own draft before repeating assembly'
mp=p.GetMediaPool()
"""+'source='+repr((OUT/'neutral-30s.mp4').as_posix())+"""
media=mp.ImportMedia([source]);assert len(media)==1
line=mp.CreateEmptyTimeline('03 Native animated routes 30s');assert line and line.SetStartTimecode('00:00:00:00')
item=mp.AppendToTimeline([{'mediaPoolItem':media[0],'startFrame':0,'endFrame':750,'recordFrame':0,'trackIndex':1,'mediaType':1}])[0]
assert item.GetDuration()==750 and line.GetEndFrame()==750
comp=item.AddFusionComp();assert comp
comp.Lock()
"""+'plan='+ascii(plan)+"""
def loader(path,name):
    # Lock suppresses Loader's automatic file dialog while setting Clip atomically.
    node=comp.AddTool('Loader');assert node
    node.SetAttrs({'TOOLS_Name':name})
    node.SetInput('Clip',path,1)
    node.SetInput('GlobalIn',0);node.SetInput('GlobalOut',749)
    node.SetInput('ClipTimeStart',0);node.SetInput('ClipTimeEnd',0)
    node.SetInput('HoldLastFrame',750)
    return node
def keyed(node,name,values):
    assert node.AddModifier(name,'BezierSpline')
    # Fusion seeds a spline at the current frame. Replace that seed explicitly.
    node.SetInput(name,values[0][1],0)
    for frame,value in values:node.SetInput(name,value,frame)
    return [node.GetInput(name,frame) for frame,value in values]
pages=[];checks=[]
for i,scene in enumerate(plan['scenes']):
    tag=scene['id'].replace('-','_')
    page=loader(scene['base'],'Base_'+tag)
    for j,photo in enumerate(scene['photos']):
        img=loader(photo['path'],'Photo_'+tag+'_'+str(j))
        tr=comp.AddTool('Transform');tr.SetAttrs({'TOOLS_Name':'Zoom_'+tag+'_'+str(j)})
        assert tr.ConnectInput('Input',img)
        pivot={1:photo['pivot'][0],2:photo['pivot'][1]}
        tr.SetInput('Pivot',pivot);tr.SetInput('Center',{1:0.5,2:0.5})
        sizes=keyed(tr,'Size',[(scene['start'],1),(scene['start']+scene['frames']-1,1.05)])
        merge=comp.AddTool('Merge');merge.SetAttrs({'TOOLS_Name':'Reveal_'+tag+'_'+str(j)})
        assert merge.ConnectInput('Background',page) and merge.ConnectInput('Foreground',tr)
        if photo['fadeFrames']:
            fades=keyed(merge,'Blend',[(photo['start'],0),(photo['start']+photo['fadeFrames'],1)])
        else:merge.SetInput('Blend',1);fades=[1,1]
        checks.append({'scene':scene['id'],'photo':photo['id'],'sizes':sizes,'fades':fades})
        page=merge
    if i:
        slide=comp.AddTool('Transform');slide.SetAttrs({'TOOLS_Name':'ChapterSlide_'+tag})
        assert slide.ConnectInput('Input',page)
        start=scene['start']-4
        expression='Point(0.5 + 0.022 * (1-min(max((time-'+str(start)+')/8,0),1))^3, 0.5)'
        slide.Center.SetExpression(expression)
        assert slide.Center.GetExpression()==expression
        page=slide
    pages.append(page)
out=pages[0]
for i,page in enumerate(pages[1:],1):
    mix=comp.AddTool('Merge');mix.SetAttrs({'TOOLS_Name':'ChapterTransition_'+str(i)})
    assert mix.ConnectInput('Background',out) and mix.ConnectInput('Foreground',page)
    at=plan['scenes'][i]['start']
    values=keyed(mix,'Blend',[(at-4,0),(at+4,1)])
    checks.append({'transition':i,'start':at-4,'end':at+4,'values':values})
    out=mix
assert comp.FindTool('MediaOut1').ConnectInput('Input',out)
comp.Unlock()
comp.StartUndo('Bind animation to timeline MediaIn')
bridge=comp.AddTool('Merge');bridge.SetAttrs({'TOOLS_Name':'TimelineMediaBridge'})
assert bridge.ConnectInput('Background',comp.FindTool('MediaIn1')) and bridge.ConnectInput('Foreground',out)
bridge.SetInput('Blend',0.999);bridge.SetInput('Blend',1)
assert comp.FindTool('MediaOut1').ConnectInput('Input',bridge)
comp.EndUndo(True)
assert p.SetCurrentTimeline(line)
for scene in plan['scenes']:assert line.AddMarker(scene['start'],'Blue',scene['title'],'Native Fusion chapter animation',1)
saved=pm.SaveProject()
result={'project':p.GetName(),'frames':line.GetEndFrame(),'fusionNodes':len(comp.GetToolList(False)),'animatedParameters':checks,'saveResult':saved}
"""
# A failed draft remains inspectable; unlock the comp even on script errors.
pre,rest=script.split('comp.Lock()\n',1);body,post=rest.split('comp.Unlock()\n',1)
script=pre+'comp.Lock()\ntry:\n'+''.join('    '+s+'\n' for s in body.splitlines())+'finally:\n    comp.Unlock()\n'+post
if args.life:
 script=script.replace("assert p.GetTimelineCount()==3,'Inspect previous own draft before repeating assembly'","assert not any(p.GetTimelineByIndex(i).GetName()=='04 Life linked routes 30s' for i in range(1,p.GetTimelineCount()+1))").replace('03 Native animated routes 30s','04 Life linked routes 30s')
path=OUT/('assemble-life-requests.json' if args.life else 'assemble-30-requests.json');assert not path.exists()
path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2),encoding='utf-8')
print(path)
