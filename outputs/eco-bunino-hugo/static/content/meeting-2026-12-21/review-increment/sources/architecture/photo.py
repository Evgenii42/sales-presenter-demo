"""Ordinary CPU editorial composite, explicitly NOT native Unreal or full acting.
Original photos + three static illustrated inserts + separately owned window markers.
"""
from pathlib import Path
from functools import lru_cache
import os,json,subprocess,sys,hashlib
from PIL import Image,ImageOps,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;S=P/'source';E=P/'edit';Q=P/'qa'
R=Image.Resampling.LANCZOS;W,H,FPS=1920,1080,25
FF=os.environ.get('FFMPEG',str(Path(os.environ['TEMP'])/'samolet-video-audit-deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe'))
SHOTS=[
 {'start':0,'end':75,'id':'return','chapter':'От двора к дому','type':'photo','photo':1,'title':'От двора — к своей двери','sub':'Эко Бунино'},
 {'start':75,'end':125,'id':'father','chapter':'Возвращение','type':'illustration','key':1,'title':'Возвращаться\nв знакомый\nдом','sub':'Пакет апельсинов.\nОбычный вечер.'},
 {'start':125,'end':200,'id':'windows','chapter':'Ритм окон','type':'windows','photo':0,'title':'Узнавать дом по деталям','sub':'Ритм окон • темные рамы'},
 {'start':200,'end':263,'id':'girl','chapter':'Своя история','type':'illustration','key':3,'title':'У каждого\nокна —\nсвоя история','sub':'Иллюстрация семейного вечера'},
 {'start':263,'end':350,'id':'material','chapter':'Фактура и цвет','type':'photo','photo':6,'title':'Фактура. Цвет. Знакомый фасад.','sub':'Реальные детали Эко Бунино'},
 {'start':350,'end':425,'id':'hug','chapter':'Домой к близким','type':'illustration','key':5,'title':'Домой —\nк близким','sub':'Иллюстративная история'},
 {'start':425,'end':500,'id':'choice1','chapter':'Выбор корпуса','type':'photo','photo':0,'title':'Какой фасад вам ближе?','sub':'Сравним корпуса Эко Бунино'},
 {'start':500,'end':600,'id':'choice2','chapter':'Корпус и вид из окна','type':'photo','photo':1,'title':'Подберем корпус и вид из окна','sub':'Под ваш обычный день • Эко Бунино'}
]
def font(n,med=False):return ImageFont.truetype(str(S/('CoFoSans-Medium.otf' if med else 'CoFoSans-Regular.otf')),n)
def ease(u):u=max(0,min(1,u));return u*u*(3-2*u)
@lru_cache(None)
def photo(n):return ImageOps.fit(Image.open(S/f'photo{n}.webp').convert('RGB'),(W,H))
@lru_cache(None)
def key(i):
 im=Image.open(S/'home.png').convert('RGB');w,h=im.size;x=i%2;y=i//2
 return im.crop((round(w*x/2)+2,round(h*y/3)+2,round(w*(x+1)/2)-2,round(h*(y+1)/3)-2))
@lru_cache(None)
def photographic_caption(title,sub):
 overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay)
 width=max(d.textlength(title,font=font(60,True)),d.textlength(sub,font=font(31)))
 assert width<1700,title
 # Local feathered caption support; leave photograph exposure unchanged elsewhere.
 import numpy as np
 y,x=np.ogrid[:H,:W];horizontal=np.clip((90+width+200-x)/200,0,1)
 vertical=np.minimum(np.clip((y-775)/95,0,1),np.clip((1085-y)/80,0,1))
 a=np.uint8(180*horizontal*vertical);pad=Image.new('RGBA',(W,H),(13,30,45));pad.putalpha(Image.fromarray(a));overlay.alpha_composite(pad)
 d=ImageDraw.Draw(overlay);d.text((90,855),title,font=font(60,True),fill='#fff8eb');d.text((92,940),sub,font=font(31),fill='#eee7da')
 return overlay
@lru_cache(None)
def illustrated(sh_id):
 sh=next(s for s in SHOTS if s['id']==sh_id)
 im=Image.new('RGB',(W,H),'#153047');im.paste(key(sh['key']).resize((1440,1080),R),(480,0))
 # Authored editorial panel, not an actor over a real photograph.
 over=Image.new('RGBA',(W,H));d=ImageDraw.Draw(over)
 for x in range(480,650):d.line((x,0,x,H),fill=(21,48,71,round(255*(1-ease((x-480)/170)))))
 im=Image.alpha_composite(im.convert('RGBA'),over);d=ImageDraw.Draw(im)
 d.text((64,70),'ЭКО БУНИНО',font=font(25,True),fill='#b8d4e3')
 d.multiline_text((60,270),sh['title'],font=font(53,True),fill='#fff1d7',spacing=18)
 d.multiline_text((64,740),sh['sub'],font=font(24),fill='#d4dfe2',spacing=8)
 if sh_id=='father':d.text((64,920),'Иллюстративная история',font=font(20),fill='#b8ccd5')
 return im.convert('RGB')
TRACE_POS=[(66,179),(422,387),(842,143)]
@lru_cache(None)
def trace(i):return Image.open(S/f'WindowTrace{i}.png').convert('RGBA')
def frame(k):
 sh=next(s for s in SHOTS if s['start']<=k<s['end']);local=k-sh['start'];u=local/(sh['end']-sh['start']-1)
 if sh['type']=='illustration':return illustrated(sh['id']).copy()
 im=photo(sh['photo']).copy()
 if sh['type']=='windows':
  im=im.convert('RGBA')
  # Middle inherited trace crossed a foreground AC basket; omit that marker.
  for order,i in enumerate([0,2]):
   a=ease((local-order*22)/12);t=trace(i).copy();t.putalpha(t.getchannel('A').point(lambda v:round(v*a)));im.alpha_composite(t,TRACE_POS[i])
  im=im.convert('RGB')
 else:
  # A photographic camera crop changes framing, never a house's geometry.
  z=1+.023*u;q=im.resize((round(W*z),round(H*z)),R)
  im=q.crop(((q.width-W)//2,(q.height-H)//2,(q.width+W)//2,(q.height+H)//2))
 return Image.alpha_composite(im.convert('RGBA'),photographic_caption(sh['title'],sh['sub'])).convert('RGB')