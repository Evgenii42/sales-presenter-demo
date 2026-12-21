"""Correct the inspected stadium illustration and export the final own project."""
import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3';OUT=ROOT/'outputs/route-film-v3-2026-12-18'
script="""pm=resolve.GetProjectManager()
p=pm.GetCurrentProject()
assert p and p.GetName()=='Samolet Route Photos 2026-12-18' and not p.IsRenderingInProgress()
mp=p.GetMediaPool()
clips=mp.GetRootFolder().GetClipList()
found=[c for c in clips if c.GetClipProperty('File Path').replace('\\\\','/').endswith('/stadiums-source-r2.mp4')]
assert len(found)==1,'Inspect project media before retrying'
"""+'replacement='+repr((OUT/'stadiums-source-r3.mp4').as_posix())+"""
assert found[0].ReplaceClip(replacement)
assert found[0].SetClipProperty('Data Level','Video')
t=p.GetCurrentTimeline()
assert t.GetStartFrame()==0 and t.GetEndFrame()==1100
assert p.SetCurrentRenderMode(1)
assert p.SetCurrentRenderFormatAndCodec('mp4','H264')
"""+'settings='+repr(dict(TargetDir=OUT.as_posix(),CustomName='route-photos-v3-native-final',SelectAllFrames=True,ExportVideo=True,ExportAudio=False,FormatWidth=1536,FormatHeight=746,FrameRate=25,NetworkOptimization=True))+'\nbackup='+repr((SRC/'Route-photos-v3-final.drp').as_posix())+"""
assert p.SetRenderSettings(settings)
job=p.AddRenderJob()
assert job
assert pm.SaveProject()
assert pm.ExportProject(p.GetName(),backup)
assert p.StartRendering([job],False)
result={'project':p.GetName(),'replacement':replacement,'frames':1100,'job':job,'backup':backup}
"""
path=OUT/'resolve-photo-final-requests.json';assert not path.exists()
assert not (SRC/'Route-photos-v3-final.drp').exists()
path.write_text(json.dumps([{'name':'run_script','arguments':{'script':script,'timeout':60}}],ensure_ascii=False,indent=2),encoding='utf-8')
print(path)
