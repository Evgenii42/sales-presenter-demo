"""Static source layouts and geographic basemaps; Resolve renders all motion."""
import copy, io, json, math, os, pathlib, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-19/evgenii-routes'
OUT=ROOT/'outputs/evgenii-route-review-2026-12-19'
SRC.mkdir(parents=True,exist_ok=True);(SRC/'layers').mkdir(exist_ok=True)
W,H,FPS=1536,746,25
FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'
NAVY='#172E58';BLUE='#007BFC';LIGHT='#F4F6FC';GRAY='#536580';MINT='#64BFA1'
def font(size,regular=False):return ImageFont.truetype(str(FONT/('CoFoSans-Regular.otf' if regular else 'CoFoSans-Medium.otf')),size)
def text(d,xy,t,size=24,color=NAVY,regular=False):d.text(xy,t,font=font(size,regular),fill=color)
def wrap(d,xy,t,size,width,color=NAVY,lines=2):
 out=['']
 for word in t.split():
  line=(out[-1]+' '+word).strip()
  if d.textlength(line,font=font(size))>width and out[-1]:out.append(word)
  else:out[-1]=line
 assert len(out)<=lines,(t,out)
 for i,s in enumerate(out):text(d,(xy[0],xy[1]+i*(size+4)),s,size,color)
def badge(d,x,y,number,size=28):
 colors={'1':'#D52B1E','2':'#008B42','3':'#0052A4','4':'#00A5DB','5':'#895C33','6':'#EF7F1A','7':'#943E90','8A':'#FFCD1C','11':'#82C0C0','14':'#D5554E','16':MINT}
 number=str(number);r=size/2;d.ellipse((x,y,x+size,y+size),fill=colors[number]);f=font(round(size*.55));b=d.textbbox((0,0),number,font=f);d.text((x+r-(b[2]-b[0])/2,y+r-(b[3]-b[1])/2-b[1]),number,font=f,fill='white' if number!='8A' else NAVY)
old=ROOT/'content/meeting-2026-12-16/route-motion-v4/storyboard-life.json'
story=json.loads(old.read_bytes());photos={p['id']:p for p in json.loads((ROOT/'content/meeting-2026-12-16/route-film-v3/photo-manifest.json').read_bytes())}
pixels={k:Image.open(ROOT/'content/meeting-2026-12-16/route-film-v3'/p['file']).convert('RGB') for k,p in photos.items()}
target_lines={'mgu':'1','rudn':'16','kremlin':'1','vdnh':'6','city':'8A','gallery':'6','luzhniki':'1','spartak':'7','dynamo':'11','cska':'11','lokomotiv':'1','torpedo':'14','vnukovo':'8A','sheremetyevo':'5','domodedovo':'5','zhukovsky':'1','leningradsky':'1','yaroslavsky':'1','kazansky':'1','kievsky':'5','belorussky':'5','paveletsky':'5','kursky':'5','rizhsky':'11','savyolovsky':'11','vostochny':'1'}
durations=[4,5,6,4,4,7];titles=['На учебу, работу и встречи','Вечер, который хочется провести на матче','В отпуск или навстречу близким','К родным или в другой город','Когда у поездки свой повод','А куда ездите вы?']
summary_ids=['kremlin','vdnh','luzhniki','rudn','vnukovo','kazansky']
all_cards={r['id']:r for s in story['scenes'] for r in s.get('cards',[])}
plan=[];previews=[];at=0
for i,scene in enumerate(story['scenes']):
 scene=copy.deepcopy(scene);scene['title']=titles[i];scene['seconds']=durations[i]
 if scene['id']=='personal':scene['cards']=[copy.deepcopy(all_cards[k]) for k in summary_ids]
 im=Image.new('RGB',(W,H),LIGHT);d=ImageDraw.Draw(im)
 text(d,(44,32),scene['title'],37)
 text(d,(44,88),'Время в метро от «Новомосковской»',23,GRAY,True);badge(d,545,87,'1');badge(d,585,87,'16')
 cards=scene['cards'];cols=3 if len(cards)==6 else (2 if len(cards)==4 else 5);rows=math.ceil(len(cards)/cols)
 gap=18;cw=(W-88-(cols-1)*gap)//cols;ch=246 if rows==2 else 510;slots=[]
 for j,row in enumerate(cards):
  x=44+(j%cols)*(cw+gap);y=145+(j//cols)*(ch+18)
  d.rounded_rectangle((x,y,x+cw,y+ch),radius=22,fill='white')
  if rows==2:
   rect=(x+10,y+10,158,ch-20);tx=x+184;tw=cw-200
   wrap(d,(tx,y+17),row['name'],26,tw)
   minute='≈ '+str(row['minutes'])+' мин';text(d,(tx,y+89),minute,31,BLUE)
   by=y+143;badge(d,tx,by,target_lines[row['id']],26)
   station=row['station'].replace('Университет Дружбы Народов','Университет\nдружбы народов')
   if row['id']=='vnukovo':station='Аэропорт Внуково'
   wrap(d,(tx+35,by+1),station.replace('\n',' '),20,tw-35,GRAY,lines=3)
   if scene['id']=='airports' and row['id']!='vnukovo':text(d,(tx,y+ch-30),'Далее до аэропорта',18,GRAY,True)
  else:
   rect=(x+10,y+10,cw-20,280);tx=x+15;tw=cw-30
   wrap(d,(tx,y+309),row['name'],25,tw)
   text(d,(tx,y+370),'≈ '+str(row['minutes'])+' мин',31,BLUE)
   badge(d,tx,y+425,target_lines[row['id']],26);wrap(d,(tx+35,y+426),row['station'],20,tw-35,GRAY,lines=3)
  slots.append((row['id'],rect))
 base=SRC/'layers'/(scene['id']+'-clean-base-verified.png');im.save(base);preview=im.copy();layers=[]
 for j,(ident,(x,y,w,h)) in enumerate(slots):
  photo=ImageOps.fit(pixels[ident],(w,h),method=Image.Resampling.LANCZOS);mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=14,fill=255)
  layer=Image.new('RGBA',(W,H));layer.paste(photo,(x,y),mask);p=SRC/'layers'/(scene['id']+'-'+ident+'.png');layer.save(p);preview.paste(photo,(x,y),mask)
  layers.append(dict(id=ident,path=p.relative_to(ROOT).as_posix(),pivot=[(x+w/2)/W,1-(y+h/2)/H],start=at+min(j*2,8),fadeFrames=0 if i==0 else 6,zoomFrom=1,zoomTo=1.035))
 preview.save(SRC/'layers'/(scene['id']+'-preview.png'));previews.append(preview)
 plan.append(dict(id=scene['id'],title=scene['title'],start=at,frames=durations[i]*FPS,base=base.relative_to(ROOT).as_posix(),photos=layers));at+=durations[i]*FPS
assert at==750
(SRC/'city-motion-plan.json').write_text(json.dumps(dict(width=W,height=H,fps=FPS,frames=at,seconds=30,transitionFrames=8,scenes=plan),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sheet=Image.new('RGB',(W,1119),'white')
for i,im in enumerate(previews):sheet.paste(im.resize((768,373)),((i%2)*768,(i//2)*373))
sheet.save(OUT/'clean-city-contact.jpg')

# Real geographic basemaps, not an invented railway diagram.
cache=SRC/'map-tiles';cache.mkdir(exist_ok=True)
def world(lat,lon,z):
 n=256*2**z;r=math.radians(lat);return (lon+180)/360*n,(1-math.asinh(math.tan(r))/math.pi)/2*n
def basemap(lat,lon,z,width,height):
 cx,cy=world(lat,lon,z);left,top=round(cx-width/2),round(cy-height/2);tx0,ty0=left//256,top//256;tx1,ty1=(left+width-1)//256,(top+height-1)//256
 canvas=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256))
 for tx in range(tx0,tx1+1):
  for ty in range(ty0,ty1+1):
   file=cache/f'{z}-{tx}-{ty}.png'
   if not file.exists():
    req=urllib.request.Request(f'https://tile.openstreetmap.org/{z}/{tx}/{ty}.png',headers={'User-Agent':'SamoletPresentationPrototype/1.0 (https://github.com/Evgenii42/sales-presenter-demo)'})
    with urllib.request.urlopen(req,timeout=25) as r:file.write_bytes(r.read())
   canvas.paste(Image.open(file).convert('RGB'),((tx-tx0)*256,(ty-ty0)*256))
 crop=canvas.crop((left-tx0*256,top-ty0*256,left-tx0*256+width,top-ty0*256+height))
 return Image.blend(crop,Image.new('RGB',crop.size,'#F4F8FF'),.27),(left,top,z)
def point(pos,view,offset):
 x,y=world(*pos,view[2]);return x-view[0]+offset[0],y-view[1]+offset[1]
geo={'project':[55.544995,37.456218],'sosenki':[55.551944,37.431389],'novomoskovskaya':[55.561944,37.466389],'novatorskaya':[55.671667,37.521667],'zil':[55.696944,37.645],'troitsk':[55.483889,37.305278]}
# One coordinate system lets Resolve move from the project to the entire network.
metro=json.loads((SRC/'moscow-metro-source.json').read_bytes())
geo['novomoskovskaya']=next([s['lat'],s['lng']] for l in metro['lines'] if l['id']=='137' for s in l['stations'] if s['name']=='Новомосковская')
full,vfull=basemap(55.705,37.61,12,W*4,H*4)
full=Image.blend(full,Image.new('RGB',full.size,LIGHT),.45)
vlabels=(vfull[0]/4,vfull[1]/4,10)
local,vlocal=basemap(*geo['project'],14,W,H)
local=local.convert('RGBA');ld=ImageDraw.Draw(local)

def label(d,px,py,title,sub,box,color=BLUE):
 x,y=box;w=max(d.textlength(title,font=font(25)),d.textlength(sub,font=font(19)))+32;h=80
 d.line([(px,py),(x+w/2,y+h/2)],fill=color,width=3);d.ellipse((px-8,py-8,px+8,py+8),fill='white',outline=color,width=4)
 d.rounded_rectangle((x,y,x+w,y+h),radius=15,fill='white',outline=color,width=2);text(d,(x+16,y+11),title,25,color);text(d,(x+16,y+46),sub,19,GRAY,True)

def mark(im,view,key,title,sub,box,color=BLUE):
 d=ImageDraw.Draw(im);px,py=point(geo[key],view,(0,0));label(d,px,py,title,sub,box,color)
mark(local,vlocal,'project','Эко Бунино','Корпус на проспекте Куприна',(790,440))
mark(local,vlocal,'sosenki','Сосенки','Строится',(200,140),MINT)
mark(local,vlocal,'novomoskovskaya','Новомосковская','Работает · линии 1 и 16',(1000,85),MINT)
ld=ImageDraw.Draw(local);ld.rounded_rectangle((30,25,785,87),radius=20,fill='white');text(ld,(49,38),'Где будет станция относительно квартала',30)
ld.rounded_rectangle((30,674,1506,727),radius=14,fill='white');text(ld,(49,686),'Расположение ориентиров, не маршрут до входа. © OpenStreetMap contributors',21,GRAY,True)
local_path=SRC/'layers/future-local.png';local.save(local_path)
# Draw the geographic network independently of the proprietary official artwork.
network=Image.new('RGBA',full.size);nd=ImageDraw.Draw(network);line_checks=[]
for line in metro['lines']:
 ident=line['id']
 if ident in ['11','131','132','135','136']:continue # legacy Kakhovskaya and MCD are outside this metro view
 stations=sorted(line['stations'],key=lambda x:x['order'])
 if ident=='98':
  order=['Некрасовка','Лухмановская','Улица Дмитриевского','Косино','Юго-Восточная','Окская','Стахановская','Нижегородская'];stations=[next(s for s in stations if s['name']==n) for n in order]
 chains=[stations]
 if ident=='4':
  names=['Александровский сад','Арбатская','Смоленская','Киевская','Студенческая','Кутузовская','Фили','Багратионовская','Филевский парк','Пионерская','Кунцевская']
  norm=lambda x:x.lower().replace('ё','е')
  def chain(names):return [next(s for s in stations if norm(s['name'])==norm(n)) for n in names]
  chains=[chain(names),chain(['Киевская','Деловой центр (Выставочная)','Москва-Сити'])]
 color='#'+line['hex_color'].lstrip('#');rgba=tuple(int(color[i:i+2],16) for i in [1,3,5])+(225,)
 if ident=='137':rgba=(35,151,117,255)
 for chain in chains:
  pts=[point((s['lat'],s['lng']),vfull,(0,0)) for s in chain]
  if ident in ['5','95','97']:pts.append(pts[0])
  nd.line(pts,fill=rgba,width=20 if ident=='137' else 12,joint='curve')
  for x,y in pts:nd.ellipse((x-5,y-5,x+5,y+5),fill='white',outline=rgba,width=2)
 line_checks.append({'sourceId':ident,'name':line['name'],'stations':len(stations),'closed':ident in ['5','95','97']})
# Future southern segment is explicitly dashed and never represented as operating.
pts=[point(geo[k],vfull,(0,0)) for k in ['novomoskovskaya','sosenki','troitsk']]
for a,b in zip(pts,pts[1:]):
 distance=math.dist(a,b)
 for t in range(0,math.ceil(distance),36):
  u=t/distance;v=min(t+22,distance)/distance;nd.line([(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v)],fill='#239775',width=10)
px,py=point(geo['project'],vfull,(0,0));nd.ellipse((px-5,py-5,px+5,py+5),fill=BLUE,outline='white',width=2)
full=full.convert('RGBA');full.alpha_composite(network);full_path=SRC/'layers/future-network-retina-bold.png';full.save(full_path)
labels=Image.new('RGBA',(W,H));md=ImageDraw.Draw(labels)
md.rounded_rectangle((30,25,980,91),radius=20,fill='white');text(md,(49,40),'Из района - в сеть метро Москвы',34)
mark(labels,vlabels,'project','Эко Бунино','У строящегося участка',(245,560))
mark(labels,vlabels,'novatorskaya','Новаторская','Пересадка на БКЛ',(400,290),MINT)
mark(labels,vlabels,'zil','ЗИЛ','Пересадка на МЦК',(890,270),MINT)
md.rounded_rectangle((30,674,1506,727),radius=14,fill='white');text(md,(49,685),'Метро и МЦК · географическая схема · пунктир - строится · © OSM contributors',21,GRAY,True)
labels_path=SRC/'layers/future-network-labels.png';labels.save(labels_path)
preview=full.resize((W,H),Image.Resampling.LANCZOS);preview.alpha_composite(labels);preview.convert('RGB').save(OUT/'future-map-preview.jpg')
local.convert('RGB').save(OUT/'future-map-local-preview.jpg')
# Source maps match exactly at the start of the 16x-to-1x pullback (z14 -> z10).
px,py=point(geo['project'],vfull,(0,0));pivot=[px/(W*4),1-py/(H*4)]
header=Image.new('RGBA',(W,H));hd=ImageDraw.Draw(header);hd.rounded_rectangle((30,25,1030,91),radius=20,fill='white');text(hd,(49,40),'Сосенки: от квартала к метро Москвы',34)
hd.rounded_rectangle((1050,25,1506,91),radius=20,fill='white');badge(hd,1070,43,'16',30);text(hd,(1115,43),'Троицкая линия',25,MINT)
hd.rounded_rectangle((30,674,1506,727),radius=14,fill='white');text(hd,(49,685),'Сосенки строятся. Соединения станций схематичны. © OpenStreetMap contributors',21,GRAY,True)
header_path=SRC/'layers/future-header-final.png';header.save(header_path)
future_plan=dict(width=W,height=H,fps=25,frames=450,seconds=18,mode='geographic-pullback',pivot=pivot,zoomFrames=[125,350],local=local_path.relative_to(ROOT).as_posix(),network=full_path.relative_to(ROOT).as_posix(),labels=labels_path.relative_to(ROOT).as_posix(),header=header_path.relative_to(ROOT).as_posix(),zoomFrom=16,zoomTo=1,zoomInterpolation='exponential',sourceScale=4,holdFinalFrames=100)
(SRC/'future-motion-plan.json').write_text(json.dumps(future_plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(SRC/'geography.json').write_text(json.dumps({'points':geo,'lineChecks':line_checks,'basemap':'https://www.openstreetmap.org/copyright','sources':['https://api.hh.ru/metro/1','https://transport.mos.ru/mostrans/all_news/132122','https://transport.mos.ru/mostrans/all_news/129069','https://ru.wikipedia.org/wiki/Сосенки_(станция_метро)','https://urbanplaces.su/ru_moskva/moskva/card-70000001069185168-eko-bunino'],'scope':'Geographic orientation only, not tunnel geometry, walking itinerary or guaranteed entrance. HH legacy Kakhovskaya and MCD excluded; Nekrasovskaya topology and Filyovskaya branch normalized. Future segment is dashed.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Prepared 30-second city source and 18-second metro pullback; old films untouched')
