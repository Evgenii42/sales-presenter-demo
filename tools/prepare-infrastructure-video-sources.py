"""Prepare static photo/caption layers for native Resolve production; no film is rendered."""
import hashlib,json,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'content/meeting-2026-12-16/infrastructure-video-sources';OUT.mkdir(parents=True,exist_ok=True)
plan=json.loads((ROOT/'outputs/stage-five-transcript-2026-12-18/video-production-plan.json').read_text(encoding='utf-8'))
FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Medium.otf'
f=ImageFont.truetype(str(FONT),34);small=ImageFont.truetype(str(FONT),25)
manifest=json.loads((ROOT/'content/brand-2026-12-01/manifest.json').read_text(encoding='utf-8'))
byPath={p['path']:p for p in manifest['photographs']}
def metadata(path):
 p=ROOT/path;im=Image.open(p)
 return {'path':path,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'dimensions':list(im.size),'embeddedMetadataKeys':list(im.info),'projectSourceManifest':byPath.get(path,{}).get('sources',[]),'identityStatus':'Original project source metadata' if path in byPath else 'Author-selected image; no independent named-venue identity asserted'}
result={'sourceVersion':2,'status':'static_source_layers_only_not_finished_films','width':1536,'height':746,'fps':25,'motion':'Native Resolve/Fusion, not baked here. Fixed caption while read; native transitions and photo motion.','clientCopyRule':plan['clientCopyRule'],'films':[]}
for film in plan['films'][:2]:
 folder=OUT/film['id'];folder.mkdir(exist_ok=True);row={k:v for k,v in film.items() if k!='scenes'};row['scenes']=[]
 for i,scene in enumerate(film['scenes']):
  asset=scene['assets'].get('hero');sources=[]
  if scene.get('collage'):
   photo=Image.new('RGB',(1536,746),'#172e58')
   for index,part in enumerate(scene['collage']):
    original=Image.open(ROOT/part['src']).convert('RGB');tile=ImageOps.fit(original,(504,746),Image.Resampling.LANCZOS)
    photo.paste(tile,(index*516,0));sources.append({**metadata(part['src']),'role':part['role']})
  else:
   assert asset and asset.get('kind')!='video',(film['id'],scene['scene'])
   path=ROOT/asset['src'];assert path.exists(),path
   original=Image.open(path).convert('RGB');photo=ImageOps.fit(original,(1536,746),Image.Resampling.LANCZOS);sources=[metadata(asset['src'])]
  prefix=f'{i+1:02d}-{scene["scene"]}'
  photoPath=folder/(prefix+'-photo-v2.png');captionPath=folder/(prefix+'-caption-v2.png');previewPath=folder/(prefix+'-preview-v2.png')
  photo.save(photoPath)
  layer=Image.new('RGBA',(1536,746),(0,0,0,0));d=ImageDraw.Draw(layer)
  text=scene['caption'];assert d.textlength(text,font=f)<1420
  for y in range(520,746):d.line((0,y,1536,y),fill=(8,28,53,int(210*(y-520)/226)))
  d.text((52,620),text,font=f,fill='white')
  assert d.textlength(scene['projectLink'],font=small)<1420
  d.text((52,680),scene['projectLink'],font=small,fill=(245,249,255))
  layer.save(captionPath);Image.alpha_composite(photo.convert('RGBA'),layer).convert('RGB').save(previewPath)
  row['scenes'].append({**scene,'frames':scene['seconds']*25,'sourceMetadata':sources,'preparedPhoto':photoPath.relative_to(ROOT).as_posix(),'captionLayer':captionPath.relative_to(ROOT).as_posix(),'preview':previewPath.relative_to(ROOT).as_posix(),'photoTreatment':'Fit/crop or explicit three-part collage to1536x746; no building/face generation or named-venue attribution for illustrative stock.'})
 result['films'].append(row)
(OUT/'source-graphics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'source-graphics-v2.json').write_bytes((OUT/'source-graphics.json').read_bytes())
sheet=Image.new('RGB',(1152,6*205),'white');d=ImageDraw.Draw(sheet)
for col,film in enumerate(result['films']):
 for i,scene in enumerate(film['scenes']):
  im=Image.open(ROOT/scene['preview']);im.thumbnail((564,182));sheet.paste(im,(col*576,i*205));d.text((col*576,i*205+184),f'{film["id"]} {i+1}: {scene["seconds"]} sec',fill='black')
sheet.save(ROOT/'outputs/stage-five-transcript-2026-12-18/own-films-source-contact-v2.jpg',quality=92)
print('Prepared',sum(len(f['scenes']) for f in result['films']),'scene photo/caption/preview layers; not rendered films')
