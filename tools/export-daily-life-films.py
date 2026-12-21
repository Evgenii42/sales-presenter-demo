"""Decode native frames, prepare contact sheets, optionally encode immutable WebM."""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys, uuid
from PIL import Image,ImageDraw,ImageStat
ROOT=pathlib.Path(__file__).resolve().parents[1];SRC=ROOT/'content/meeting-2026-12-19/infrastructure-courtyard';OUT=ROOT/'outputs/meeting-stage-five-six-2026-12-19/production';PHASE=ROOT/'outputs/meeting-stage-five-six-2026-12-19/phase-two'
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['samples','encode']);parser.add_argument('--identified-pet',action='store_true');args=parser.parse_args();plan=json.loads((SRC/('motion-plan-identified.json'if args.identified_pet else'motion-plan.json')).read_bytes());reports=[];samples=[]
if args.identified_pet:
 plan['films']=[f for f in plan['films']if f['id']=='pet']
 if args.mode=='encode':reports=[r for r in json.loads((PHASE/'media.json').read_bytes())if r['id']!='pet']
for film in plan['films']:
 ident=film['id'];tag=ident+('-identified'if args.identified_pet else'');source=OUT/(ident+('-native-identified.mp4'if args.identified_pet else'-native.mp4'));assert source.exists()
 times=[0]+[(s['start']+s['frames']//2)/25 for s in film['shots']]+[(film['frames']-1)/25]
 for at in times:
  path=OUT/(tag+'-native-'+str(at)+'.png')
  if not path.exists():subprocess.run([ff,'-v','error','-ss',str(at),'-i',str(source),'-frames:v','1',str(path)],check=True)
  im=Image.open(path).convert('RGB');assert max(ImageStat.Stat(im).stddev)>10,'Blank native render: '+ident
  im.thumbnail((640,311));samples.append((ident+' @ '+str(at),im.copy()))
 if args.mode=='encode':
  dest=SRC/(tag+'-final.webm');assert not dest.exists(),'Inspect existing delivery before repeating'
  subprocess.run([ff,'-hide_banner','-v','error','-i',str(source),'-an','-c:v','libvpx-vp9','-crf','20','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-row-mt','1','-threads','8','-metadata','title='+ident+' - Eco Bunino daily life','-metadata','comment=Source: content/meeting-2026-12-19/infrastructure-courtyard/README.md',str(dest)],check=True)
  r=subprocess.run([ff,'-hide_banner','-i',str(dest),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
  (OUT/(ident+'-decode.txt')).write_text(r.stderr+'\n'+r.stdout,encoding='utf-8');assert r.returncode==0 and 'Audio:'not in r.stderr
  counts=[int(x)for x in re.findall(r'^frame=(\d+)',r.stdout,re.M)];assert counts[-1]==film['frames']
  reader=imageio_ffmpeg.read_frames(str(dest));meta=next(reader);reader.close();assert meta['size']==(1920,932)and meta['fps']==25 and abs(meta['duration']-film['seconds'])<.05
  data=dest.read_bytes();sha=hashlib.sha256(data).hexdigest();media='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'daily-life-2026-12-19:'+sha))+'.webm';target=ROOT/media;assert not target.exists();target.write_bytes(data);assert len(data)<20*1024*1024
  reports.append(dict(id=ident,scene=film['scene'],source=source.relative_to(ROOT).as_posix(),delivery=dest.relative_to(ROOT).as_posix(),path=media,sha256=sha,bytes=len(data),seconds=film['seconds'],frames=film['frames'],fps=25,size=[1920,932],audio=False,nativeSamples=times))
sheet=Image.new('RGB',(1280,((len(samples)+1)//2)*340),'white');draw=ImageDraw.Draw(sheet)
for i,(label,im)in enumerate(samples):x=i%2*640;y=i//2*340;sheet.paste(im,(x,y));draw.text((x+10,y+314),label,fill='black')
sheet.save(OUT/('pet-identified-contact.jpg'if args.identified_pet else'native-contact.jpg'))
if args.mode=='encode':(PHASE/'media.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'sampledFrames':len(samples),'encodedFilms':len(reports),'report':str(PHASE/'media.json')}))
