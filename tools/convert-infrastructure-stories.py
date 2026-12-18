"""Full native/WebM decode and visual samples for each of the six separate stories."""
import concurrent.futures,hashlib,json,os,pathlib,re,subprocess,sys
from PIL import Image,ImageDraw,ImageStat
ROOT=pathlib.Path(__file__).resolve().parents[1];SRC=ROOT/'content/meeting-2026-12-16/infrastructure-stories';OUT=ROOT/'outputs/infrastructure-films-2026-12-18';CHECK=OUT/'six-film-decodes';CHECK.mkdir(exist_ok=True)
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe();plan=json.loads((SRC/'story-plan.json').read_text(encoding='utf-8'))
# Keep random access bounded to one second. A full decode alone did not catch
# Chromium MEDIA_ERR_DECODE when cold-seeking the original long-GOP E04.2.
# This exact flag combination passed real HTTP Range chapter/late-seek probes.
# Old WebM deliveries remain immutable; existing-target assertions below stay.
VP9_FLAGS=['-an','-c:v','libvpx-vp9','-crf','22','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-g','25','-keyint_min','25','-deadline','good','-cpu-used','4','-threads','4']
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def decode(path,name,frames):
 p=subprocess.run([FF,'-hide_banner','-i',str(path),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
 (CHECK/(name+'-decode.txt')).write_text(p.stderr+'\n'+p.stdout,encoding='utf-8');counts=re.findall(r'^frame=(\d+)',p.stdout,re.M)
 assert p.returncode==0 and counts and int(counts[-1])==frames and 'Audio:' not in p.stderr,p.stderr[-500:]
 rd=imageio_ffmpeg.read_frames(str(path));m=next(rd);rd.close();assert m['size']==(1536,746) and m['fps']==25 and abs(m['duration']-frames/25)<.08
 return dict(src=path.relative_to(ROOT).as_posix(),frames=frames,duration=m['duration'],dimensions=m['size'],fps=25,audio=False,bytes=path.stat().st_size,sha256=sha(path))
def film(f):
 source=OUT/(f['id']+'-story-native.mp4');target=SRC/f['id']/(f['id']+'.webm');reportPath=CHECK/(f['id']+'.json')
 assert not target.exists() and not reportPath.exists(),'Version replacements instead of overwriting finished media'
 report={'id':f['id'],'targetScene':f['targetScene'],'native':decode(source,f['id']+'-native',f['frames'])};at=0;times=[]
 for s in f['scenes']:times.append(at+s['seconds']/2);at+=s['seconds']
 times.append(f['durationSeconds']-.04);sheet=Image.new('RGB',(1536,3*395),'white');d=ImageDraw.Draw(sheet)
 for i,time in enumerate(times):
  path=CHECK/(f['id']+'-sample-'+str(i)+'.png');subprocess.run([FF,'-v','error','-ss',str(time),'-i',str(source),'-frames:v','1',str(path)],check=True)
  im=Image.open(path).convert('RGB');assert max(ImageStat.Stat(im).stddev)>25,'Blank/bypassed native source';x=i%2*768;y=i//2*395;sheet.paste(im.resize((768,373)),(x,y));d.text((x+10,y+375),f['id']+' '+str(time)+'s',fill='black')
 sheet.save(CHECK/(f['id']+'-contact.jpg'))
 command=[FF,'-hide_banner','-v','error','-i',str(source),*VP9_FLAGS,'-metadata','title=Eco Bunino - '+f['id'],str(target)]
 subprocess.run(command,check=True);report['encodeCommand']=command;report['browserAcceptanceRequired']='Cold seek through chapter boundaries and duration-1 to end; FFmpeg full decode is insufficient.'
 report['webm']=decode(target,f['id']+'-webm',f['frames']);reportPath.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True);return report
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:reports=list(pool.map(film,plan['films']))
(CHECK/'all-films.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf-8');print('All six native/WebM masters completely decoded',flush=True)
