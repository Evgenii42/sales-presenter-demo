"""Decode native masters, inspect stills and encode immutable WebM deliveries."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys
from PIL import Image,ImageStat,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[1];parser=argparse.ArgumentParser();parser.add_argument('film',choices=['route','sport','work']);args=parser.parse_args()
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe();plans={'route':('route-motion-2026-12-18/route-life-native.mp4','route-motion-v4/route-life-30s.webm',750,[0,2,6,12,20,24,29.96]),'sport':('infrastructure-films-2026-12-18/sport-life-v2-native.mp4','infrastructure-video-sources/sport-life-v2.webm',575,[2,7,11,16,22.96]),'work':('infrastructure-films-2026-12-18/work-life-v2-native.mp4','infrastructure-video-sources/work-life-v3.webm',625,[2,5.5,9,13,18,24.96])}
src,dst,count,times=plans[args.film];src=ROOT/'outputs'/src;dst=ROOT/'content/meeting-2026-12-16'/dst;out=ROOT/'outputs/life-film-acceptance-2026-12-18';out.mkdir(exist_ok=True)
def decode(path,name):
 p=subprocess.run([FF,'-hide_banner','-i',str(path),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
 (out/(name+'-decode.txt')).write_text(p.stderr+'\n'+p.stdout,encoding='utf-8');frames=re.findall(r'^frame=(\d+)',p.stdout,re.M)
 assert p.returncode==0 and frames and int(frames[-1])==count and 'Audio:' not in p.stderr,p.stderr[-500:]
 rd=imageio_ffmpeg.read_frames(str(path));m=next(rd);rd.close();assert m['size']==(1536,746) and m['fps']==25 and abs(m['duration']-count/25)<.1
 return dict(src=path.relative_to(ROOT).as_posix(),frames=count,duration=m['duration'],dimensions=m['size'],fps=25,audio=False,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
report={'native':decode(src,args.film+'-native')};imgs=[]
for at in times:
 path=out/(args.film+'-'+str(at)+'.png');assert not path.exists()
 subprocess.run([FF,'-v','error','-ss',str(at),'-i',str(src),'-frames:v','1',str(path)],check=True)
 im=Image.open(path).convert('RGB');assert max(ImageStat.Stat(im).stddev)>25,'Blank or bypassed native render';imgs.append(im)
sheet=Image.new('RGB',(1536,((len(imgs)+1)//2)*395),'white');d=ImageDraw.Draw(sheet)
for i,im in enumerate(imgs):x=(i%2)*768;y=(i//2)*395;sheet.paste(im.resize((768,373)),(x,y));d.text((x+10,y+375),args.film+' '+str(times[i])+'s',fill='black')
sheet.save(out/(args.film+'-native-contact.jpg'))
assert not dst.exists(),'Version replacement, never overwrite a release'
cmd=[FF,'-hide_banner','-v','error','-i',str(src),'-an','-c:v','libvpx-vp9','-crf','21','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-threads','6','-metadata','title=Eco Bunino - '+args.film+' life story',str(dst)]
subprocess.run(cmd,check=True);report['webm']=decode(dst,args.film+'-webm');(out/(args.film+'-decode.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)
