from pathlib import Path
import json,subprocess,hashlib,math,os,shutil
from PIL import Image,ImageDraw,ImageFont,ImageOps
O=Path(__file__).resolve().parent;R=O.parents[4];PRE=O
FF=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg');assert FF,'Set FFMPEG_BIN or install ffmpeg in PATH'
D=json.loads((PRE/'direction-packet.json').read_text('utf8'));W,H=1920,1080;BLUE='#007BFC';BLACK='#000000';LIGHT='#F4F6FC';GRAY='#BDC6D7'
F=lambda n,med=False:ImageFont.truetype(str(R/'content/meeting-2026-12-16/video-kit/kit/fonts'/('CoFoSans-Medium.otf'if med else'CoFoSans-Regular.otf')),n)
photos={k:Image.open(PRE/'sources'/f).convert('RGB')for k,f in [('door','door.webp'),('walk','walk.webp'),('forest','forest-maria.webp')]}
shops=[Image.open(PRE/'sources'/f'pickup-{n}.jpg').convert('RGB')for n in range(3)]
def text(im,s,x,y,n=40,med=False,maxw=1728):
 d=ImageDraw.Draw(im);words=s.split();lines=[];line='';font=F(n,med)
 for word in words:
  v=(line+' '+word).strip()
  if line and d.textlength(v,font=font)>maxw:lines.append(line);line=word
  else:line=v
 if line:lines.append(line)
 for l in lines:d.text((x,y),l,font=font,fill=BLACK);y+=n+8
 return y
def trap(im,box,fill):
 # Rounded perspective shape. H/10 shear; circular rounding of adjacent edges.
 x,y,r,b=box;h=b-y;sh=h/10;pts=[(x+sh,y),(r,y),(r-sh,b),(x,b)];rad=min((r-x)*.05,h*.3);outline=[]
 for i,p in enumerate(pts):
  a=pts[i-1];c=pts[(i+1)%4];la=math.dist(p,a);lc=math.dist(p,c);p1=(p[0]+(a[0]-p[0])*rad/la,p[1]+(a[1]-p[1])*rad/la);p2=(p[0]+(c[0]-p[0])*rad/lc,p[1]+(c[1]-p[1])*rad/lc)
  for j in range(13):t=j/12;outline.append(((1-t)**2*p1[0]+2*(1-t)*t*p[0]+t*t*p2[0],(1-t)**2*p1[1]+2*(1-t)*t*p[1]+t*t*p2[1]))
 ImageDraw.Draw(im).polygon(outline,fill=fill)
def frame(i,n):
 s=D['shots'][i];t=n/(s['end']-s['start']-1);im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
 text(im,'С питомцем · Эко Бунино',96,62,24);text(im,f'{i+1}/6',1750,62,24)
 y=text(im,s['heading'],96,105,48,True);text(im,s['line'],96,y+18,40)
 if i in[3,4]:
  if i==3:
   text(im,'Мокрый нос · Куприна, 34к2',96,302,40,True);text(im,'Пункт самовывоза интернет-заказов зоомагазина',96,356,32)
  else:
   for k,label in enumerate(['1  Заказ на mokryinos.ru','2  Готовность подтверждена?']):
    x=96+k*882;trap(im,(x,305,x+846,405),LIGHT);text(im,label,x+34,328,32,True,maxw=790)
    progress=max(0,min(1,(t-k*.25)/.25));ImageDraw.Draw(im).line((x+34,390,x+34+770*progress,390),fill=BLUE,width=4)
  for k,src in enumerate(shops):
   x=96+k*588;pic=ImageOps.contain(src,(510,318),Image.Resampling.LANCZOS);blank=Image.new('RGB',pic.size,'white');alpha=max(0,min(1,(t-k*.1)/.05))if i==3 else 1
   im.paste(Image.blend(blank,pic,alpha),(x+(552-pic.width)//2,450));text(im,['У дома на Куприна','Вывеска пункта','Внутри пункта'][k],x,790,32,True,maxw=552)
  text(im,'Фото: официальный сайт «Мокрый нос» · наличие заказа уточняется',96,855,24)
 else:
  pic=ImageOps.contain(photos[{0:'door',1:'walk',2:'forest',5:'door'}[i]],(1704,490),Image.Resampling.LANCZOS)
  # Framing translates gently without cropping, stretching or altering source colors.
  im.paste(pic,((W-pic.width)//2+round(10*(t-.5)),310+(500-pic.height)//2))
  if i==2:text(im,'Лесная дорожка — фото из материалов проекта; точный вход уточним от дома',96,850,24)
 text(im,'Сценарий прогулки · путь от конкретного дома выбираем отдельно',96,905,24)
 current=0 if i==0 else 1 if i<3 else 2 if i<5 else 3
 labels=['Из дома','Прогулка','Корм по пути','Домой']
 for k,l in enumerate(labels):
  x=96+k*441;d=ImageDraw.Draw(im);d.ellipse((x,975,x+14,989),fill=BLUE if k==current else GRAY);text(im,l,x+30,960,32,k==current,maxw=390)
  if k<3:d.line((x+305,983,x+407,983),fill=GRAY,width=3)
 return im
if __name__=='__main__':
 import sys
 if '--preview'in sys.argv:
  for i,s in enumerate(D['shots']):frame(i,(s['end']-s['start'])//2).save(O/f'preview-{i}.jpg',quality=94)
  sys.exit()
 meta=O/'chapters.ffmeta';meta.write_text(';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE=1/25\nSTART={s['start']}\nEND={s['end']}\ntitle={s['chapter']}\n"for s in D['shots']),'utf8')
 mp4=O/'pet-life-brand-r03.mp4';p=subprocess.Popen([str(FF),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','pipe:0','-i',str(meta),'-map_chapters','1','-map_metadata','1','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-threads','3','-movflags','+faststart',str(mp4)],stdin=subprocess.PIPE)
 try:
  for i,s in enumerate(D['shots']):
   for n in range(s['end']-s['start']):p.stdin.write(frame(i,n).tobytes())
   print('composed',s['id'],flush=True)
 finally:p.stdin.close()
 assert p.wait()==0
 subprocess.run([str(FF),'-v','error','-y','-i',str(mp4),'-i',str(meta),'-map_chapters','1','-map_metadata','1','-c:v','libvpx-vp9','-crf','28','-b:v','0','-deadline','good','-cpu-used','4','-row-mt','1','-threads','3','-pix_fmt','yuv420p',str(O/'pet-life-brand-r03.webm')],check=True)
 print('Brand r03 masters ready',flush=True)
