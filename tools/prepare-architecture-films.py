"""Prepare source-linked draft footage. Originals remain unchanged; Resolve animates it."""
import json,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-19/architecture-films'
SRC.mkdir(exist_ok=True);assert not (SRC/'story-plan.json').exists(),'Inspect the existing draft before repeating'
FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'
def font(n):return ImageFont.truetype(str(FONT/'CoFoSans-Medium.otf'),n)
def lines(d,text,n,width):
 out=['']
 for word in text.split():
  s=(out[-1]+' '+word).strip()
  if out[-1] and d.textlength(s,font=font(n))>width:out.append(word)
  else:out[-1]=s
 return out
def txt(d,x,y,text,n,width,color='white'):
 for s in lines(d,text,n,width):d.text((x,y),s,font=font(n),fill=color);y+=n+10
 return y
films=[
 {'id':'architecture-character','title':'Дом, который хочется узнавать','shots':[
  ['B07','media/brand/photo-2fb0e3924b0fdd9e0a9c.webp','Характер дома виден в деталях','Ритм окон, фактура фасада и детали у входа'],
  ['S76.1','media/brand/photo-2b8bef4f2d4f7fa6499f.webp','Возвращаться в знакомый дом','Днем и вечером дом выглядит по-разному'],
  ['S76.3','media/brand/photo-391bb54200e55324d85d.webp','Продолжить выбор взглядом из окна','Подберем корпус и направление окон под ваш день']]},
 {'id':'architecture-inside','title':'Что скрывается за фасадом','shots':[
  ['B07C','media/brand/photo-2fb0e3924b0fdd9e0a9c.webp','Облик снаружи. Устройство внутри','Конструкция, наружные стены и облицовка решают разные задачи'],
  ['B07C',None,'Три части одного дома','Несущая конструкция → наружная стена → отделка фасада'],
  ['S74.1','media/brand/photo-2fb0e3924b0fdd9e0a9c.webp','Связать устройство с вашей квартирой','Сверим план, инженерные точки и состав отделки по выбранному корпусу']]},
 {'id':'architecture-homecoming','title':'От входа до своей двери','shots':[
  ['U08','media/brand/photo-3ebe1c4c263855f64a98.webp','Вернуться с прогулки и покупками','Удобство начинается на пути к своему подъезду'],
  ['S76.2','media/deck/lobby.webp','Общие пространства тоже часть дома','Посмотрим, где встречать близких и собираться перед выходом','Интерьерная концепция из презентации проекта'],
  ['S75.1','media/deck/lift.webp','Продумать путь до своей двери','Коляска, покупки и крупные вещи: проверим проходы и лифт','Пример из презентации. Оснащение зависит от секции']]}]
for film in films:
 for i,shot in enumerate(film['shots']):
  scene,path,title,detail,*note=shot;ident=film['id']+'-'+str(i+1)
  photo=Image.new('RGB',(1920,1080),'#ECF4FC')
  if path:photo=ImageOps.fit(Image.open(ROOT/path).convert('RGB'),(1920,1080),method=Image.Resampling.LANCZOS)
  else:
   d=ImageDraw.Draw(photo)
   for j,(color,label) in enumerate([('#172E58','Несущая конструкция'),('#91AFBF','Наружная стена'),('#BF9A79','Фасадная отделка')]):
    x=190+j*540;d.rounded_rectangle((x,340,x+400,820),radius=20,fill=color)
    txt(d,x+30,430,label,37,340)
    if j<2:d.line((x+410,580,x+510,580),fill='#007BFC',width=6);d.polygon([(x+510,580),(x+490,568),(x+490,592)],fill='#007BFC')
   d.text((190,900),'Объяснительная схема. Состав и размеры проверяются по корпусу.',font=font(27),fill='#172E58')
  pp=SRC/(ident+'-photo.png');photo.save(pp)
  header=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(header)
  d.rounded_rectangle((55,50,1420,235),radius=20,fill=(23,46,88,235));d.rectangle((55,70,65,215),fill='#007BFC')
  y=txt(d,90,75,title,42,1280);txt(d,90,y+5,detail,29,1280,'#DDEEFF')
  if note:
   d.rounded_rectangle((55,980,1865,1040),radius=12,fill=(255,255,255,240));d.text((75,990),note[0],font=font(25),fill='#172E58')
  hp=SRC/(ident+'-header.png');header.save(hp)
  blank=SRC/'transparent.png'
  if not blank.exists():Image.new('RGBA',(1920,1080)).save(blank)
  film['shots'][i]={'id':ident,'scene':scene,'sourcePhoto':path,'title':title,'detail':detail,'note':note,'seconds':8,'frames':200,'start':i*200,'photo':pp.relative_to(ROOT).as_posix(),'annotations':blank.relative_to(ROOT).as_posix(),'header':hp.relative_to(ROOT).as_posix()}
 film.update(seconds=24,frames=600,status='draft-not-in-live-story')
(SRC/'story-plan.json').write_text(json.dumps({'films':films,'sources':['content/brand-2026-12-01/copy.json','content/brand-2026-12-01/sources/knowledge-base.md'],'review':'local Gemma plan review: outputs/architecture-linear-2026-12-19/gemma-response.json','limitations':['Conceptual three-part diagram is not the as-built section of a particular block','No acoustic/thermal/savings superiority claims','No unverified official mascot'],'integration':'Separate second increment; no replacement of live photos yet'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Three source-linked draft sequences, nine shots prepared')
