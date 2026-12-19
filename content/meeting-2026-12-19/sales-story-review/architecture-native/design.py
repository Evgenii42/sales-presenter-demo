from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import math,json,random
P=Path(__file__).resolve().parent
art=P/'art'
S=2
def canvas():return Image.new('RGBA',(1920,1080))
def xy(box):return tuple(round(v*S) for v in box)
class Pen:
 def __init__(self,im):self.d=ImageDraw.Draw(im)
 def rect(self,b,c,r=0):self.d.rounded_rectangle(xy(b),radius=r*S,fill=c)
 def oval(self,b,c):self.d.ellipse(xy(b),fill=c)
 def poly(self,pts,c):self.d.polygon([xy(p) for p in pts],fill=c)
 def line(self,pts,c,w=1):self.d.line([xy(p) for p in pts],fill=c,width=round(w*S),joint='curve')
 def text(self,x,y,s,size,c,med=False):
  font=ImageFont.truetype(str(P/'fonts'/('CoFoSans-Medium.otf' if med else 'CoFoSans-Regular.otf')),size*S)
  self.d.multiline_text(xy((x,y)),s,font=font,fill=c,spacing=3*S)
navy='#132c48';paper='#f5f2ea';amber='#ffbc70';blue='#007bfc';stone='#aba293';dark='#263b4b'
assets={};films={};used=set()
def save(name,im):
 if name in assets:return
 box=im.getbbox();assert box,name
 sprite=im.crop(box);sprite.save(art/(name+'.png'))
 w,h=sprite.size
 (art/(name+'.paper2dsprites')).write_text(json.dumps({'meta':{'app':'Samolet','image':name+'.png'},'frames':{name:{'frame':{'x':0,'y':0,'w':w,'h':h},'trimmed':False,'rotated':False}}}))
 assets[name]=[(box[0]+box[2])/2,(box[1]+box[3])/2,w,h]
def draw(name,fn):
 im=canvas();fn(Pen(im));save(name,im)
def grad(top,bottom):
 im=Image.new('RGB',(1,1080));im.putdata([tuple(round(a+(b-a)*y/1079) for a,b in zip(top,bottom)) for y in range(1080)]);return im.resize((1920,1080)).convert('RGBA')
for n in [0,1,6]:
 im=ImageOps.fit(Image.open(P/f'refs/photo{n}.webp'),(1920,1080)).convert('RGBA')
 save('photo'+str(n),im)
save('studio',grad((249,247,239),(224,220,209)))
# Architectural illustration in evening light, built as independent registered cels.
im=grad((28,54,87),(136,146,146));p=Pen(im);p.oval((749,55,787,93),'#f7deb3')
rng=random.Random(37)
for j in range(58):
 x=rng.randrange(960);y=rng.randrange(180);p.oval((x,y,x+1,y+1),'#c6c9bd')
for j in range(27):
 x=j*37;y=rng.randrange(151,229);p.rect((x,y,x+35,310),'#40546b')
 for k in range(4):
  if rng.random()>.4:p.rect((x+6+k*7,y+9,x+9+k*7,y+14),'#d4b790')
save('sky',im)
def room(p):
 p.rect((0,0,120,540),'#52616c');p.rect((0,0,960,41),'#52616c');p.rect((620,0,960,400),'#70818a')
 for x in (104,288,462,613):p.rect((x,40,x+8,267),'#cabaa6')
 p.rect((100,263,628,276),'#ebd8b9');p.rect((0,277,630,398),'#7d8a8a')
 p.poly([(0,395),(960,389),(960,540),(0,540)],'#b58b6c')
 for k in range(14):p.line([(k*98-220,540),(k*68+20,396)],'#9f795f')
 p.rect((656,63,772,201),'#b6a08d');p.rect((662,69,766,195),'#eed7b2');p.oval((680,88,740,148),'#ba795b');p.poly([(663,178),(708,125),(765,176),(765,195),(663,195)],'#7b9092')
 p.line([(463,0),(463,83)],'#504b46',2);p.poly([(443,83),(484,83),(510,125),(416,125)],'#d8a36d');p.oval((417,119,509,130),'#ffdb9f')
 p.poly([(269,314),(631,314),(668,329),(246,329)],'#e5c09a');p.rect((246,329,668,337),'#986f53')
 for x in (267,633):p.poly([(x,337),(x+11,337),(x+7,425),(x,425)],'#765544')
 p.oval((799,365,932,388),'#63737a');p.rect((813,330,924,372),'#bca48e',12)
 for j in range(7):
  x=851+j*2;y=312-j*4;p.line([(865,336),(x,280-j*7)],'#4e675e',2);p.oval((x-15,y-32,x+2,y-2),'#708575')
draw('room',room)
def tea(p):
 p.oval((478,308,556,319),'#b49576');p.oval((484,307,554,314),'#efdeca');p.oval((531,279,555,301),'#f5e7d1');p.oval((534,282,549,297),'#87908b');p.rect((491,275,538,311),'#f4e6cf',9);p.oval((491,272,538,281),'#fff2db');p.oval((495,274,534,280),'#915f3c')
draw('cup',tea)
for j in range(3):
 def steam(p,j=j):p.line([(504+j*8+math.sin(k/5+j)*2.5,268-k) for k in range(18+j*3)],'#f0dac0',1.4)
 draw('steam'+str(j),steam)
def desk(p):
 p.poly([(387,276),(452,276),(466,310),(400,310)],'#385469');p.line([(399,311),(481,311)],'#d3cdc3',3)
 p.rect((461,264,494,327),'#435b6b',12);p.rect((470,294,479,320),'#8d6656')
 p.poly([(473,251),(490,249),(512,307),(464,307)],'#ba7a60');p.rect((476,241,487,256),'#be896d');p.oval((465,217,493,246),'#dfac87');p.poly([(465,236),(463,224),(469,215),(482,213),(493,222),(491,230),(486,223),(471,225)],'#4d4140')
 p.line([(489,268),(478,290),(450,298)],'#dfa681',6);p.line([(488,226),(489,236),(478,241)],'#253b4e',2)
 p.rect((675,36,688,400),'#c8b9a5');p.rect((698,297,937,365),'#d2ac8d',12);p.rect((698,313,937,350),'#8c9c9c',9);p.oval((724,273,754,300),'#e4b891');p.poly([(749,291),(805,281),(856,305),(881,313),(735,313)],'#b4c2b5')
 p.poly([(772,273),(785,277),(798,269),(799,283),(785,290),(773,288)],'#f6eacb')
draw('desk',desk)
def facade(p):
 p.poly([(349,77),(792,77),(848,100),(848,395),(349,395)],'#ac826c')
 for k in range(7):
  x=356+61*k;p.rect((x,83,x+54,393),['#b18b75','#c5a38c','#987765'][k%3])
  for j in range(5):
   y=94+j*60;p.rect((x+7,y,x+43,y+41),'#405465');p.line([(x+25,y),(x+25,y+41)],'#a2a8a3',2)
 p.poly([(792,77),(848,100),(848,395),(792,395)],'#866e63')
draw('elevation',facade)
for k in range(7):
 def lights(p,k=k):
  x=363+k*61
  for j in (k%5,(k+2)%5):
   y=94+j*60;p.rect((x,y,x+36,y+41),'#ffce87');p.line([(x+18,y),(x+18,y+41)],'#aa8968',2)
 draw('lights'+str(k),lights)
# Exploded wall sample: each leaf has a physical edge, surface texture and window reveal.
def prism(p,x,y,w,h,depth,colors):
 a,b,c=colors;p.rect((x,y,x+w,y+h),a);p.poly([(x+w,y),(x+w+depth,y-depth*.53),(x+w+depth,y+h-depth*.53),(x+w,y+h)],b);p.poly([(x,y),(x+depth,y-depth*.53),(x+w+depth,y-depth*.53),(x+w,y)],c)
for k,x in enumerate((383,495,613,737)):
 def leaf(p,k=k,x=x):
  colors=[('#a5aaab','#6e797d','#cdd0cd'),('#c1afa0','#968c82','#dbcec0'),('#dcb959','#a4863e','#ecd497'),('#a67860','#795a50','#d1a68c')][k]
  if k==0:
   for dx in (0,64):prism(p,x+dx,135,14,198,28,colors)
   for y in (129,330):prism(p,x-6,y,94,13,28,colors)
   return
  prism(p,x,132,88,208,20,colors)
  if k==1:
   for row in range(7):
    y=140+row*28;p.line([(x,y),(x+88,y)],colors[1]);v=x+(25 if row%2 else 60);p.line([(v,y),(v,y+27)],colors[1])
  if k==2:
   for row in range(38):p.line([(x+v,135+row*5.3+1.4*math.sin(v/4+row)) for v in range(88)],colors[2])
  if k==3:
   for y in (184,236,288):p.line([(x,y),(x+88,y)],colors[1])
   p.rect((x+13,177,x+72,253),'#e1d8c9');p.rect((x+18,182,x+67,248),'#6d8897');p.line([(x+42,182),(x+42,248)],'#e0d8ca',3)
 draw('wall'+str(k),leaf)
def arc(p,i):
 pts=[(489+(29+i*23)*math.cos(t/100),240+(29+i*23)*math.sin(t/100)) for t in range(-57,58,3)];p.line(pts,'#ffdb8e',3)
for i in range(6):draw('wave'+str(i),lambda p,i=i:arc(p,i))
draw('impact',lambda p:p.poly([(537,376),(560,376),(574,383),(598,386),(598,393),(536,393)],'#353e4a'))
def floor(p):
 p.rect((60,397,930,420),'#6c7271')
 for x in range(65,930,14):p.line([(x,417),(x+8,402)],'#acaba0')
draw('slab',floor)
draw('pulse',lambda p:p.oval((0,0,12,12),'#ffd07f'))
def footer(name,kicker,title,body,studio):
 im=canvas();p=Pen(im)
 if studio:
  p.text(40,64,kicker,15,blue,True);p.text(38,115,title,38,navy,True);p.text(40,255,body,20,navy)
 else:
  # Feather the scrim around the actual copy, leaving the rest of the photograph at source exposure.
  import numpy as np
  right=max(42+ImageFont.truetype(str(P/'fonts'/'CoFoSans-Medium.otf'),78).getlength(title)/2,
            42+ImageFont.truetype(str(P/'fonts'/'CoFoSans-Regular.otf'),42).getlength(body)/2,280)
  y,x=np.ogrid[:1080,:1920]
  horizontal=np.clip((2*right+240-x)/240,0,1)
  vertical=np.minimum(np.clip((y-638)/114,0,1),np.clip((1088-y)/114,0,1))
  alpha=(165*horizontal*vertical).astype('uint8')
  shade=Image.new('RGBA',im.size,(13,27,39));shade.putalpha(Image.fromarray(alpha));im.alpha_composite(shade);p.text(42,371,kicker,14,'#9bd5ff',True);p.text(40,397,title,39,'#ffffff',True);p.text(42,464,body,21,'#f7f5ef')
 save(name,im)
def shot(f,a,b,kicker,title,body,mode):
 global curr,start,end
 start=a*25;end=b*25;curr=[];films.setdefault(f,[]).append(dict(start=start,end=end,title=title.replace('\n',' '),layers=curr))
 name={('character',16):'FacadeDetailsTitle',('sound',0):'FacadeEveningTitle'}.get((f,a),f+'Title'+str(a));footer(name,kicker,title,body,mode=='studio');return name
def obj(n,keys=None,z=None):
 # Transform keys are offsets in 1080p pixels from the registered cel pivot.
 curr.append(dict(asset=n,z=len(curr) if z is None else z,keys=keys or [[0,0,0,1]]))
def lift(n,delay=0,dx=0,dy=0):obj(n,[[0,dx,dy,1],[delay,dx,dy,1],[delay+22,0,0,1]] if delay else [[0,dx,dy,1],[22,0,0,1]])
def still(n):obj(n,[[0,0,0,1.025],[end-start-1,-8,-4,1.07]])
def interior(acoustic=False):
 obj('sky');obj('room');obj('desk' if acoustic else 'cup')
 if not acoustic:
  for k in range(3):obj('steam'+str(k),[[j,math.sin(j/10+k)*4,math.sin(j/17+k)*5,1] for j in range(0,end-start,9)])
def plate(k):
 obj('studio')
 for j in range(k+1):lift('wall'+str(j),dx=90,dy=-32) if j==k else obj('wall'+str(j))
f='character'
n=shot(f,0,5,'ЭКО БУНИНО   /   АРХИТЕКТУРА','От двора — к своей двери','Мы посмотрели, что есть рядом. Теперь заглянем в сам дом.','photo');still('photo1');obj(n)
n=shot(f,5,9,'ВОЗВРАЩЕНИЕ ДОМОЙ','Одно окно. Потом еще одно.','Глаз находит знакомый ритм фасада.','photo');still('photo0');obj(n)
n=shot(f,9,16,'ВЕЧЕРНИЙ РИТМ   /   ИЛЛЮСТРАЦИЯ','Когда в окнах загорается свет','В каждом окне начинается чей-то вечер.','photo');obj('sky');lift('elevation',dy=42)
for k in range(7):obj('lights'+str(k),[[0,0,0,0],[20+k*12,0,0,0],[33+k*12,0,0,1]])
obj(n)
n=shot(f,16,23,'ЭКО БУНИНО   /   ФАСАД','Детали, которые узнаешь каждый день','Темные рамы и теплые оттенки фасада.','photo');still('photo6');obj(n)
f='warmth'
n=shot(f,0,3,'ЭКО БУНИНО   /   СНАРУЖИ','За окном вечереет','Заглянем за фасад.','photo');still('photo0');obj(n)
n=shot(f,3,7,'ТЕПЛЫЙ ВЕЧЕР   /   ИЛЛЮСТРАЦИЯ','Чай уже на столе','Из чего складывается ощущение тепла у окна?','photo');interior();obj(n)
for a,b,k,title,body in [(7,11,0,'Что держит\nэтаж?','Колонны и плиты\nпринимают нагрузку.'),(11,15,1,'Что закрывает\nдом снаружи?','Блоки заполняют\nпространство каркаса.'),(15,20,2,'Как сохранить\nтепло?','Минеральная вата\nзамедляет передачу\nтепла наружу.'),(20,24,3,'А у окна?','Важен стык окна\nсо стеной. Облицовка\nзащищает фасад.')]:
 n=shot(f,a,b,'УСТРОЙСТВО ДОМА   /   СХЕМА',title,body,'studio');plate(k);obj(n)
n=shot(f,24,29,'СНОВА ДОМА','Можно допить чай','Состав стены и оконный узел уточним для выбранного корпуса.','photo');interior();obj(n)
f='sound'
n=shot(f,0,3,'ЭКО БУНИНО   /   ВЕЧЕР','За этим фасадом - свой вечер','Один еще на связи. Другому уже пора спать.','photo');still('photo6');obj(n)
for a,b,title,body in [(3,8,'Еще один звонок','В соседней комнате уже читают перед сном.'),(8,13,'Голос идет по воздуху','Звуковая волна заставляет перегородку колебаться.'),(13,18,'У шага другой путь','Удар передается полу и дальше — перекрытию.'),(18,24,'Звук может обойти стену','Колебания переходят с перекрытия на стену через их стык.'),(24,29,'Где устроить спальню?','Посмотрим план этажа и уточним устройство стен и пола.')]:
 n=shot(f,a,b,'У КАЖДОГО СВОЕ ЗАНЯТИЕ   /   ИЛЛЮСТРАЦИЯ',title,body,'photo');interior(True)
 if a==8:
  for k in range(6):obj('wave'+str(k),[[j,0,0,round(max(0,math.sin((j-k*5)*math.pi/40)),3)] for j in range(0,125,4)])
 if a in (13,18):
  obj('slab')
  if a==13:obj('impact',[[j,0,-abs(math.sin(j*math.pi/25))*51,1] for j in range(0,125,3)])
  for k in range(3):
   obj('pulse',[[j,(548+((j+k*16)%48)/48*134)*2,799,1] if a==13 else [j,1360,798-((j+k*16)%48)*4,1] for j in range(0,end-start,2)])
 obj(n)
def acoustic_diagram(p):
 # Section through two adjacent spaces, cropped at the point of impact.
 p.rect((365,102,914,321),'#e1e6e5',7);p.rect((698,102,914,321),'#d5ddda',5)
 p.rect((369,304,913,311),'#bc9574');p.rect((369,311,913,335),'#9babae')
 for x in range(374,899,18):p.line([(x,331),(x+12,315)],'#71848a')
 p.rect((683,103,701,307),'#9babae')
 for y in range(110,292,15):p.line([(684,y+8),(699,y)],'#788e95')
 p.text(381,111,'ИСТОЧНИК',12,'#526776',True);p.text(735,111,'ЗА СТЕНОЙ',12,'#526776',True)
 p.line([(718,276),(728,276),(728,257),(741,257),(741,276),(898,276)],'#8e9e9e',3)
draw('SectionRoom',acoustic_diagram)
def voice(p):
 p.rect((437,193,505,269),'#b87e67',20);p.rect((455,178,475,202),'#c58a6e')
 p.oval((446,147,484,188),'#dda882');p.poly([(445,169),(442,155),(453,144),(467,142),(484,154),(479,160),(461,155),(451,174)],'#443d3d')
 p.oval((475,162,479,166),navy);p.line([(479,175),(484,175)],'#925e50',2)
 p.rect((406,236,542,243),'#947963');p.poly([(481,210),(516,210),(511,236),(475,236)],'#678696')
draw('VoiceSource',voice)
def shoe(p):
 p.poly([(450,144),(513,144),(499,227),(504,269),(477,284),(460,236)],'#52697a')
 p.poly([(477,262),(502,258),(511,272),(538,279),(542,289),(474,289)],'#a17359')
 p.line([(474,290),(542,290)],'#3a4b55',4)
draw('Footfall',shoe)
for k in range(5):
 def air(p,k=k):
  r=24+34*k;p.line([(493+r*math.cos(i/100),177+r*.58*math.sin(i/100)) for i in range(-61,62,3)],'#428bc1',3)
 draw('Air'+str(k),air)
draw('SeamPulse',lambda p:p.oval((0,0,12,12),'#ffba62'))
draw('SeamTrack',lambda p:p.line([(508,315),(690,315),(690,193)],'#f3e0b7',4))
for si in (2,3,4):
 shotdata=films['sound'][si];a=shotdata['start'];b=shotdata['end'];curr=shotdata['layers'];curr.clear();start=a;end=b
 titles=[('Голос за\nстеной','Воздух передает\nколебания перегородке.'),('Почему слышен\nшаг?','Удар передается\nс пола на перекрытие.'),('А через\nстык?','Примыкание связывает\nстену и перекрытие.\nПо ним идет вибрация.')]
 title,body=titles[si-2];shotdata['title']=title.replace('\n',' ');tn='AcousticType'+str(si)
 footer(tn,'ПЕРЕДАЧА ЗВУКА   /   СХЕМА',title,body,True)
 obj('studio');obj('SectionRoom')
 if si==2:
  obj('VoiceSource')
  for k in range(5):
   obj('Air'+str(k),[[j,0,0,max(0,min(1,((j-k*4)%46)/8,(46-((j-k*4)%46))/9))] for j in range(0,b-a,2)])
 elif si==3:
  obj('Footfall',[[j,0,28-abs(math.sin(j*math.pi/32))*83,1] for j in range(0,b-a,2)])
  for k in range(3):
   obj('SeamPulse',[[j,1020+((j-k*3)%32)*9,624,max(0,1-((j-k*3)%32)/32)] for j in range(0,b-a,2)])
 else:
  obj('SeamTrack')
  for k in range(3):
   keys=[]
   for j in range(0,b-a,2):
    q=(j+k*18)%62/62*304
    keys.append([j,(508+min(q,182))*2-6,(315-max(0,q-182))*2-6,1])
   obj('SeamPulse',keys)
 obj(tn)
for k,label in enumerate(['Каркас','Блоки','Утепление','Фасад']):
 draw('MaterialLabel'+str(k),lambda p,k=k,label=label:p.text(378+k*118,362,label,16,navy,True))
for i,k in enumerate(range(4)):
 shotdata=films['warmth'][i+2];curr=shotdata['layers']
 for j in range(k+1):obj('MaterialLabel'+str(j))
draw('HeatRibbon',lambda p:p.poly([(0,3),(15,3),(15,0),(23,7),(15,14),(15,10),(0,10)],'#cb753b'))
curr=films['warmth'][4]['layers']
for k in range(4):
 keys=[]
 for j in range(0,125,2):
  q=(j+k*19)%76/76
  keys.append([j,1030+q*320,320+k*58,max(.15,1-q*.84)])
 obj('HeatRibbon',keys)

# Three real apertures traced at the photo's registered 480px inspection scale.
windows=[[(19,63),(49,45),(48,80),(17,98)],[(109,117),(141,97),(140,143),(106,162)],[(214,63),(267,36),(269,77),(211,102)]]
curr=films['character'][1]['layers'];curr[0]['keys']=[[0,0,0,1]]
for k,points in enumerate(windows):
 im=canvas();p=Pen(im);pts=[(x*2,y*2) for x,y in points];p.poly(pts,(249,191,104,80));p.line(pts+[pts[0]],'#ffd48a',2);n='WindowTrace'+str(k);save(n,im)
 obj(n,[[0,0,0,0],[8+18*k,0,0,0],[19+18*k,0,0,1],[82,0,0,1],[99,0,0,0]])

import shutil
for old in list(assets):
 if old.startswith('photo') or ('Title' in old and any(old==l['asset'] for shots in films.values() for shot in shots for l in shot['layers']) and old not in {'warmthTitle7','warmthTitle11','warmthTitle15','warmthTitle20'}):
  new=old+'Light'
  shutil.copyfile(art/(old+'.png'),art/(new+'.png'))
  desc=json.loads((art/(old+'.paper2dsprites')).read_text());desc['frames'][new]=desc['frames'].pop(old);desc['meta']['image']=new+'.png'
  (art/(new+'.paper2dsprites')).write_text(json.dumps(desc));assets[new]=assets.pop(old)
  for shots in films.values():
   for shot in shots:
    for layer in shot['layers']:
     if layer['asset']==old:layer['asset']=new
(P/'design.json').write_text(json.dumps(dict(assets=assets,films=films),ensure_ascii=False),'utf8')
