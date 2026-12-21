"""Convert the new native export to WebM, decode all frames, inspect RGB range."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys
from PIL import Image,ImageChops,ImageStat
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3';OUT=ROOT/'outputs/route-film-v3-2026-12-18'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
parser=argparse.ArgumentParser();parser.add_argument('--final',action='store_true');args=parser.parse_args()
suffix='-final' if args.final else ''
FF=imageio_ffmpeg.get_ffmpeg_exe();native=OUT/('route-photos-v3-native'+suffix+'.mp4');dest=SRC/('route-photos-v3'+suffix+'.webm')
assert native.exists() and not dest.exists(),'Never overwrite the existing delivery'
def decode(path,name):
 r=subprocess.run([FF,'-hide_banner','-i',str(path),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
 (OUT/(name+'-decode.log')).write_text(r.stderr+'\n'+r.stdout,encoding='utf-8')
 assert r.returncode==0,r.stderr
 frames=[int(v) for v in re.findall(r'^frame=(\d+)',r.stdout,re.M)];assert frames[-1]==1100,frames[-1]
 assert 'Audio:' not in r.stderr
 reader=imageio_ffmpeg.read_frames(str(path));meta=next(reader);reader.close();assert meta['size']==(1536,746) and meta['fps']==25 and abs(meta['duration']-44)<.1,meta
 return dict(frames=frames[-1],seconds=meta['duration'],dimensions=meta['size'],fps=meta['fps'],audio=False,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
report={'native':decode(native,'native'+suffix)}
subprocess.run([FF,'-hide_banner','-v','error','-i',str(native),'-an','-c:v','libvpx-vp9','-crf','20','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-threads','4','-metadata','title=Routes from Eco Bunino - illustrated examples','-metadata','comment=CC BY-SA 4.0; photo credits: https://evgenii42.github.io/sales-presenter-demo/content/meeting-2026-12-16/route-film-v3/photo-credits.html',str(dest)],check=True)
report['webm']=decode(dest,'webm'+suffix)
for sec,name in [(0,'city'),(9,'stadiums'),(17,'airports'),(28,'stations-a'),(34,'stations-b'),(43.96,'personal')]:
 path=OUT/('actual-'+name+suffix+'.png');subprocess.run([FF,'-hide_banner','-v','error','-ss',str(sec),'-i',str(dest),'-frames:v','1',str(path)],check=True)
original=Image.open(SRC/'scene-sources/city.png').convert('RGB');actual=Image.open(OUT/('actual-city'+suffix+'.png')).convert('RGB')
coords=[(2,2),(750,145),(22,642),(1530,740)]
rangechecks=[]
for xy in coords:
 a=original.getpixel(xy);b=actual.getpixel(xy);diff=max(abs(x-y) for x,y in zip(a,b));assert diff<=5,(xy,a,b,diff)
 rangechecks.append(dict(xy=xy,source=a,delivery=b,maxChannelError=diff))
report['rangeChecks']=rangechecks
(OUT/('video-decode'+suffix+'-checks.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
