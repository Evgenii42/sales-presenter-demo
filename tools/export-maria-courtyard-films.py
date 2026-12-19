"""Inspect native montage frames, then encode immutable browser deliveries."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys,uuid
from PIL import Image,ImageDraw,ImageStat
ROOT=pathlib.Path(__file__).resolve().parents[1];SRC=ROOT/'content/meeting-2026-12-19/maria-courtyard-rebuild';OUT=ROOT/'outputs/maria-courtyard-film-rebuild-2026-12-19'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();p=argparse.ArgumentParser();p.add_argument('mode',choices=['samples','encode']);args=p.parse_args();plan=json.loads((SRC/'story-plan.json').read_bytes());rows=[];samples=[]
for film in plan['films']:
 source=OUT/(film['id']+'-native.mp4');assert source.exists(),source
 times=sorted({0,(film['frames']-1)/25,*[(s['start']+min(s['frames']-1,50))/25 for s in film['shots']],*[(s['start']+s['frames']-12)/25 for s in film['shots']]})
 for at in times:
  path=OUT/(film['id']+'-native-'+str(at)+'.png')
  if not path.exists():subprocess.run([ff,'-v','error','-ss',str(at),'-i',str(source),'-frames:v','1',str(path)],check=True)
  im=Image.open(path).convert('RGB');assert max(ImageStat.Stat(im).stddev)>15,'Blank native film';im.thumbnail((640,360));samples.append((film['id']+' @ '+str(at),im.copy()))
 if args.mode=='encode':
  delivery=SRC/(film['id']+'-final.webm')
  if not delivery.exists():subprocess.run([ff,'-hide_banner','-v','error','-i',str(source),'-an','-c:v','libvpx-vp9','-crf','22','-b:v','2800k','-maxrate','4000k','-bufsize','5600k','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-row-mt','1','-threads','8','-metadata','title=Eco Bunino - '+film['id'],'-metadata','comment=Maria authored courtyard source; native Resolve montage',str(delivery)],check=True)
  r=subprocess.run([ff,'-hide_banner','-i',str(delivery),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(film['id']+'-decode.txt')).write_text(r.stderr+'\n'+r.stdout,encoding='utf-8');assert r.returncode==0 and 'Audio:'not in r.stderr
  counts=[int(x)for x in re.findall(r'^frame=(\d+)',r.stdout,re.M)];assert counts[-1]==film['frames']
  it=imageio_ffmpeg.read_frames(str(delivery));meta=next(it);it.close();assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-film['seconds'])<.05
  data=delivery.read_bytes();assert len(data)<20*1024*1024,'Editor media cap';sha=hashlib.sha256(data).hexdigest();media='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'maria-courtyard-detail:'+sha))+'.webm';target=ROOT/media
  if target.exists():assert target.read_bytes()==data
  else:target.write_bytes(data)
  rows.append(dict(id=film['id'],scene=film['scene'],path=media,sha256=sha,bytes=len(data),seconds=film['seconds'],frames=film['frames'],size=[1920,1080],fps=25,audio=False,source=source.relative_to(ROOT).as_posix(),delivery=delivery.relative_to(ROOT).as_posix(),samples=times));print('Encoded',film['id'],len(data),flush=True)
sheet=Image.new('RGB',(1280,((len(samples)+1)//2)*390),'white');d=ImageDraw.Draw(sheet)
for i,(label,im)in enumerate(samples):x=i%2*640;y=i//2*390;sheet.paste(im,(x,y));d.text((x+10,y+365),label,fill='black')
sheet.save(OUT/'native-contact.jpg')
if args.mode=='encode':(OUT/'media.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print('Inspected',len(samples),'native frames')
