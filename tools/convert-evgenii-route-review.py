"""Encode reviewed native exports to new WebM files; decode every frame."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys,uuid
from PIL import Image,ImageStat
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/evgenii-route-review-2026-12-19';SRC=ROOT/'content/meeting-2026-12-19/evgenii-routes'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();parser=argparse.ArgumentParser();parser.add_argument('kind',choices=['city','future']);args=parser.parse_args()
name,seconds,frames,at=('clean-city-native-r3',30,750,[0,3.8,4,8.8,9,14.8,15,18.8,19,22.8,23,29.96]) if args.kind=='city' else ('future-map-native-r5',18,450,[0,4.96,5.5,7,9,11,13,14,17.96])
source=OUT/(name+'.mp4');dest=SRC/(args.kind+('-review-final.webm' if args.kind=='city' else '-review.webm'));assert source.exists() and not dest.exists(),'Inspect or version the previous output'
for i,t in enumerate(at):
 path=OUT/(args.kind+'-final-native-'+str(t)+'.png')
 if not path.exists():subprocess.run([ff,'-v','error','-ss',str(t),'-i',str(source),'-frames:v','1',str(path)],check=True)
 assert max(ImageStat.Stat(Image.open(path).convert('RGB')).stddev)>(25 if args.kind=='city' else 10),'Blank/bypassed Fusion output'
subprocess.run([ff,'-hide_banner','-v','error','-i',str(source),'-an','-c:v','libvpx-vp9','-crf','23','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-row-mt','1','-threads','8','-metadata','title='+('From home to Moscow destinations' if args.kind=='city' else 'From Eco Bunino to the Moscow metro network'),'-metadata','comment=Sources and credits: https://evgenii42.github.io/sales-presenter-demo/content/meeting-2026-12-19/evgenii-routes/README.md',str(dest)],check=True)
r=subprocess.run([ff,'-hide_banner','-i',str(dest),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
(OUT/(args.kind+'-decode.txt')).write_text(r.stderr+'\n'+r.stdout,encoding='utf-8');assert r.returncode==0 and 'Audio:' not in r.stderr
counts=[int(v) for v in re.findall(r'^frame=(\d+)',r.stdout,re.M)];assert counts[-1]==frames
reader=imageio_ffmpeg.read_frames(str(dest));meta=next(reader);reader.close();assert meta['size']==(1536,746) and meta['fps']==25 and abs(meta['duration']-seconds)<.05
digest=hashlib.sha256(dest.read_bytes()).hexdigest();media='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'evgenii-route-review-2026-12-19:'+digest))+'.webm'
target=ROOT/media;assert not target.exists();target.write_bytes(dest.read_bytes());assert target.stat().st_size<20*1024*1024
for t in [0,seconds-0.04]:subprocess.run([ff,'-v','error','-ss',str(t),'-i',str(dest),'-frames:v','1',str(OUT/(args.kind+'-final-delivery-'+str(t)+'.png'))],check=True)
report={'source':source.relative_to(ROOT).as_posix(),'path':media,'delivery':dest.relative_to(ROOT).as_posix(),'sha256':digest,'bytes':target.stat().st_size,'frames':frames,'seconds':seconds,'fps':25,'size':[1536,746],'audio':False,'reviewedSamples':at}
(OUT/(args.kind+'-media.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report))
