"""Static source preparation for the provided project photos and native montage."""
import json,pathlib,hashlib
from PIL import Image,ImageOps,ImageFilter,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-19/infrastructure-courtyard'
OUT=ROOT/'outputs/meeting-stage-five-six-2026-12-19/production';OUT.mkdir(exist_ok=True)
LAYER=SRC/'layers';LAYER.mkdir(exist_ok=True)
plan=json.loads((SRC/'story-plan.json').read_bytes());W,H=plan['width'],plan['height'];manifest=[]
fonts=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'
def font(size,regular=False):return ImageFont.truetype(str(fonts/('CoFoSans-Regular.otf'if regular else'CoFoSans-Medium.otf')),size*2)
def box(values):return tuple(round(x*2)for x in values)
def text(d,xy,value,size,color,regular=False):d.text(box(xy),value,font=font(size,regular),fill=color)
def save(image,name):
 p=LAYER/(name+'.png');image.save(p);return p.relative_to(ROOT).as_posix()
previews=[]
for film in plan['films']:
 at=0
 for shot in film['shots']:
  tag=film['id']+'-'+shot['id'];shot['start']=at;shot['frames']=shot['seconds']*25;at+=shot['frames']
  if shot['photo']:
   path=ROOT/shot['photo'];raw=Image.open(path).convert('RGB');sourceSize=list(raw.size)
   bg=ImageOps.fit(raw,(W,H),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(24));bg=Image.blend(bg,Image.new('RGB',(W,H),'#172E58'),.12)
   if shot.get('fit')=='contain':
    front=Image.new('RGBA',(W,H));scale=min((W-80)/raw.width,(H-80)/raw.height,1)
    photo=raw.resize((round(raw.width*scale),round(raw.height*scale)),Image.Resampling.LANCZOS);front.paste(photo,((W-photo.width)//2,(H-photo.height)//2))
   else:front=ImageOps.fit(raw,(W,H),Image.Resampling.LANCZOS,centering=tuple(shot.get('centering',[.5,.5]))).convert('RGBA')
   manifest.append(dict(film=film['id'],shot=shot['id'],source=shot['photo'],sha256=hashlib.sha256(path.read_bytes()).hexdigest(),sourceSize=sourceSize,kind='existing illustration'if shot.get('illustration')else'provided project photo',fit=shot.get('fit','cover')))
  else:
   bg=Image.new('RGB',(W,H),'#EEF5FF');fact=Image.new('RGBA',(W*2,H*2));fd=ImageDraw.Draw(fact)
   fd.rounded_rectangle(box((230,155,1690,650)),radius=52,fill='white',outline='#BFD8FF',width=4)
   # A factual address card, not a purported photograph of the pickup point.
   for x,y,r in [(850,235,20),(910,210,23),(975,210,23),(1035,235,20)]:fd.ellipse(box((x-r,y-r,x+r,y+r)),fill='#007BFC')
   fd.rounded_rectangle(box((880,250,1010,320)),radius=60,fill='#007BFC')
   text(fd,(400,360),'Пункт выдачи «Мокрый нос»',52,'#172E58')
   text(fd,(535,440),'Куприна, 34к2',54,'#007BFC')
   text(fd,(430,535),'Один из вариантов получения заказов в квартале',28,'#536580',True)
   front=fact.resize((W,H),Image.Resampling.LANCZOS)
   manifest.append(dict(film=film['id'],shot=shot['id'],kind='factual graphic',source=shot['source'],claim='pickup point, not a full retail store; no availability promise'))
  cap=Image.new('RGBA',(W*2,H*2));d=ImageDraw.Draw(cap)
  width=min(W-88,max(900,max(d.textlength(shot['title'],font=font(42)),d.textlength(shot['detail'],font=font(28,True)))/2+72))
  top=44 if shot.get('captionPlacement')=='top'else 720
  d.rounded_rectangle(box((44,top,44+width,top+168)),radius=32,fill=(23,46,88,240));d.rounded_rectangle(box((44,top,53,top+168)),radius=8,fill='#007BFC')
  assert d.textlength(shot['title'],font=font(42))<1748*2,shot['title']
  assert d.textlength(shot['detail'],font=font(28,True))<1748*2,shot['detail']
  text(d,(80,top+24),shot['title'],42,'white');text(d,(80,top+95),shot['detail'],28,'#DCEBFF',True)
  if shot.get('illustration'):
   label='Иллюстрация сценария';labelFont=font(24,True);x=3840-d.textlength(label,font=labelFont)-116
   d.rounded_rectangle((x-28,72,3780,160),radius=22,fill=(23,46,88,225));d.text((x,86),label,font=labelFont,fill='white')
  shot['background']=save(bg,tag+'-background');shot['foreground']=save(front,tag+'-photo');shot['caption']=save(cap,tag+('-caption-identified'if shot.get('illustration')else'-caption'))
  preview=bg.convert('RGBA');preview.alpha_composite(front);preview.alpha_composite(cap.resize((W,H),Image.Resampling.LANCZOS));preview.thumbnail((640,311));previews.append((tag,preview.copy()))
 assert at==film['frames']
(SRC/'motion-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(SRC/'source-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sheet=Image.new('RGB',(1280,((len(previews)+1)//2)*340),'white');d=ImageDraw.Draw(sheet)
for i,(tag,im)in enumerate(previews):x=i%2*640;y=i//2*340;sheet.paste(im,(x,y));d.text((x+10,y+314),tag,fill='black')
sheet.save(OUT/'storyboard-contact.jpg')
print('Prepared',len(previews),'static shots for',len(plan['films']),'native films')
