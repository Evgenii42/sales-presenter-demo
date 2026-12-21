from PIL import Image,ImageDraw
import math
W,H=1920,1080
NAVY=LINE='#000000'
def smooth(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def section(t):
 im=Image.new('RGB',(W,H),'#ffffff');d=ImageDraw.Draw(im)
 # No project-specific dimensions or performance values are represented.
 txt(im,80,67,'УСТРОЙСТВО ДОМА / ПРИНЦИП',26,'#31769b',True)
 stages=[(9.2,13,'Несущая\nсистема','Колонны и плиты\nпринимают нагрузку.'),(13,16.6,'Заполнение\nкаркаса','Наружная стена\nограждает помещение.'),(16.6,20.2,'Теплоизоляция','Минеральная вата\nзамедляет передачу\nтепла наружу.'),(20.2,24,'Фасад\nи окно','Облицовка защищает фасад.\nУ окна важно примыкание\nрамы к стене.')]
 idx=max(i for i,s in enumerate(stages) if t>=s[0]);start,end,title,body=stages[idx]
 txt(im,77,220,title,70,NAVY,True);txt(im,81,440,body,36,LINE)
 txt(im,81,955,'Схема условная. Состав стены и оконный узел\nуточняются для выбранного корпуса Эко Бунино.',25,LINE)
 d.ellipse((890,805,1800,890),fill='#e1ddd2')
 def prism(x,y,w,h,depth,col):
  front,side,top=col
  d.rectangle((x,y,x+w,y+h),fill=front)
  d.polygon([(x+w,y),(x+w+depth,y-depth*.34),(x+w+depth,y+h-depth*.34),(x+w,y+h)],fill=side)
  d.polygon([(x,y),(x+depth,y-depth*.34),(x+w+depth,y-depth*.34),(x+w,y)],fill=top)
 # Registered frame remains supporting all subsequent leaves.
 u=smooth(t,9.3,10.6);dy=round((1-u)*115)
 concrete=('#a0abaa','#718080','#c7cfca')
 for x in [1000,1400]:prism(x,255+dy,45,500,60,concrete)
 for y in [245,755]:prism(978,y+dy,490,36,60,concrete)
 close=smooth(t,22.3,23.5)
 for k,at in enumerate([13,16.6,20.2]):
  if t<at:continue
  u=smooth(t,at,at+1.05);off=(1-u)*260
  spread=80*(1-close)+22*close
  x=1050+(k+1)*spread+off;y=285-(k+1)*spread*.34-off*.18
  cols=[('#c1c1b4','#969e92','#d9dacb'),('#d4af59','#a6843e','#eada97'),('#aa7b66','#805c4f','#cba58d')][k]
  # Four pieces around an actual aligned opening; independent from the structural frame.
  for bx,by,bw,bh in [(0,0,365,105),(0,105,105,175),(260,105,105,175),(0,280,365,190)]:prism(x+bx,y+by,bw,bh,24 if k<2 else 10,cols)
  if k==0:
   for j in range(9):
    by=y+22+j*50
    if 105<22+j*50<280:
     d.line((x,by,x+100,by),fill='#9fa799',width=2);d.line((x+265,by,x+365,by),fill='#9fa799',width=2)
    else:d.line((x,by,x+365,by),fill='#9fa799',width=2)
  if k==1:
   for j in range(43):
    by=y+8+j*10
    for lo,hi in ([(0,100),(265,365)] if 105<8+j*10<280 else [(0,365)]):
     d.line([(x+v,by+math.sin(v*.13+j)*2) for v in range(lo,hi,4)],fill='#ebd58b',width=2)
  if k==2:
   for by in [y+50,y+330,y+395]:d.line((x,by,x+365,by),fill='#8e6654',width=3)
   win=smooth(t,21.4,22.2)
   if win>0:
    wx=x+105+(1-win)*110;wy=y+105
    d.rectangle((wx,wy,wx+155,wy+175),fill='#c7d4cf',outline='#eee5d7',width=13)
    d.polygon([(wx+10,wy+12),(wx+142,wy+12),(wx+142,wy+162),(wx+10,wy+162)],fill='#7193a1')
    d.line((wx+77,wy+8,wx+77,wy+168),fill='#e9dfcc',width=9)
    if t>22.2:
     d.line((wx+158,wy+170,wx+250,wy+205,wx+275,wy+205),fill='#31769b',width=3)
     txt(im,int(wx+195),int(wy+220),'Узел\nпримыкания',24,LINE,True)
 txt(im,1030,903,'Фрагмент показан послойно',24,LINE)
 return im