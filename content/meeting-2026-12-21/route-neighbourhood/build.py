"""CPU map continuation in the existing route visual language; no author-data writes."""
import argparse,hashlib,json,math,os,pathlib,shutil,subprocess
from PIL import Image,ImageDraw,ImageFont
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
W,H=1920,1080
BLUE='#007bfc';GREEN='#249775';NAVY='#173957'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(a):return subprocess.check_output([str(x)for x in a],stderr=subprocess.STDOUT)
def world(lat,lon,z=12):
 n=256*2**z
 return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def font(n,b=False):
 f=os.environ.get('BOLD_FONT'if b else'REGULAR_FONT')
 if not f:f=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'/('CoFoSans-Medium.otf'if b else'CoFoSans-Regular.otf')
 return ImageFont.truetype(str(f),n)
def prepare():
 cache=ROOT/'content/meeting-2026-12-19/evgenii-routes/map-tiles'
 cx,cy=world(55.530,37.405);left,top=round(cx-768),round(cy-373)
 base=Image.new('RGB',(1536,746));tiles=[]
 for x in range(left//256,(left+1535)//256+1):
  for y in range(top//256,(top+745)//256+1):
   f=cache/f'12-{x}-{y}.png';assert f.is_file(),f
   base.paste(Image.open(f).convert('RGB'),(x*256-left,y*256-top));tiles.append({'file':f.name,'sha256':sha(f)})
 # Match the light OSM texture of the current route movie, not a new dashboard.
 base=Image.blend(base,Image.new('RGB',base.size,'#f4f8ff'),.27)
 base.save(P/'basemap.webp',lossless=True)
 data={'left':left,'top':top,'zoom':12,'source':'https://www.openstreetmap.org/copyright','tiles':tiles,'orientationOnly':True,'points':{
  'project':[55.544995,37.456218],'sosenki':[55.551944,37.431389],'troitsk':[55.483889,37.305278],
  'desna':[55+29/60+38/3600,37+18/60+7/3600],
  'physics':[55.4758,37.2951],
  'ostafyevo':[55+29/60+53/3600,37+29/60+51/3600],
  'lipovy':[55.568,37.486]},
 'pointScope':'Regional orientation, no entrance location, road itinerary or tunnel alignment. Lipovy is an approximate park vicinity, not a gate.',
 'future':'Sosenki to Troitsk is shown schematically as a future southern extension, not an operating journey. No duration or opening promise.',
 'sources':[
  'https://transport.mos.ru/mostrans/all_news/129069',
  'https://www.sobyanin.ru/districts/troitsk',
  'https://museum.cpm.moscow/museums/651',
  'https://dutroitsk.ru/museum/',
  'https://www.ostafyevomuseum.ru/',
  'https://ru.wikipedia.org/wiki/Остафьево_(усадьба)',
  'https://yandex.com/maps/org/lipovy_park/55575749503/',
  'https://maglyproekt.com/projects/lipovi',
  'https://www.bebeshka.info/troitsk/fizicheskaya-kunstkamera-58677/',
  'https://foto-planeta.com/np/1000046502/park-pravyy-bereg-desny.html']}
 (P/'geography.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def point(data,key):
 x,y=world(*data['points'][key]);return ((x-data['left'])*1.25,(y-data['top'])*1.25)
def pin(d,data,key,title,sub,box,color=BLUE):
 px,py=point(data,key);x,y=box;f=font(30,True);s=font(23)
 width=max(f.getlength(title),s.getlength(sub))+34
 d.line([(px,py),(x+width/2,y+41)],fill=color,width=3)
 d.ellipse((px-8,py-8,px+8,py+8),fill='white',outline=color,width=4)
 d.rounded_rectangle((x,y,x+width,y+88),radius=18,fill='white',outline=color,width=2)
 d.text((x+17,y+10),title,font=f,fill=color);d.text((x+17,y+50),sub,font=s,fill=NAVY)
def dash(d,a,b,progress=1):
 length=math.dist(a,b)
 for t in range(0,int(length*progress),27):
  u=t/length;v=min(t+17,length*progress)/length
  d.line([(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v)],fill=GREEN,width=7)
def picture(n):
 data=json.loads((P/'geography.json').read_bytes())
 im=Image.new('RGB',(W,H),'white');im.paste(Image.open(P/'basemap.webp').resize((1920,933),Image.Resampling.LANCZOS),(0,0));d=ImageDraw.Draw(im)
 d.rounded_rectangle((35,25,1540,100),radius=20,fill='white')
 d.text((58,40),'После продления — в Троицк. Что еще посмотреть рядом?',font=font(38,True),fill=NAVY)
 d.rounded_rectangle((35,117,675,164),radius=17,fill=GREEN)
 d.text((54,125),'Южный участок метро строится',font=font(27,True),fill='white')
 a,b=point(data,'sosenki'),point(data,'troitsk');t=max(0,min(1,(n-18)/135));ease=t*t*(3-2*t)
 dash(d,a,b,ease)
 if t>0:
  x,y=a[0]+(b[0]-a[0])*ease,a[1]+(b[1]-a[1])*ease
  d.ellipse((x-11,y-11,x+11,y+11),fill=GREEN,outline='white',width=4)
 pin(d,data,'project','Эко Бунино','Начало вашей поездки',(1190,335))
 pin(d,data,'sosenki','Сосенки','Будущая станция',(820,170),GREEN)
 pin(d,data,'troitsk','Троицк','После открытия участка',(230,655),GREEN)
 if n>=145:pin(d,data,'desna','Парки у Десны','«Правый берег» и «Троицкое»',(60,415))
 if n>=215:pin(d,data,'physics','Физическая кунсткамера','Научные опыты · по записи',(65,790))
 if n>=260:pin(d,data,'ostafyevo','Остафьево','Музей-заповедник и парк',(1390,655))
 if n>=310:pin(d,data,'lipovy','Липовый парк','Прогулка в Коммунарке',(1420,175))
 captions=[('После продления: в будни — к БКЛ, в выходной — в сторону Троицка.',0),('Троицк: прогулка у воды и в парке усадьбы «Троицкое».',165),('Для любопытных — научная экскурсия в «Физической кунсткамере».',243),('Еще два разных направления: Остафьево и Липовый парк.',321)]
 title=next(s for s,start in reversed(captions)if n>=start)
 d.rectangle((0,933,1920,1080),fill='white');d.rectangle((0,933,8,1080),fill=BLUE)
 d.text((45,950),title,font=font(30),fill=NAVY)
 d.text((45,1001),'От станции до парков — отдельный путь. Направление метро схематично; время здесь не рассчитано.',font=font(23),fill=NAVY)
 d.text((45,1040),'Места для отдельных поездок, а не все в пешей доступности. © OpenStreetMap contributors',font=font(21),fill='#536580')
 return im
def render(out):
 ff=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg');assert ff
 out.mkdir(parents=True,exist_ok=True)
 normal=json.loads((ROOT/'outputs/main-photo-films-2026-12-21/release.json').read_bytes())['films']
 baseplan=json.loads((ROOT/'outputs/main-photo-closing-release-2026-12-21/plan.json').read_bytes())
 sources={f['scene']:f for f in baseplan['newFilms']}
 tail=out/'map-tail.mkv'
 p=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-an','-c:v','ffv1','-threads','2',str(tail)],stdin=subprocess.PIPE)
 try:
  for n in range(409):
   im=picture(n);p.stdin.write(im.tobytes())
   if n in [0,75,150,225,300,408]:im.save(out/f'map-{n:03}.jpg',quality=95)
 finally:p.stdin.close()
 assert p.wait()==0
 results=[]
 cuts={'T01.2':(1247,1592),'T02.6':(1013,1354),'T02.4':(325,680)}
 for scene in ['U05',*cuts]:
  f=sources[scene];source=ROOT/f['alias'];assert sha(source)==f['sha256']
  args=[ff,'-v','error','-y','-filter_complex_threads','1','-i',source]
  if scene=='U05':
   args+=['-i',tail];filters='[0:v]trim=end_frame=350,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]'
   chapters=f['chapters'][:4]+[[14,'После продления — в Троицк'],[20.6,'Парки у Десны'],[23.72,'Научная экскурсия в Троицке'],[26.84,'Остафьево и Липовый парк']];frames=759
  else:
   start,end=cuts[scene];filters=f'[0:v]split[x][y];[x]trim=end_frame={start},setpts=PTS-STARTPTS[a];[y]trim=start_frame={end},setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]'
   chapters=[[t if round(t*25)<start else (round(t*25)-(end-start))/25,title]for t,title in f['chapters']if round(t*25)<start or round(t*25)>=end];frames=f['frames']-(end-start)
  raw=out/(scene+'-raw.webm');dest=out/(scene.lower().replace('.','-')+'-r02.webm')
  run(args+['-filter_complex',filters,'-map','[v]','-an','-frames:v',frames,'-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-threads','2','-row-mt','1','-crf','24','-b:v','0','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',raw])
  meta=';FFMETADATA1\n'
  for i,(t,title)in enumerate(chapters):meta+=f'[CHAPTER]\nTIMEBASE=1/25\nSTART={round(t*25)}\nEND={round(chapters[i+1][0]*25)if i+1<len(chapters)else frames}\ntitle={title}\n'
  metafile=out/(scene+'.ffmeta');metafile.write_text(meta,'utf8')
  run([ff,'-v','error','-y','-i',raw,'-i',metafile,'-map','0:v','-map_chapters','1','-map_metadata','1','-c','copy',dest])
  md5=run([ff,'-v','error','-threads','1','-i',dest,'-map','0:v','-f','framemd5','-threads','1','-']).decode();decoded=sum(1 for x in md5.splitlines()if x and not x.startswith('#'));assert decoded==frames
  results.append({'scene':scene,'file':dest.name,'sha256':sha(dest),'bytes':dest.stat().st_size,'frames':frames,'fps':25,'chapters':chapters,'oldAlias':f['alias'],'oldSha256':f['sha256'],'recordKeys':f['recordKeys'],'removedInterval':cuts.get(scene),'sourceContext':'TroitskparkphotoskeptonlyinT01.3; itsfileunchanged.'})
  print(scene,frames,flush=True)
 (out/'release.json').write_text(json.dumps({'films':results,'allFullDecode':True,'map':'CPUtechnicalanimation,notnativeUEorreal-timeitinerary'},ensure_ascii=False,indent=2)+'\n','utf8')
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','preview','render']);p.add_argument('--out',type=pathlib.Path);a=p.parse_args()
 if a.mode=='prepare':prepare()
 elif a.mode=='preview':
  a.out.mkdir(parents=True,exist_ok=True)
  for n in [0,150,225,300,408]:picture(n).save(a.out/f'map-{n:03}.jpg',quality=95)
 else:render(a.out)
if __name__=='__main__':main()
