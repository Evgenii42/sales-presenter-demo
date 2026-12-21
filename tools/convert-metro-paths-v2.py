"""Encode a new reviewed native export, verify every decoded frame, retain evidence."""
import pathlib,os,sys,subprocess,re,json,hashlib,uuid
from PIL import Image,ImageStat,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/metro-paths-v2-2026-12-19';SRC=ROOT/'content/meeting-2026-12-19/evgenii-routes/metro-paths-v2'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();source=OUT/'metro-final-native.mp4';dest=SRC/'metro-final.webm'
assert source.exists() and not dest.exists(),'Version the output before another encode'
times=[0,3,7,10.5,11,12.3,14,15,16.5,18.3,19.5,21.96]
for t in times:
 path=OUT/f'delivery-frame-{t}.png';subprocess.run([ff,'-v','error','-ss',str(t),'-i',str(source),'-frames:v','1',str(path)],check=True)
 assert max(ImageStat.Stat(Image.open(path).convert('RGB')).stddev)>10,'Reject blank Fusion render'
subprocess.run([ff,'-v','error','-i',str(source),'-an','-c:v','libvpx-vp9','-crf','18','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-row-mt','1','-threads','8','-metadata','comment=Geographic interchange examples; credits in content/meeting-2026-12-19/evgenii-routes/README.md',str(dest)],check=True)
r=subprocess.run([ff,'-hide_banner','-i',str(dest),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
(OUT/'decode.txt').write_text(r.stderr+'\n'+r.stdout,encoding='utf-8');assert r.returncode==0 and 'Audio:'not in r.stderr
counts=[int(v)for v in re.findall(r'^frame=(\d+)',r.stdout,re.M)];assert counts[-1]==550
reader=imageio_ffmpeg.read_frames(str(dest));meta=next(reader);reader.close();assert meta['size']==(1920,932) and meta['fps']==25 and abs(meta['duration']-22)<.05
digest=hashlib.sha256(dest.read_bytes()).hexdigest();media='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'metro-paths-v2:'+digest))+'.webm';target=ROOT/media;assert not target.exists();target.write_bytes(dest.read_bytes());assert target.stat().st_size<20*1024*1024
sheet=Image.new('RGB',(960,6*253),'white');draw=ImageDraw.Draw(sheet)
for i,t in enumerate(times):
 im=Image.open(OUT/f'delivery-frame-{t}.png').convert('RGB');im.thumbnail((480,233));x=i%2*480;y=i//2*253;sheet.paste(im,(x,y));draw.text((x+5,y+234),str(t),fill='black')
sheet.save(OUT/'delivery-contact.jpg')
report=dict(source=source.relative_to(ROOT).as_posix(),path=media,delivery=dest.relative_to(ROOT).as_posix(),sha256=digest,bytes=target.stat().st_size,seconds=22,frames=550,fps=25,size=[1920,932],audio=False,reviewedSamples=times)
(OUT/'media.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report))
