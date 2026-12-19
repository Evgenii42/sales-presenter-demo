"""A new 30-second review cut; never overwrites the accepted 36-second source."""
import hashlib,json,os,pathlib,re,subprocess,sys,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/first-seven-sales-review-2026-12-19'
SRC=ROOT/'content/meeting-2026-12-19/sales-story-review'
SRC.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
source=ROOT/'outputs/maria-courtyard-film-rebuild-2026-12-19/family-native.mp4'
assert source.exists(),'Use the native render rather than recompressing the WebM'
cuts=[(0,6,5),(6,14,7),(14,20,5),(20,26,5),(26,32,4),(32,36,4)]
plan=json.loads((ROOT/'content/meeting-2026-12-19/maria-courtyard-rebuild/motion-plan.json').read_bytes())['films'][0]
assert plan['id']=='family'
pieces=[];shots=[];cursor=0
for i,((start,end,duration),shot) in enumerate(zip(cuts,plan['shots'])):
 assert shot['start']/25==start
 pieces.append(f'[0:v]trim=start={start}:end={end},setpts=(PTS-STARTPTS)*{duration}/{end-start},fps=25,trim=end_frame={duration*25},setpts=PTS-STARTPTS[v{i}]')
 shots.append(dict(id=shot['id'],sourceStart=start,sourceEnd=end,start=cursor,seconds=duration,title=shot['title'],retained='Entire registered photo/annotation/header composition'))
 cursor+=duration
pieces.append(''.join(f'[v{i}]' for i in range(6))+'concat=n=6:v=1:a=0[out]')
delivery=SRC/'family-30.webm'
if not delivery.exists():
 subprocess.run([ff,'-v','error','-i',str(source),'-filter_complex',';'.join(pieces),'-map','[out]','-an','-c:v','libvpx-vp9','-crf','22','-b:v','2800k','-pix_fmt','yuv420p','-row-mt','1','-threads','6',str(delivery)],check=True)
r=subprocess.run([ff,'-v','error','-i',str(delivery),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True)
assert r.returncode==0,r.stderr
counts=re.findall(r'^frame=(\d+)',r.stdout,re.M);assert int(counts[-1])==750
it=imageio_ffmpeg.read_frames(str(delivery));meta=next(it);it.close()
assert meta['size']==(1920,1080) and meta['fps']==25 and abs(meta['duration']-30)<.05
data=delivery.read_bytes();sha=hashlib.sha256(data).hexdigest();assert len(data)<20*1024*1024
media='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'courtyard-family-30:'+sha))+'.webm'
target=ROOT/media
if target.exists():assert target.read_bytes()==data
else:target.write_bytes(data)
record=dict(id='family-30',scene='S61.1',path=media,delivery=delivery.relative_to(ROOT).as_posix(),source=source.relative_to(ROOT).as_posix(),sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),sha256=sha,seconds=30,frames=750,size=[1920,1080],fps=25,bytes=len(data),chapters=[[s['start'],s['title']]for s in shots],shots=shots,oldPath='media/editor/9c7bda52-64bc-5691-a762-11507a4f5ad9.webm',preserved='All six scenes and all original arrows/captions; original source and film untouched')
(SRC/'family-30-edl.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'family-30-decode.txt').write_text(r.stdout+r.stderr,encoding='utf-8')
print(json.dumps({k:record[k]for k in ['path','seconds','frames','bytes','sha256']}),flush=True)
