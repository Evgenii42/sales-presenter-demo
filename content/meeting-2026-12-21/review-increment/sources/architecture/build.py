from pathlib import Path
import json,subprocess,hashlib,math,os,shutil,sys
from functools import lru_cache
from bisect import bisect_right
from PIL import Image,ImageDraw,ImageFont,ImageOps
import photo,scheme,construction,sound
P=Path(__file__).resolve().parent;ROOT=P.parents[4];S=P/'source';FF=Path(os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg')or'ffmpeg');FP=Path(os.environ.get('FFPROBE_BIN')or shutil.which('ffprobe')or'ffprobe')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),'utf8')
def run(cmd):
 r=subprocess.run([str(x)for x in cmd],capture_output=True)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[-2000:])
 return r.stdout
@lru_cache(None)
def font(n,med=False):return ImageFont.truetype(str(S/('CoFoSans-Medium.otf'if med else'CoFoSans-Regular.otf')),n)
def text(im,x,y,s,size=40,med=False):
 if s.isupper():s=s.capitalize()
 ImageDraw.Draw(im).multiline_text((max(96,x),y),s,font=font(max(24,size),med),fill='black',spacing=12)
def caption(im,s,sub=None):
 im=im.copy();d=ImageDraw.Draw(im);d.rectangle((0,850,1919,1079),fill='white');lines=[];line=''
 for word in s.split():
  nx=(line+' '+word).strip()
  if d.textlength(nx,font=font(40))>1728:lines.append(line);line=word
  else:line=nx
 if line:lines.append(line)
 assert len(lines)<=2
 y=893 if len(lines)==2 or sub else 929
 for ln in lines:text(im,96,y,ln,40);y+=49
 if sub:text(im,96,y+7,sub,24)
 return im
photo.S=S
def photo_caption(title,sub):
 im=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(im);d.rectangle((0,850,1919,1079),fill='white');d.text((96,894),title,font=font(48,True),fill='black');d.text((96,963),sub,font=font(24),fill='black');return im
photo.photographic_caption=photo_caption
construction.txt=lambda im,x,y,s,size=35,color=None,med=False:text(im,x,920 if y==955 else y,s,48 if size==70 else max(24,size),med)
E=json.loads((S/'evening.json').read_text('utf8'))
@lru_cache(None)
def sprite(n):return Image.open(S/(n+'.png')).convert('RGBA')
def scene(shot,k):
 im=Image.new('RGBA',(1920,1080),'white')
 for l in shot['layers']:
  keys=l['keys'];i=max(0,bisect_right([x[0]for x in keys],k)-1);a=keys[i];b=keys[min(len(keys)-1,i+1)];u=(k-a[0])/(b[0]-a[0])if b[0]>a[0]else 0;dx,dy,z=[x+(y-x)*u for x,y in zip(a[1:],b[1:])]
  if z<.002:continue
  n=l['asset'];cx,cy,w,h=E['assets'][n];img=sprite(n)
  if abs(z-1)>.0001:img=img.resize((max(1,round(w*z)),max(1,round(h*z))),Image.Resampling.BICUBIC)
  im.alpha_composite(img,(round(cx+dx-img.width/2),round(cy+dy-img.height/2)))
 return im.convert('RGB')
@lru_cache(None)
def cleanphoto():return ImageOps.fit(Image.open(S/'facade-clean.webp').convert('RGB'),(1920,850))
def photo_insert(title):
 im=Image.new('RGB',(1920,1080),'white');im.paste(cleanphoto(),(0,0));return caption(im,title)
def workcopy(im,mode):
 vals={'sleep':('01 / Спальня',['Спальня без','прохода через','общую зону.'],['Проверьте путь от входа','и положение двери.']),'work':('02 / Рабочее место',['Стол у окна.','Проход свободен.'],['Проверьте свет, блики,','розетки и место для стула.']),'adjacency':('03 / Соседство',['Кто рядом,','пока вы','отдыхаете?'],['Проверьте соседние','помещения и конструкции.'])}
 badge,lines,sub=vals[mode];text(im,96,226,badge,25,True)
 for i,s in enumerate(lines):text(im,96,300+i*68,s,48,True)
 for i,s in enumerate(sub):text(im,96,max(567,325+len(lines)*76)+i*49,s,40)
def planframe(k):
 mode='sleep'if k<225 else'work'if k<375 else'adjacency';t=k/25;t=9+(t-3)*7/6 if mode=='sleep'else 16+(t-9)*7/6 if mode=='work'else 23+t-15
 im=Image.new('RGBA',(1920,1080),'white');scheme.plan(im,t,mode);workcopy(im,mode);scheme.top(im);return im.convert('RGB')
@lru_cache(None)
def official():
 im=Image.new('RGB',(1920,1080),'white');raw=Image.open(S/'official-plan-334093.webp').convert('RGBA');white=Image.new('RGBA',raw.size,'white');white.alpha_composite(raw);z=ImageOps.contain(white.convert('RGB'),(1150,750));im.paste(z,(670+(1150-z.width)//2,96+(750-z.height)//2));z=ImageOps.contain(Image.open(S/'photo-6e87723fb9d8b7cc5f40.webp').convert('RGB'),(530,420));im.paste(z,(96,240));text(im,96,705,'Квартира до отделки',32);text(im,96,900,'План из материалов проекта.',40);text(im,96,956,'Размеры уточняем по выбранному лоту',32);return im
def frame(id,k,f):
 row=next((x for x in f.get('edl',[])if x['startFrame']<=k<x['endFrame']),None)
 if id=='B07':
  if row and row['source']=='prepared-still':return photo_insert(row['caption'])
  if k<200:return photo.frame(k)
  if k<300:
   z=scene(E['shots'][1],k-200)
   if k<209:z=Image.blend(scene(E['shots'][0],99),z,(k-199)/10)
   return caption(z,'Когда в окнах загорается свет','В каждом окне начинается чей-то вечер.')
  return photo.frame(k-100)
 if id=='B07C':
  if row['source']=='prepared-still':return photo_insert(row['caption'])
  return construction.section((k-141+230)/25)
 if id=='S73.1':
  if k<75 or k>=650:
   z=ImageOps.contain(planframe(150),(1920,850));im=Image.new('RGB',(1920,1080),'white');im.paste(z,((1920-z.width)//2,0));return caption(im,row['caption'])
  if 525<=k<650:return official().copy()
  return planframe(k)
 return sound.frame(k)
def main():
 plan=json.loads((P/'plan.json').read_text('utf8'));refine='--finish-s73' in sys.argv;previous=json.loads((P/'release.json').read_text('utf8'))if refine else None;films=[]
 for f in plan['films']:
  id=f['scene']
  if refine and id!='S73.1':films.append(next(x for x in previous['films']if x['scene']==id));continue
  d=P/id;d.mkdir(exist_ok=True);target=d/(id.replace('.','-').lower()+('-brand-r03-final.webm'if refine else'-brand-r03.webm'));assert not target.exists()
  with(d/'render.log').open('w')as log:
   proc=subprocess.Popen([str(x)for x in [FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-an','-c:v','libvpx-vp9','-crf','20','-b:v','0','-deadline','realtime','-cpu-used','6','-row-mt','1','-threads','2','-pix_fmt','yuv420p',d/'video.webm']],stdin=subprocess.PIPE,stderr=log)
   for k in range(f['frames']):
    im=frame(id,k,f);proc.stdin.write(im.tobytes())
    if k in [0,round(f['frames']*.45),f['frames']-1]:im.save(d/f'source-{k:04}.png')
   proc.stdin.close();assert proc.wait()==0
  meta=';FFMETADATA1\n'
  for i,(t,title)in enumerate(f['chapters']):meta+=f'[CHAPTER]\nTIMEBASE=1/25\nSTART={round(t*25)}\nEND={round(f["chapters"][i+1][0]*25)if i+1<len(f["chapters"])else f["frames"]}\ntitle={title}\n'
  (d/'chapters.ffmeta').write_text(meta,'utf8');run([FF,'-v','error','-y','-i',d/'video.webm','-i',d/'chapters.ffmeta','-map','0:v','-map_metadata','1','-map_chapters','1','-c','copy',target])
  old=f.get('oldAlias',f.get('alias'));result={'scene':id,'expectedOldAlias':old,'oldAlias':old,'oldSrc':old,'oldSha256':f.get('oldSha256',f['sha256']),'file':target.relative_to(P).as_posix(),'sha256':sha(target),'bytes':target.stat().st_size,'frames':f['frames'],'fps':25,'width':1920,'height':1080,'seconds':f['frames']/25,'chapters':f['chapters'],'recordKeys':f['recordKeys'],'audioStreams':[],'derivativeSource':f.get('file',f.get('alias')),'derivativeSourceSha256':f['sha256']};result['newAlias']='media/editor/main-architecture-brand-'+id.replace('.','-').lower()+'-'+result['sha256'][:8]+'.webm';films.append(result);save(d/'delivery.json',result);print('BUILT',id,result['sha256'],flush=True)
 save(P/'release.json',{'scope':'Four brand-only architecture derivatives; no data/runtime mutations or publication','films':films,'published':False})
if __name__=='__main__':main()

