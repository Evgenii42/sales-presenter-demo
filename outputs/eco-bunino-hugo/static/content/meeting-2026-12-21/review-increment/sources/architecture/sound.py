from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math,sys,subprocess,hashlib,os,argparse,shutil
BASE=Path(__file__).resolve().parent
PLAN=json.loads((BASE/'source/direction-packet.json').read_text('utf8'))
S=2;W,H=1920,1080
BLUE='#087fff';INK='#000000';MUTED='#000000';WHITE='#ffffff';BG='#ffffff';AMBER='#d79a45'
def font(n,bold=False):return ImageFont.truetype(str(BASE/'source'/('CoFoSans-Medium.otf'if bold else'CoFoSans-Regular.otf')),n*S)
def frame(n):
 i=next((i for i,b in enumerate(PLAN['beats'])if b['start']<=n<b['end']),7);beat=PLAN['beats'][i];t=n/25
 im=Image.new('RGB',(W*S,H*S),BG);d=ImageDraw.Draw(im)
 def box(xy,fill,outline=None,width=1,r=0):
  xy=tuple(round(v*S)for v in xy)
  if r:d.rounded_rectangle(xy,r*S,fill=fill,outline=outline,width=width*S)
  else:d.rectangle(xy,fill=fill,outline=outline,width=width*S)
 def line(points,fill,width=3):d.line([(int(x*S),int(y*S))for x,y in points],fill=fill,width=width*S,joint='curve')
 def text(x,y,s,size=32,fill=INK,bold=False):
  if s.isupper():s=s.capitalize()
  if y<232 or y>850:fill='#000000';x=max(96,x)
  d.text((x*S,y*S),s,font=font(max(24,size),bold),fill=fill)
 def dot(x,y,r,fill):d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=fill)
 def arrow(x1,y1,x2,y2,c=BLUE,w=4):
  line([(x1,y1),(x2,y2)],c,w);a=math.atan2(y2-y1,x2-x1);r=14;line([(x2-r*math.cos(a-.45),y2-r*math.sin(a-.45)),(x2,y2),(x2-r*math.cos(a+.45),y2-r*math.sin(a+.45))],c,w)
 def tag(x,y,label,active=False):
  width=int(d.textlength(label,font=font(27,True))/S)+40;box((x,y,x+width,y+47),BLUE if active else'#e7eef5',r=14);text(x+20,y+7,label,27,WHITE if active else MUTED,True)
 text(74,38,'АРХИТЕКТУРА И ТЕХНОЛОГИИ',24,BLUE,True);text(74,93,beat['title'],58,INK,True)
 text(75,171,'Принцип передачи звука · условная схема',27,MUTED)
 # Main diagram: two airy rooms, sectioned slabs, large central construction.
 box((74,232,1846,850),'#F4F6FC',r=26);box((80,238,1840,840),WHITE,r=23)
 box((114,285,934,727),'#edf5ff',r=17);box((1010,285,1806,727),'#f1f5f7',r=17)
 text(147,308,'ИСТОЧНИК',25,MUTED,True);text(1047,308,'СОСЕДНЕЕ ПОМЕЩЕНИЕ',25,MUTED,True)
 # Subtle perspective floor strip and dimension-free hatching.
 box((114,727,1806,792),'#c4d2de');box((114,727,1806,738),'#a6bdcf')
 for x in range(120,1800,26):line([(x,789),(x+34,751)],'#aabfce',1)
 wallactive=i in[1,2,3,6,7];wallc=BLUE if wallactive else'#7592a8'
 box((934,280,1010,727),wallc);box((950,280,963,727),'#dbe7f1');box((978,280,990,727),'#9db9ce')
 for y in range(289,719,24):line([(937,y+15),(948,y+3)],'#73a1c7',1)
 # Neutral speaker icon; absolutely no character.
 if i not in[4,5]:
  box((235,446,276,518),BLUE,r=4);d.polygon([(276*S,446*S),(324*S,414*S),(324*S,550*S),(276*S,518*S)],fill=BLUE)
 # Moving wave fronts with soft progressive size and mild transmitted curves.
 if i in[0,2,3,6]:
  phase=(t*.75)%1
  for j in range(5):
   x=360+((j/5+phase)%1)*520;radius=55+(x-360)*.23
   a=math.asin(min(.96,radius/210));pts=[(x+44*math.cos(z),482+radius*math.sin(z))for z in[-1.2+k*2.4/35 for k in range(36)]]
   line(pts,BLUE,4 if i==2 else 3)
  for j in range(3):
   x=1060+((j/3+phase)%1)*330;rad=28+(x-1060)*.05
   line([(x+20*math.cos(z),482+rad*math.sin(z))for z in[-1.2+k*2.4/24 for k in range(25)]],'#8cb9e0',3)
  arrow(367,646,879,646);arrow(1055,646,1408,646,'#7ba9cc',3)
  text(400,583,'Колебания воздуха',31,BLUE,True);text(1145,583,'Передача через стену',29,MUTED)
 # Structural pulse animation: source icon on floor, no foot/body clip.
 if i in[1,4,5,6]:
  box((435,673,543,704),AMBER,r=13);dot(523,659,13,AMBER)
  arrow(489,609,489,661,AMBER,5)
  route=[(493,740),(975,740),(975,674),(1040,674)]
  if i==5:route=[(493,740),(973,740),(973,603),(1015,603)]
  line(route,AMBER,6)
  total=sum(math.dist(a,b)for a,b in zip(route,route[1:]));at=((t*.58)%1)*total
  for a,b in zip(route,route[1:]):
   dist=math.dist(a,b)
   if at<=dist:dot(a[0]+(b[0]-a[0])*at/dist,a[1]+(b[1]-a[1])*at/dist,10,AMBER);break
   at-=dist
  if i in[4,5]:text(270,374,'Удар → вибрация конструкции',36,INK,True)
  if i==5:box((911,693,1033,783),None,AMBER,4,r=12);text(1140,560,'Примыкание',37,INK,True);arrow(1150,613,1037,716,AMBER)
 if i in[0,1,6,7]:
  tag(155,792,'Стена',i in[1,6,7]);tag(360,792,'Пол',i in[1,6,7]);tag(525,792,'Стыки',i in[1,6,7])
 else:
  text(131,801,'Источник → конструкция → соседнее помещение',23,MUTED)
 # Contextual copy and sequence progress.
 text(96,883,beat['caption'],40,INK,True)
 text(96,956,'Параметры стен, пола и примыканий уточняются для выбранного корпуса.',27,MUTED)
 for j in range(8):box((75+j*222,1030,75+j*222+208,1037),BLUE if j<=i else'#dce5ed',r=3)
 return im.resize((W,H),Image.Resampling.LANCZOS)

def main():
 parser=argparse.ArgumentParser(description='Rebuild the qualitative sound-transmission diagram; silent CPU graphics,25fps.')
 parser.add_argument('--preview',type=int,help='Write one exact frame number0..749')
 parser.add_argument('--render',action='store_true',help='Render750frames and mux the eight sourcechapters')
 parser.add_argument('--output',type=Path,default=Path('sound-quality-rebuild.webm'))
 args=parser.parse_args()
 if args.preview is not None:
  if not 0<=args.preview<PLAN['frames']:parser.error('Previewframe mustbe0..749')
  frame(args.preview).save(args.output.with_suffix('.png'));return
 if not args.render:parser.print_help();return
 ff=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg')
 if not ff:parser.error('SetFFMPEG_BIN or installffmpeg onPATH')
 temporary=args.output.with_name(args.output.stem+'-video.webm')
 p=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-an','-c:v','libvpx-vp9','-crf','20','-b:v','0','-deadline','good','-cpu-used','4','-row-mt','1','-threads','4','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',str(temporary)],stdin=subprocess.PIPE)
 for n in range(PLAN['frames']):p.stdin.write(frame(n).tobytes())
 p.stdin.close()
 if p.wait()!=0:raise RuntimeError('ffmpegencodefailed')
 metadata=args.output.with_suffix('.ffmeta');lines=[';FFMETADATA1']
 for i,(time,title)in enumerate(PLAN['chapters']):
  end=round(PLAN['chapters'][i+1][0]*25)if i+1<len(PLAN['chapters'])else PLAN['frames']
  lines+=['[CHAPTER]','TIMEBASE=1/25','START='+str(round(time*25)),'END='+str(end),'title='+title]
 metadata.write_text('\n'.join(lines)+'\n','utf8')
 subprocess.run([ff,'-v','error','-y','-i',str(temporary),'-i',str(metadata),'-map','0:v','-map_metadata','1','-map_chapters','1','-c','copy',str(args.output)],check=True)
 print(args.output,hashlib.sha256(args.output.read_bytes()).hexdigest())
if __name__=='__main__':main()
