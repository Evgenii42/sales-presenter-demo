"""Short selection recap from the earlier stage9; all plans are archived examples."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageOps
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[2];W,H=1920,1080;FPS=25
NAVY='#000000';BLUE='#007BFC';LIGHT='#F4F6FC';AIR='#BBDEFC';GREY='#BDC6D7'
SHOTS=[
 ('Сначала — дом и ваши маршруты','Расположение корпуса, двор и выезд сверим на актуальном генплане.'),
 ('Планировка под ваш обычный день','Где работать, собираться вместе и отдыхать наедине?'),
 ('Мебель, проходы и хранение','Сравним размеры и место для вещей. Кладовую проверим отдельно.'),
 ('Бюджет и срок переезда','Цена, способ оплаты и подготовка к въезду — один общий план.'),
 ('Оставим два варианта для сравнения','Сопоставим главное условие, компромиссы и вопросы по квартирам.'),
 ('От выбора — к следующему шагу','Посмотрим подходящие предложения и договоримся: просмотр или расчет условий.')]
def font(n,b=False):return ImageFont.truetype(str(ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'/('CoFoSans-Medium.otf'if b else'CoFoSans-Regular.otf')),n)
def text(d,xy,s,n=40,b=False,c=NAVY,width=1728):
 # Preserve the type scale: wrap instead of silently shrinking.
 f=font(n,b);words=s.split();lines=[];line=''
 for word in words:
  test=(line+' '+word).strip()
  if f.getlength(test)>width and line:lines.append(line);line=word
  else:line=test
 if line:lines.append(line)
 for k,line in enumerate(lines):
  assert f.getlength(line)<=width,(line,n,width)
  d.text((xy[0],xy[1]+k*round(n*1.3)),line,font=f,fill=c)
 return len(lines)
def plaque(im,box,fill):
 # Rounded trapezoid, horizontal shift H/10; circular corner radius 5%W.
 x0,y0,x1,y1=box;w=x1-x0;h=y1-y0;r=round(w*.05);s=h/10
 # Round every trapezoid corner along its two actual edges, supersampled.
 import math
 vertices=[(s,0),(w-1,0),(w-1-s,h-1),(0,h-1)];points=[]
 for k,v in enumerate(vertices):
  prev=vertices[k-1];nxt=vertices[(k+1)%4]
  def toward(a):
   length=math.dist(v,a);return(v[0]+(a[0]-v[0])*r/length,v[1]+(a[1]-v[1])*r/length)
  a,b=toward(prev),toward(nxt)
  for step in range(25):
   u=step/24;points.append(((1-u)**2*a[0]+2*(1-u)*u*v[0]+u*u*b[0],(1-u)**2*a[1]+2*(1-u)*u*v[1]+u*u*b[1]))
 mask=Image.new('L',(w*3,h*3));ImageDraw.Draw(mask).polygon([(round(x*3),round(y*3))for x,y in points],fill=255);mask=mask.resize((w,h),Image.Resampling.LANCZOS)
 im.paste(Image.new('RGB',(w,h),fill),(x0,y0),mask)
def plan(im,lot,box):
 raw=Image.open(ROOT/f'media/editor/closing-plan-{lot}.webp').convert('RGBA');src=Image.new('RGBA',raw.size,'white');src.alpha_composite(raw);src=src.convert('RGB');pic=ImageOps.contain(src,(box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS);im.paste(pic,(box[0]+(box[2]-box[0]-pic.width)//2,box[1]+(box[3]-box[1]-pic.height)//2))
def frame(n):
 j=n//125;t=(n%125)/124;e=min(1,t*3);e=e*e*(3-2*e)
 im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
 text(d,(96,96),SHOTS[j][0],48,True,width=1630)
 if j in [0,5]:
  source=Image.open(ROOT/'media/brand/photo-75dae61d400df1bcc659.webp').convert('RGB')
  s=1+.025*t;photo=ImageOps.fit(source,(round(1728*s),round(620*s)),Image.Resampling.LANCZOS);photo=ImageOps.fit(photo,(1728,620));im.paste(photo,(96,184));d=ImageDraw.Draw(im)
  if j==5:
   for k,line in enumerate(['Проверить наличие','Уточнить условия покупки','Назначить просмотр']):
    if t>k*.22:
     plaque(im,(120,232+k*140,940,340+k*140),'white');d=ImageDraw.Draw(im);text(d,(160,262+k*140),line,40,True,width=730)
 elif j in [1,4]:
  for k,(lot,label,area)in enumerate([(322558,'1-комнатная','32,8 м²'),(334093,'2-комнатная','53,8 м²')]):
   x=96+k*900+round((1-e)*(24 if k==0 else -24));d.rounded_rectangle((x,184,x+828,812),radius=24,fill=LIGHT);plan(im,lot,(x+24,208,x+804,708));d=ImageDraw.Draw(im);text(d,(x+32,728),label,40,True);text(d,(x+574,735),area,32,width=220)
  if j==4:
   for k,line in enumerate(['Что подходит вашему дню','Какие вопросы проверить']):
    if t>k*.25:text(d,(128+k*900,782),line,24,False,NAVY,width=750)
 elif j==2:
  pic=ImageOps.fit(Image.open(ROOT/'media/deck/closet.webp').convert('RGB'),(1008,620),Image.Resampling.LANCZOS);im.paste(pic,(96,184));d=ImageDraw.Draw(im)
  for k,line in enumerate(['Мебель по размерам','Свободные проходы','Хранение на каждый день']):
   if t>=k*.2:text(d,(1152,256+k*170),line,40,True,width=672)
  d.rectangle((112,752,626,792),fill='white');text(d,(128,758),'Пример организации хранения',24)
 else:
  labels=['Квартира','Обустройство','Переезд'];sub=['Цена и способ оплаты','Отделка и нужные опции','Ключи и дата въезда']
  for k,(title,line)in enumerate(zip(labels,sub)):
   x=96+k*588;plaque(im,(x,280,x+552,684),AIR if k==0 else LIGHT);d=ImageDraw.Draw(im)
   text(d,(x+48,344),title,48,True,width=456);text(d,(x+48,440),line,40,width=456)
   if t>=k*.23:text(d,(x+48,588),str(k+1),48,True,width=70)
   if k<2 and t>(k+.5)*.23:d.line((x+556,490,x+580,490),fill=BLUE,width=4)
  text(d,(96,752),'Условия и даты проверяем по документам выбранного лота.',32)
 d=ImageDraw.Draw(im);d.rectangle((0,832,W,H),fill='white');text(d,(96,848),SHOTS[j][1],40,width=1728)
 text(d,(96,960),'Планы — архивные примеры. Наличие, размеры и условия выбранной квартиры уточняются в каталоге и документах.',24,width=1728)
 text(d,(1760,110),f'{j+1}/6',24,c=NAVY,width=64)
 return im
def main():
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['preview','render']);a.add_argument('--out',type=pathlib.Path,required=True);args=a.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
 if args.mode=='preview':
  for j in range(6):frame(j*125+100).save(out/f'preview-{j}.jpg',quality=95)
  return
 ff=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg');assert ff
 raw=out/'selection-raw.webm';p=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-an','-c:v','libvpx-vp9','-crf','24','-b:v','0','-deadline','realtime','-cpu-used','6','-threads','2','-row-mt','1','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(raw)],stdin=subprocess.PIPE)
 try:
  for n in range(750):p.stdin.write(frame(n).tobytes())
 finally:p.stdin.close()
 assert p.wait()==0
 meta=';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/25\nSTART={i*125}\nEND={(i+1)*125}\ntitle={title}\n'for i,(title,_)in enumerate(SHOTS));(out/'chapters.ffmeta').write_text(meta,'utf8')
 dst=out/'selection-summary-brand-r02.webm';subprocess.run([ff,'-v','error','-y','-i',str(raw),'-i',str(out/'chapters.ffmeta'),'-map','0:v','-map_chapters','1','-map_metadata','1','-c','copy',str(dst)],check=True)
 md5=subprocess.check_output([ff,'-v','error','-threads','1','-i',str(dst),'-f','framemd5','-threads','1','-']).decode();assert sum(1 for x in md5.splitlines()if x and not x.startswith('#'))==750
 (out/'decode.framemd5').write_text(md5,'utf8')
 delivery={'file':dst.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'bytes':dst.stat().st_size,'frames':750,'fps':25,'width':1920,'height':1080,'chapters':[[i*5,t]for i,(t,_)in enumerate(SHOTS)],'audio':False,'method':'CPUeditorialtechnicalmotion,nocharacters,noactualofferpromise'}
 (out/'release.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2)+'\n','utf8')
if __name__=='__main__':main()
