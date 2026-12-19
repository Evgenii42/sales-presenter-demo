"""Encode reviewable drafts without replacing any live presentation media."""
import hashlib,json,os,pathlib,re,subprocess,sys
from PIL import Image,ImageDraw,ImageStat
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/architecture-films-2026-12-19';SRC=ROOT/'content/meeting-2026-12-19/architecture-films'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();plan=json.loads((SRC/'story-plan.json').read_bytes());samples=[];rows=[]
for film in plan['films']:
 native=OUT/(film['id']+'-native.mp4');assert native.exists()
 for t in [2,7.5,10,15.5,18,23.8]:
  image=OUT/(film['id']+'-'+str(t)+'.png')
  if not image.exists():subprocess.run([ff,'-v','error','-ss',str(t),'-i',str(native),'-frames:v','1',str(image)],check=True)
  im=Image.open(image).convert('RGB');assert max(ImageStat.Stat(im).stddev)>15,'Reject blank native output';im.thumbnail((640,360));samples.append((film['id']+' @ '+str(t),im.copy()))
 dest=SRC/(film['id']+'-draft.webm')
 if not dest.exists():subprocess.run([ff,'-v','error','-i',str(native),'-an','-c:v','libvpx-vp9','-crf','24','-b:v','2400k','-pix_fmt','yuv420p','-r','25','-row-mt','1','-threads','8',str(dest)],check=True)
 run=subprocess.run([ff,'-hide_banner','-i',str(dest),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace');assert run.returncode==0 and 'Audio:'not in run.stderr
 (OUT/(film['id']+'-decode.txt')).write_text(run.stderr+'\n'+run.stdout,encoding='utf-8');assert [int(x)for x in re.findall(r'^frame=(\d+)',run.stdout,re.M)][-1]==600
 it=imageio_ffmpeg.read_frames(str(dest));meta=next(it);it.close();assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-24)<.05
 assert dest.stat().st_size<20*1024*1024
 rows.append({'id':film['id'],'path':dest.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'bytes':dest.stat().st_size,'size':[1920,1080],'frames':600,'fps':25,'seconds':24,'audio':False,'status':'draft-not-in-live-story'});print('Encoded',film['id'],flush=True)
sheet=Image.new('RGB',(1280,9*390),'white');d=ImageDraw.Draw(sheet)
for i,(title,im)in enumerate(samples):x=i%2*640;y=i//2*390;sheet.paste(im,(x,y));d.text((x+8,y+365),title,fill='black')
sheet.save(OUT/'contact.jpg');(OUT/'media.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
