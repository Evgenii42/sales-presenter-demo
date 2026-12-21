from pathlib import Path
from functools import lru_cache
import math
from PIL import Image,ImageDraw,ImageFont
S=Path(__file__).resolve().parent/'source'
BG='#ffffff'; INK='#000000'; BLUE='#1879c7'; GREEN='#398679'; MUTED='#000000'; GOLD='#c99045'
@lru_cache(None)
def font(size,medium=False): return ImageFont.truetype(str(S/('CoFoSans-Medium.otf' if medium else 'CoFoSans-Regular.otf')),size)

def text(d,xy,s,size=32,fill=INK,medium=False):
 if s.isupper():s=s.capitalize()
 d.text((max(96,xy[0]),xy[1]),s,font=font(max(24,size),medium),fill='#000000')

def ease(v): v=max(0,min(1,v)); return v*v*(3-2*v)

def progress(t,a,b): return ease((t-a)/(b-a))

def line(d,points,fill=BLUE,width=5): d.line(points,fill=fill,width=width,joint='curve')

def rr(d,box,fill,r=16,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)

def top(im):
 d=ImageDraw.Draw(im)
 text(d,(96,53),'Самолет / выбор квартиры',24,MUTED,True)
 text(d,(1650,53),'Блок 7 · 04',24,MUTED)
 text(d,(76,1004),'Как выбрать квартиру под свой вечер',23,MUTED)

def arrow_path(d,pts,p,color=BLUE):
 # Reveal by path length; no jumping through walls.
 lens=[math.dist(a,b) for a,b in zip(pts,pts[1:])]; total=sum(lens); left=total*p; draw=[pts[0]]
 for a,b,l in zip(pts,pts[1:],lens):
  if l<.001: continue
  u=min(1,max(0,left/l)); end=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u); draw.append(end);left-=l
  if u<1: break
 line(d,draw,color,7); x,y=draw[-1];d.ellipse((x-10,y-10,x+10,y+10),fill=color,outline='white',width=3)

def desk(d,x,y,color=GREEN):
 rr(d,(x-70,y-29,x+70,y+25),'#ffffff',8,color,3)
 rr(d,(x-35,y-23,x+24,y+8),'#527586',3)
 line(d,[(x-41,y+11),(x+31,y+11)],color,3)
 rr(d,(x-26,y+45,x+26,y+83),'#dce9e5',9,color,2)

def plan(im,t,mode):
 d=ImageDraw.Draw(im)
 rr(d,(714,205,1842,961),'#ffffff',30)
 rr(d,(753,227,1800,274),'#F4F6FC',12)
 text(d,(774,236),'Условная схема · не план лота · без масштаба',21,MUTED,True)
 # Geometry is immutable across chapters; doors stay in the same coordinates.
 kitchen=(804,306,1246,872); hall=(1246,306,1372,872); bed=(1372,306,1774,575); office=(1372,575,1774,872)
 d.rectangle(kitchen,fill='#f7ecd9');d.rectangle(hall,fill='#f0eeea');d.rectangle(bed,fill='#e3eee9');d.rectangle(office,fill='#e4edf4')
 if mode=='sleep': d.rectangle((1380,314,1766,567),outline=GREEN,width=5)
 if mode=='work': d.rectangle((1380,583,1766,864),outline=BLUE,width=5)
 # Kitchen and lounge props.
 rr(d,(825,326,1224,365),'#d8c2a6',7);rr(d,(825,365,869,505),'#d8c2a6',7)
 d.ellipse((1151,333,1194,357),outline='#8d9d9b',width=3)
 rr(d,(891,508,1138,593),'#fffdf8',20, '#bca98d',2)
 for x in (937,1085):
  d.ellipse((x-14,535,x+14,563),fill='#d8e3e4')
 rr(d,(839,685,911,835),'#d9b38a',12);rr(d,(839,795,1106,847),'#d9b38a',12)
 rr(d,(978,706,1090,773),'#fcf6ec',15,'#bca98d',2)
 text(d,(916,403),'Кухня-гостиная',26,INK,True)
 # Bed: headboard / pillows / blanket.
 rr(d,(1484,342,1660,489),'#b7ccc2',10)
 rr(d,(1497,352,1647,477),'#fffdf9',8)
 for x in (1505,1575): rr(d,(x,359,x+61,395),'#e8ece7',8)
 rr(d,(1497,410,1647,477),'#bad0c4',8)
 text(d,(1460,518),'Спальня',25,INK,True)
 text(d,(1410,601),'Комната',24,INK,True)
 desk(d,1653,704)
 # Walls have literal openings. Windows are blue interruptions in outer walls.
 wall='#586c75'; thick=9
 line(d,[(804,306),(1774,306),(1774,872),(1372,872)],wall,thick)
 line(d,[(1246,872),(804,872),(804,306)],wall,thick)
 line(d,[(1246,306),(1246,655)],wall,thick);line(d,[(1246,737),(1246,872)],wall,thick)
 line(d,[(1372,306),(1372,473)],wall,thick);line(d,[(1372,552),(1372,691)],wall,thick);line(d,[(1372,772),(1372,872)],wall,thick)
 line(d,[(1372,575),(1774,575)],wall,thick)
 for a,b in [((930,306),(1110,306)),((1506,306),(1673,306)),((1774,661),(1774,805))]:
  line(d,[a,b],'#b8dced',12);line(d,[a,b],BLUE,2)
 # Door leaf and swing: held open at 90 degrees.
 for x,y,side in [(1246,737,-1),(1372,473,1),(1372,772,1)]:
  line(d,[(x,y),(x+side*77,y)],'#9ba9ab',2)
  if side==1: d.arc((x-77,y-77,x+77,y+77),0,90,fill='#bdc8c9',width=2)
  else: d.arc((x-77,y-77,x+77,y+77),180,270,fill='#bdc8c9',width=2)
 text(d,(1265,891),'Вход',21,MUTED)
 if mode=='sleep':
  arrow_path(d,[(1308,862),(1308,513),(1444,513)],progress(t,9.4,12.5),GREEN)
  rr(d,(831,615,1199,661),'#ffffff',8);text(d,(846,625),'Маршрут вне общей зоны',20,GREEN,True)
 elif mode=='work':
  # Window / light direction and chair clearance, both explicit checks.
  p=progress(t,16.5,19)
  # Removed ambiguous blue window/light pointer. All geometry and chair/route checks retained.
  d.arc((1578,731,1728,858),0,180,fill=GREEN,width=4)
  text(d,(1410,795),'Место для стула',24,GREEN)
  if t>19:
   arrow_path(d,[(1308,860),(1308,733),(1440,733),(1488,799)],progress(t,19,21),GREEN)
 elif mode=='adjacency':
  # Same plan; highlight active common area and real shared partition.
  pulse=.5+.5*math.sin((t-23)*2)
  d.rectangle((816,318,1234,860),outline=GOLD,width=4)
  line(d,[(1246,306),(1246,655)],GOLD,7)
  line(d,[(1372,306),(1372,473)],GOLD,7)
  rr(d,(834,614,1208,663),'#fffdf7',8)
  text(d,(849,627),'Общая зона активна вечером',19,'#946023',True)
  rr(d,(1280,334,1337,439),'#ffffff',8)
  line(d,[(1308,350),(1308,420)],GOLD,3);line(d,[(1300,359),(1308,350),(1316,359)],GOLD,3);line(d,[(1300,411),(1308,420),(1316,411)],GOLD,3)
  rr(d,(834,754,1208,800),'#fffdf7',8);text(d,(851,766),'Между зонами — коридор',21,'#946023',True)
  # No fake sound waves / no acoustic performance inference.
 footer={'sleep':'Непроходная спальня: проверьте двери и маршрут.','work':'Рабочее место: проверьте окно, проход и розетки.','adjacency':'Проверьте соседние помещения и состав перегородок.','transition':'Начните с маршрутов и соседства помещений.'}[mode]
 text(d,(750,929),footer,20,MUTED)
