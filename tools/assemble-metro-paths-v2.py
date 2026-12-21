"""Build a native Resolve request. Never overwrite an existing composition or receipt."""
import json,pathlib,subprocess,sys,os
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-19/evgenii-routes/metro-paths-v2';OUT=ROOT/'outputs/metro-paths-v2-2026-12-19'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg
neutral=OUT/'neutral-22.mp4'
if not neutral.exists():subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-f','lavfi','-i','color=c=0xF4F6FC:s=1536x746:r=25:d=22','-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',str(neutral)],check=True)
plan=json.loads((SRC/'motion-plan.json').read_bytes())
for route in plan['paths']:route['setting']=(ROOT/route['setting']).as_posix()
for key in ['network','local','labels','header','bklCaption','mccCaption','dots','cta']:plan[key]=(ROOT/plan[key]).as_posix()
old=(ROOT/'tools/assemble-evgenii-route-review.py').read_text(encoding='utf-8')
helpers=old[old.index('def key(node,'):old.index("line,item,comp=timeline(")]
script="pm=resolve.GetProjectManager();p=pm.GetCurrentProject();assert p.GetName()=='Samolet Metro Paths V2 2026-12-19' and not p.IsRenderingInProgress();mp=p.GetMediaPool()\n"
script+='plan='+ascii(plan)+'\noutdir='+repr(OUT.as_posix())+'\nsrcdir='+repr(SRC.as_posix())+'\n'+helpers
script+='''
line,item,comp=timeline('Metro connections and personal address 22s',22)
comp.Lock()
try:
 network=loader(comp,plan['network'],'ThinGeographicNetwork',550)
 camera=comp.AddTool('Transform');camera.SetAttrs({'TOOLS_Name':'CameraPullback'});assert camera.ConnectInput('Input',network)
 px,py=plan['pivot'];camera.SetInput('Pivot',{1:px,2:py})
 u='min(max((time-75)/175,0),1)';ease='('+u+'*'+u+'*(3-2*'+u+'))';size='16^(1-'+ease+')'
 camera.Size.SetExpression(size);camera.Center.SetExpression('Point(0.5+('+str(.5-px)+')*(1-'+ease+'),0.5+('+str(.5-py)+')*(1-'+ease+'))')
 resize=comp.AddTool('BetterResize');resize.SetAttrs({'TOOLS_Name':'RetinaDownsample'});assert resize.ConnectInput('Input',camera);resize.SetInput('Width',1536);resize.SetInput('Height',746)
 local=loader(comp,plan['local'],'LocalProjectDetail',550)
 move=comp.AddTool('Transform');assert move.ConnectInput('Input',local);move.Size.SetExpression('('+size+')/16');move.Center.SetExpression('Point(0.5+('+str(px-.5)+')*'+ease+',0.5+('+str(py-.5)+')*'+ease+')')
 output=merge(comp,resize,move,'LocalToNetwork');output.Blend.SetExpression('1-min(max((time-140)/90,0),1)')
 labels=loader(comp,plan['labels'],'OverviewLabels',550);output=merge(comp,output,labels,'OverviewOnly');key(output,'Blend',[(0,0),(245,0),(260,1),(265,1),(275,0)])
 header=loader(comp,plan['header'],'FutureStatusAndAttribution',550);output=merge(comp,output,header,'PersistentSourceLegend')
 for route in plan['paths']:
  name='Draw_'+route['id']
  mask=comp.AddTool('PolylineMask');assert mask.LoadSettings(route['setting']);mask.SetAttrs({'TOOLS_Name':name})
  mask.WriteLength.SetExpression('min(max((time-'+str(route['start'])+')/'+str(route['end']-route['start'])+',0),1)')
  color=route['color'];rgb=[int(color[i:i+2],16)/255 for i in [1,3,5]]
  ink=comp.AddTool('Background');ink.SetAttrs({'TOOLS_Name':'Ink_'+route['id']});ink.SetInput('Width',1536);ink.SetInput('Height',746)
  for field,value in zip(['TopLeftRed','TopLeftGreen','TopLeftBlue'],rgb):ink.SetInput(field,value)
  ink.SetInput('TopLeftAlpha',1);assert ink.ConnectInput('EffectMask',mask)
  output=merge(comp,output,ink,'Route_'+route['id'])
  if route['id'].startswith('bkl'):key(output,'Blend',[(0,1),(370,1),(385,.35)])
 dots=loader(comp,plan['dots'],'AllElevenTroitskayaStationDots',550);output=merge(comp,output,dots,'StationDotsAboveRoutes');key(output,'Blend',[(0,0),(240,0),(260,1)])

 for route in plan['paths']:
  if 'headCenterExpression' not in route:continue
  for diameter,color in [(12,[1,1,1]),(8,[0,.482,.988])]:
   mask=comp.AddTool('EllipseMask');mask.SetAttrs({'TOOLS_Name':'MovingHeadMask_'+route['id']+'_'+str(diameter)});mask.SetInput('Width',diameter/1536);mask.SetInput('Height',diameter/1536);mask.Center.SetExpression(route['headCenterExpression'])
   ink=comp.AddTool('Background');ink.SetInput('Width',1536);ink.SetInput('Height',746)
   for field,value in zip(['TopLeftRed','TopLeftGreen','TopLeftBlue'],color):ink.SetInput(field,value)
   ink.SetInput('TopLeftAlpha',1);assert ink.ConnectInput('EffectMask',mask);output=merge(comp,output,ink,'MovingHead_'+route['id']+'_'+str(diameter));output.Blend.SetExpression('iif(time<'+str(route['start'])+',0,iif(time>'+str(route['end']+4)+',0,min(1,('+str(route['end']+4)+'-time)/4)))')
 for tag,field,values in [('BKL','bklCaption',[(0,0),(265,0),(275,1),(365,1),(375,0)]),('MCC','mccCaption',[(0,0),(365,0),(375,1)]),('PersonalAddress','cta',[(0,0),(475,0),(490,1)])]:
  layer=loader(comp,plan[field],tag+'Caption',550);output=merge(comp,output,layer,tag+'CaptionReveal');key(output,'Blend',values)
 finish(comp,output)
finally:comp.Unlock()
item.LoadFusionCompByName(item.GetFusionCompNameList()[0]);resolve.OpenPage('fusion');comp.StartUndo('Activate native route drawing');bridge=comp.FindTool('TimelineMediaBridge');bridge.SetInput('Blend',.999);bridge.SetInput('Blend',1);comp.EndUndo(True);resolve.OpenPage('edit')
assert p.SetSetting('timelineResolutionWidth','1920') and p.SetSetting('timelineResolutionHeight','932');comp.SetPrefs({'Comp.FrameFormat.Width':1920,'Comp.FrameFormat.Height':932})
def fit(node,name):
 r=comp.AddTool('BetterResize');r.SetAttrs({'TOOLS_Name':name});assert r.ConnectInput('Input',node);r.SetInput('Width',1920);r.SetInput('Height',932);return r
node=comp.FindTool('ThinGeographicNetwork')
node=comp.FindTool('LocalProjectDetail')
assert comp.FindTool('Transform1').ConnectInput('Input',fit(node,'QualityFit_LocalProjectDetail'))
node=comp.FindTool('OverviewLabels')
assert comp.FindTool('OverviewOnly').ConnectInput('Foreground',fit(node,'QualityFit_OverviewLabels'))
node=comp.FindTool('FutureStatusAndAttribution')
assert comp.FindTool('PersistentSourceLegend').ConnectInput('Foreground',fit(node,'QualityFit_FutureStatusAndAttribution'))
node=comp.FindTool('AllElevenTroitskayaStationDots')
assert comp.FindTool('StationDotsAboveRoutes').ConnectInput('Foreground',fit(node,'QualityFit_AllElevenTroitskayaStationDots'))
node=comp.FindTool('BKLCaption')
assert comp.FindTool('BKLCaptionReveal').ConnectInput('Foreground',fit(node,'QualityFit_BKLCaption'))
node=comp.FindTool('MCCCaption')
assert comp.FindTool('MCCCaptionReveal').ConnectInput('Foreground',fit(node,'QualityFit_MCCCaption'))
node=comp.FindTool('PersonalAddressCaption')
assert comp.FindTool('PersonalAddressCaptionReveal').ConnectInput('Foreground',fit(node,'QualityFit_PersonalAddressCaption'))
comp.FindTool('RetinaDownsample').SetInput('Width',1920);comp.FindTool('RetinaDownsample').SetInput('Height',932)
for node in comp.GetToolList(False).values():
 reg=node.GetAttrs().get('TOOLS_RegID')
 if reg=='Background':node.SetInput('UseFrameFormatSettings',0);node.SetInput('Width',1920);node.SetInput('Height',932)
 if reg in ['PolylineMask','EllipseMask']:node.SetInput('MaskWidth',1920);node.SetInput('MaskHeight',932)
assert comp.FindTool('TimelineMediaBridge').ConnectInput('Background',fit(comp.FindTool('MediaIn1'),'QualityTimelineBackground'))

assert item.ExportFusionComp(srcdir+'/metro-final.comp',1)
assert pm.SaveProject() and pm.ExportProject(p.GetName(),srcdir+'/Metro-final.drp')
assert p.SetCurrentRenderMode(1) and p.SetCurrentRenderFormatAndCodec('mp4','H264')
assert p.SetRenderSettings({'TargetDir':outdir,'CustomName':'metro-final-native','SelectAllFrames':True,'ExportVideo':True,'ExportAudio':False,'FormatWidth':1920,'FormatHeight':932,'FrameRate':25,'NetworkOptimization':True})
job=p.AddRenderJob();assert job and p.StartRendering([job],False)
result={'project':p.GetName(),'timeline':line.GetName(),'frames':line.GetEndFrame(),'nodes':len(comp.GetToolList(False)),'job':job,'nativeMasks':[comp.FindTool('Draw_'+r['id']).GetInput('WriteLength',r['end'])for r in plan['paths']]}
'''
request=OUT/'assemble-request.json';assert not request.exists(),'Inspect receipt before repeating'
request.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2),encoding='utf-8')
print(request)
