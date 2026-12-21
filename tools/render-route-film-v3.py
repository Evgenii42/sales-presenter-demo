"""Reproducible photo-card graphics. Resolve performs the final montage/export.

Photographs are real licensed sources. This tool lays out text and crops only;
it does not generate or alter the depicted architecture. Native text is baked
into scene source clips; editable copy and photos remain in the JSON package.
"""
import argparse,json,math,os,pathlib,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3';OUT=ROOT/'outputs/route-film-v3-2026-12-18'
story=json.loads((SRC/'storyboard.json').read_text(encoding='utf-8'))
photos={p['id']:p for p in json.loads((SRC/'photo-manifest.json').read_text(encoding='utf-8'))}
photo_pixels={k:Image.open(SRC/p['file']).convert('RGB') for k,p in photos.items()}
W,H,FPS=story['width'],story['height'],story['fps'];NAVY='#172E58';BLUE='#007BFC';LIGHT='#F4F6FC';GRAY='#536580'
FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'
def font(size,regular=False):return ImageFont.truetype(str(FONT/('CoFoSans-Regular.otf' if regular else 'CoFoSans-Medium.otf')),size)
def put(d,xy,text,size=24,color=NAVY,regular=False):d.text(xy,text,font=font(size,regular),fill=color)
def wrap(d,text,size,width):
 lines=['']
 for word in text.split():
  test=(lines[-1]+' '+word).strip()
  if d.textlength(test,font=font(size))>width and lines[-1]:lines.append(word)
  else:lines[-1]=test
 assert all(d.textlength(s,font=font(size))<=width for s in lines),(text,width)
 return lines
def multiline(d,xy,text,size,width,color=NAVY,leading=4,maxlines=3):
 lines=wrap(d,text,size,width);assert len(lines)<=maxlines,(text,lines)
 for i,line in enumerate(lines):put(d,(xy[0],xy[1]+i*(size+leading)),line,size,color)
 return len(lines)*(size+leading)
def transfer(n):return 'без пересадок' if n==0 else ('1 пересадка' if n==1 else '2 пересадки')
def base(scene,index):
 im=Image.new('RGB',(W,H),LIGHT);d=ImageDraw.Draw(im)
 put(d,(48,22),'ЭКО БУНИНО  /  ВАШИ МАРШРУТЫ',17,GRAY)
 put(d,(W-190,22),f"{scene['chapter']:02d} / 05"+(' · '+scene['page'] if scene.get('page') else ''),17,BLUE)
 put(d,(48,57),scene['title'],37)
 put(d,(48,106),scene['subtitle'],22,GRAY,True)
 return im
def footer(im,scene):
 d=ImageDraw.Draw(im);d.line((48,650,W-48,650),fill='#D4DEEC',width=1)
 put(d,(48,665),'От Новомосковской:  1 - красная линия  /  16 - Троицкая линия',18,GRAY)
 put(d,(48,690),'Примерно, между станциями. Подходы, ожидание и путь от метро отдельно. Расчет: nametro.info, 18.12.2026.',17,GRAY,True)
 put(d,(48,717),'Фото: Wikimedia Commons. Авторы, лицензии и источники: /content/meeting-2026-12-16/route-film-v3/photo-credits.html',13,GRAY,True)
def layout(scene):
 count=len(scene['cards'])
 cols=5 if count==5 else (2 if count==4 else 3)
 gap=18 if cols==5 else 22;cw=(W-96-(cols-1)*gap)//cols
 ch=460 if count==5 else 230
 return [(48+(i%cols)*(cw+gap),160+(i//cols)*(ch+18),cw,ch) for i in range(count)]
def template(scene,index):
 im=base(scene,index);d=ImageDraw.Draw(im);slots=[]
 for row,box in zip(scene['cards'],layout(scene)):
  x,y,cw,ch=box;d.rounded_rectangle((x,y,x+cw,y+ch),radius=22,fill='white')
  if len(scene['cards'])==5:
   rect=(x+10,y+10,cw-20,240);tx=x+14
   put(d,(tx,y+267),row['name'],24)
   put(d,(tx,y+310),'≈ '+str(row['minutes'])+' мин',30,BLUE)
   put(d,(tx,y+359),row['station'],22)
   put(d,(tx,y+396),'Старт '+str(row['line'])+' · '+transfer(row['transfers']),20,GRAY,True)
  else:
   pw=195 if len(scene['cards'])==4 else 160
   rect=(x+12,y+12,pw,ch-24);tx=x+pw+28;tw=cw-pw-44
   n=multiline(d,(tx,y+15),row['name'],25,tw,maxlines=2)
   by=y+20+n
   value='≈ '+str(row['minutes'])+' мин'
   if scene['id']=='airports':value='Метро '+value
   put(d,(tx,by),value,30,BLUE)
   st='до м. '+row['station'] if scene['id']=='airports' else row['station']
   sy=by+39
   sn=multiline(d,(tx,sy),st,20,tw,maxlines=2)
   put(d,(tx,sy+sn+3),'Старт '+str(row['line'])+' · '+transfer(row['transfers']),18,GRAY,True)
   ny=sy+sn+32
   nn=multiline(d,(tx,ny),row['note'],20 if scene['id']=='airports' else 18,tw,color=GRAY,maxlines=3)
   assert ny+nn<=y+ch-8,(scene['id'],row['id'],ny+nn,y+ch)
  slots.append((row['id'],rect))
 footer(im,scene)
 if scene['id']=='personal':
  d=ImageDraw.Draw(im);d.rounded_rectangle((48,166,780,626),radius=28,fill='white')
  put(d,(86,207),'Куда вы ездите чаще всего?',32)
  for i,t in enumerate(['Проверим путь от выбранного корпуса','Сравним привычный час выезда','Учтем пересадки и дорогу пешком']):
   yy=285+i*89;d.ellipse((86,yy,122,yy+36),fill=BLUE);put(d,(98,yy+4),str(i+1),22,'white');put(d,(143,yy+4),t,25)
  slots=[('vdnh',(812,166,676,460))]
 return im,slots
def frame(template,slots,t):
 im=template.copy()
 for ident,(x,y,w,h) in slots:
  photo=photo_pixels[ident]
  z=1.025-.025*t
  crop=ImageOps.fit(photo,(math.ceil(w*z),math.ceil(h*z)),method=Image.Resampling.LANCZOS)
  dx=(crop.width-w)//2;dy=(crop.height-h)//2;crop=crop.crop((dx,dy,dx+w,dy+h))
  mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=14,fill=255)
  im.paste(crop,(x,y),mask)
 return im
parser=argparse.ArgumentParser();parser.add_argument('--previews',action='store_true');parser.add_argument('--only');args=parser.parse_args()
(SRC/'scene-sources').mkdir(exist_ok=True)
if not args.previews:
 sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
 ff=imageio_ffmpeg.get_ffmpeg_exe()
for index,scene in enumerate(story['scenes']):
 if args.only and args.only!=scene['id']:continue
 fixed,slots=template(scene,index);first=frame(fixed,slots,0)
 first.save(SRC/'scene-sources'/(scene['id']+'.png'))
 if args.previews:continue
 path=OUT/(scene['id']+'-source-'+scene.get('sourceVariant',story['sourceVariant'])+'.mp4');assert not path.exists(),'Version the new source instead of overwriting it'
 cmd=[ff,'-hide_banner','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-color_range','tv','-movflags','+faststart',str(path)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(scene['seconds']*FPS):p.stdin.write(frame(fixed,slots,i/(scene['seconds']*FPS-1)).tobytes())
 p.stdin.close();assert p.wait()==0
 print(scene['id'],scene['seconds'],'seconds rendered',flush=True)
print('Graphics ready',flush=True)
