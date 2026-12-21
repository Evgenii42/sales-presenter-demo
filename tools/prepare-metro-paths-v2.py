"""Static geographic source layers; native Fusion draws all route motion."""
import ast,json,math,pathlib,urllib.request
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parents[1]
OLD=ROOT/'content/meeting-2026-12-19/evgenii-routes'
SRC=OLD/'metro-paths-v2';OUT=ROOT/'outputs/metro-paths-v2-2026-12-19'
SRC.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
W,H=1536,746
FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'
NAVY='#172E58';BLUE='#007BFC';LIGHT='#F4F6FC';GRAY='#536580';MINT='#64BFA1'
old=(ROOT/'tools/prepare-evgenii-route-review.py').read_text(encoding='utf-8')
cache=OLD/'map-tiles'
for node in ast.parse(old).body:
 if isinstance(node,ast.FunctionDef)and node.name in ['font','text','wrap','badge','world','basemap','point','label','mark']:
  exec(compile(ast.Module(body=[node],type_ignores=[]),'geographic-layout-helpers','exec'))
metro=json.loads((OLD/'moscow-metro-source.json').read_bytes())
geo=json.loads((OLD/'geography.json').read_bytes())['points']
full,vfull=basemap(55.705,37.61,12,W*4,H*4)
full=Image.blend(full,Image.new('RGB',full.size,LIGHT),.30)
network=Image.new('RGBA',full.size);nd=ImageDraw.Draw(network);line_checks=[]
# Rebuild the same geographic network, retaining the reviewed branch corrections.
code=old[old.index("for line in metro['lines']:"):old.index('labels=Image.new')]
code=code.replace("width=20 if ident=='137' else 12","width=8").replace('width=10)','width=6)')
code=code.replace("SRC/'layers/future-network-retina-bold.png'","SRC/'network-quality.png'")
exec(code)
byid={line['id']:line for line in metro['lines']}
def segment(line,start,end,ring=False):
 ss=sorted(byid[line]['stations'],key=lambda x:x['order'])
 a=next(i for i,s in enumerate(ss)if s['name']==start);b=next(i for i,s in enumerate(ss)if s['name']==end)
 if not ring:return ss[a:b+1] if a<=b else list(reversed(ss[b:a+1]))
 forward=[ss[(a+i)%len(ss)]for i in range((b-a)%len(ss)+1)]
 reverse=[ss[(a-i)%len(ss)]for i in range((a-b)%len(ss)+1)]
 return min([forward,reverse],key=len)
def path(stations):
 return [[round(v/4,5)for v in point((s['lat'],s['lng']),vfull,(0,0))]for s in stations]
green=segment('137','Новомосковская','Новаторская');to_zil=segment('137','Новомосковская','ЗИЛ')
paths=[dict(id='to_bkl',color='#239775',start=275,end=330,points=path(green),stations=[s['name']for s in green]),dict(id='to_mcc',color='#239775',start=375,end=445,points=path(to_zil),stations=[s['name']for s in to_zil])]
for prefix,line,origin,neighbors,at,color in [('bkl','97','Новаторская',['Проспект Вернадского','Воронцовская'],330,'#168D9B'),('mcc','95','ЗИЛ',['Верхние Котлы','Автозаводская'],445,'#D5554E')]:
 for i,target in enumerate(neighbors):
  ss=segment(line,origin,target,True)
  assert len(ss)==2,(origin,target,[s['name']for s in ss])
  pts=path(ss);pts[0]=path(green if prefix=='bkl' else to_zil)[-1]
  paths.append(dict(id=prefix+'_'+str(i),color=color,start=at,end=at+25,points=pts,stations=[s['name']for s in ss]))
for route in paths:
 name='Draw_'+route['id'];modifier=name+'Polyline'
 points=', '.join('{ Linear = true, X = '+str(x/W-.5)+', Y = '+str(.5-y/H)+' }'for x,y in route['points'])
 settings='{ Tools = ordered() { '+name+' = PolylineMask { Inputs = { MaskWidth = Input { Value = 1536 }, MaskHeight = Input { Value = 746 }, Solid = Input { Value = 0 }, BorderWidth = Input { Value = '+str(3/W)+' }, Polyline = Input { SourceOp = "'+modifier+'", Source = "Value" } } }, '+modifier+' = BezierSpline { KeyFrames = { [0] = { 0, Flags = { Linear = true, LockedY = true }, Value = Polyline { Closed = false, Points = { '+points+' } } } } } } }'
 file=SRC/(route['id']+'.setting');file.write_text(settings,encoding='utf-8');route['setting']=file.relative_to(ROOT).as_posix()
for route in paths:
 if route['id']not in ['to_bkl','to_mcc']:continue
 pts=route['points'];dist=[0]
 for a,b in zip(pts,pts[1:]):dist.append(dist[-1]+math.dist(a,b))
 t='(min(max((time-'+str(route['start'])+')/'+str(route['end']-route['start'])+',0),1)*'+str(dist[-1])+')'
 axes=[]
 for axis in [0,1]:
  exp=str(pts[-1][axis])
  for i in reversed(range(len(pts)-1)):
   part=str(pts[i][axis])+'+('+str(pts[i+1][axis]-pts[i][axis])+')*('+t+'-'+str(dist[i])+')/'+str(dist[i+1]-dist[i]);exp='iif('+t+'<='+str(dist[i+1])+','+part+','+exp+')'
  axes.append(exp)
 route['headCenterExpression']='Point(('+axes[0]+')/1536,1-('+axes[1]+')/746)'
class HiresDraw:
 def __init__(self,image):self.raw=ImageDraw.Draw(image)
 def coords(self,value):
  if isinstance(value,(int,float)):return value*2
  return tuple(self.coords(v)for v in value)
 def text(self,xy,*args,**kw):return self.raw.text(self.coords(xy),*args,**kw)
 def textlength(self,*args,**kw):return self.raw.textlength(*args,**kw)/2
 def textbbox(self,xy,*args,**kw):return tuple(v/2 for v in self.raw.textbbox(self.coords(xy),*args,**kw))
 def shape(self,method,xy,**kw):
  for k in ['width','radius']:
   if k in kw:kw[k]*=2
  return getattr(self.raw,method)(self.coords(xy),**kw)
 def line(self,xy,**kw):return self.shape('line',xy,**kw)
 def ellipse(self,xy,**kw):return self.shape('ellipse',xy,**kw)
 def rounded_rectangle(self,xy,**kw):return self.shape('rounded_rectangle',xy,**kw)
base_font=font
def font(size,regular=False):return base_font(round(size*2),regular)
def canvas():return Image.new('RGBA',(W*2,H*2))
dots=canvas();dd=HiresDraw(dots)
stations=sorted(byid['137']['stations'],key=lambda x:x['order'])
for x,y in path(stations):dd.ellipse((x-3.5,y-3.5,x+3.5,y+3.5),fill='white',outline='#239775',width=2)
dots.save(SRC/'troitskaya-dots-quality.png')
def label(d,px,py,title,sub,box,color=BLUE):
 x,y=box;w=max(d.textlength(title,font=font(25)),d.textlength(sub,font=font(19)))+32;h=80
 d.line([(px,py),(x+w/2,y+h/2)],fill='#93A2B6',width=1)
 d.ellipse((px-8,py-8,px+8,py+8),fill='white',outline=color,width=3)
 d.rounded_rectangle((x,y,x+w,y+h),radius=15,fill='white',outline=color,width=2)
 text(d,(x+16,y+11),title,25,color);text(d,(x+16,y+46),sub,19,GRAY,True)
for name,title,sub,detail,badges,endpoint,endbox in [('bkl','К работе и учебе','≈ 17 мин до Новаторской','Пересадка на БКЛ',['16','11'],path(green)[-1],(1000,400)),('mcc','К встречам и близким','≈ 29 мин до ЗИЛа','Пересадка на МЦК',['16','14'],path(to_zil)[-1],(1000,280))]:
 im=canvas();d=HiresDraw(im)
 d.rounded_rectangle((30,25,1506,91),radius=20,fill='white');text(d,(49,40),'После открытия Сосенок - еще один путь в город',34)
 d.rounded_rectangle((30,120,565,315),radius=18,fill='white',outline='#D8E4F6',width=2)
 for i,b in enumerate(badges):badge(d,49+i*44,137,b,31)
 text(d,(49+len(badges)*44,138),title,25);text(d,(49,185),sub,32);text(d,(49,234),detail,25,NAVY)
 text(d,(49,278),'От действующей Новомосковской',20,GRAY,True)
 label(d,*endpoint,'Новаторская' if name=='bkl' else 'ЗИЛ','Пересадка на БКЛ' if name=='bkl' else 'Пересадка на МЦК',endbox,'#168D9B' if name=='bkl' else '#D5554E')
 # Identify the origin and interchange without placing labels on every crowded station.
 origin=path([stations[-1]])[0];label(d,*origin,'Новомосковская','Работает сейчас · 1 и 16',(1000,465),BLUE)
 future=[v/4 for v in point(geo['sosenki'],vfull,(0,0))];label(d,*future,'Сосенки','Строится',(280,560),'#C47E21')
 im.save(SRC/(name+'-quality-caption.png'))
cta=canvas();cd=HiresDraw(cta)
cd.rounded_rectangle((650,570,1506,658),radius=18,fill='white',outline='#007BFC',width=2)
text(cd,(674,579),'Больше вариантов для привычных маршрутов',29,BLUE)
text(cd,(674,619),'Работа, учеба и встречи - через БКЛ и МЦК',23,GRAY,True)
cta.save(SRC/'familiar-routes-ending.png')
# Render text at 2x; the full-network base already has 4x geographic resolution.
terrain,vl=basemap(*geo['project'],14,W,H);local=terrain.resize((W*2,H*2),Image.Resampling.LANCZOS).convert('RGBA');ld=HiresDraw(local)
for key,title,sub,box,color in [('project','Эко Бунино','Корпус на проспекте Куприна',(790,440),BLUE),('sosenki','Сосенки','Строится',(200,140),'#C47E21'),('novomoskovskaya','Новомосковская','Работает · линии 1 и 16',(1000,85),MINT)]:
 label(ld,*point(geo[key],vl,(0,0)),title,sub,box,color)
local.save(SRC/'local-quality.png')
header=canvas();hd=HiresDraw(header);hd.rounded_rectangle((30,25,1030,91),radius=20,fill='white');text(hd,(49,40),'Сосенки: еще один вариант поездки',34)
hd.rounded_rectangle((1050,25,1506,91),radius=20,fill='white');badge(hd,1070,43,'16',30);text(hd,(1115,43),'Троицкая линия',25,MINT)
hd.rounded_rectangle((30,665,1506,735),radius=14,fill='white')
text(hd,(49,672),'Время от Новомосковской в метро, без подхода и перехода.',19,GRAY,True)
text(hd,(49,703),'Сосенки строятся · схема связей · © OpenStreetMap contributors',19,GRAY,True)
header.save(SRC/'header-quality.png')
overview=canvas();od=HiresDraw(overview)
for key,title,sub,box,color in [('project','Эко Бунино','У строящегося участка',(245,560),BLUE),('novatorskaya','Новаторская','Пересадка на БКЛ',(400,290),MINT),('zil','ЗИЛ','Пересадка на МЦК',(890,270),MINT)]:
 label(od,*[v/4 for v in point(geo[key],vfull,(0,0))],title,sub,box,color)
overview.save(SRC/'overview-quality.png')
preview=full.resize((W,H),Image.Resampling.LANCZOS);pd=ImageDraw.Draw(preview)
for p in paths:pd.line([tuple(x)for x in p['points']],fill=p['color'],width=3,joint='curve')
for layer in [dots,Image.open(SRC/'mcc-quality-caption.png'),cta,header]:preview.alpha_composite(layer.resize((W,H),Image.Resampling.LANCZOS))
preview.convert('RGB').save(OUT/'quality-preview.jpg')
plan=json.loads((OLD/'future-motion-plan.json').read_bytes())
plan.update(frames=550,seconds=22,network=(SRC/'network-quality.png').relative_to(ROOT).as_posix(),zoomFrames=[75,250],paths=paths,pathWidthPixels=3,drawMode='native PolylineMask WriteLength',bklCaption=(SRC/'bkl-buyer-caption.png').relative_to(ROOT).as_posix(),mccCaption=(SRC/'mcc-buyer-caption.png').relative_to(ROOT).as_posix(),cta=(SRC/'buyer-route-question.png').relative_to(ROOT).as_posix(),dots=(SRC/'troitskaya-dots-quality.png').relative_to(ROOT).as_posix(),stationCount=len(stations),localFade=[140,230],labelsShow=[245,265],routePhaseStart=275,holdFinalFrames=75)
plan.update(renderSize=[1920,932],textSourceScale=2,local=(SRC/'local-quality.png').relative_to(ROOT).as_posix(),header=(SRC/'header-quality.png').relative_to(ROOT).as_posix(),labels=(SRC/'overview-quality.png').relative_to(ROOT).as_posix(),bklCaption=(SRC/'bkl-quality-caption.png').relative_to(ROOT).as_posix(),mccCaption=(SRC/'mcc-quality-caption.png').relative_to(ROOT).as_posix(),cta=(SRC/'familiar-routes-ending.png').relative_to(ROOT).as_posix(),transferMinutes={'novatorskaya':17,'zil':29},timeBasis='Approximate ride from operating Novomoskovskaya on line16, before walking transfer; no future Sosenki time asserted')
(SRC/'motion-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Prepared thin network, 11 Troitskaya station dots and two station-ordered routes')
