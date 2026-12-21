"""CPU montage from frozen brand plan. No runtime, Git or source-master writes."""
import argparse,concurrent.futures,hashlib,json,os,shutil,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',type=Path,default=Path.cwd());ap.add_argument('--render',action='store_true');ap.add_argument('--qa',action='store_true');ap.add_argument('--scenes',nargs='*');a=ap.parse_args();R=a.repo
FF=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg');FP=os.environ.get('FFPROBE_BIN')or shutil.which('ffprobe')
if not(a.render or a.qa):print('Use --render and/or --qa. Tools resolved through FFMPEG_BIN / FFPROBE_BIN or PATH.');raise SystemExit
assert FF and FP
films=json.loads((P/'recipe.json').read_bytes())['films'];films=[f for f in films if not a.scenes or f['scene']in a.scenes]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd):
 p=subprocess.run([str(x)for x in cmd],capture_output=True)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace')[-3500:])
 return p.stdout
def build(f):
 out=P/f['scene'];out.mkdir(exist_ok=True);source=R/f['source'];
 if not source.exists():
  candidates=list((R/'media/editor').glob('*'+f['sourceSha256'][:8]+'*.webm'));source=next((x for x in candidates if sha(x)==f['sourceSha256']),source)
 assert sha(source)==f['sourceSha256'];dest=out/(f['scene'].lower().replace('.','-')+'-brand-r03.webm')
 if(out/'delivery.json').exists():return json.loads((out/'delivery.json').read_bytes())
 args=[FF,'-v','error','-y','-threads','1','-filter_complex_threads','1','-i',source];vf=[];concat=[];inputno=1
 for i,row in enumerate(f['brandRows']):
  n=row['endFrame']-row['startFrame']
  if row['mode']=='still':args+=['-loop','1','-framerate','25','-i',P/row['still']];stream=f'[{inputno}:v]trim=end_frame={n},setpts=PTS-STARTPTS';inputno+=1
  else:stream=f'[0:v]trim=start_frame={row["startFrame"]}:end_frame={row["endFrame"]},setpts=PTS-STARTPTS'
  stream+=',setsar=1,format=yuv420p'
  if row.get('overlay'):
   args+=['-loop','1','-framerate','25','-i',P/row['overlay']];vf.append(stream+f'[base{i}]');vf.append(f'[base{i}][{inputno}:v]overlay=0:0:shortest=1[v{i}]');inputno+=1
  else:vf.append(stream+f'[v{i}]')
  concat.append(f'[v{i}]')
 vf.append(''.join(concat)+f'concat=n={len(concat)}:v=1:a=0[v]');raw=out/'encoded.webm'
 run(args+['-filter_complex',';'.join(vf),'-map','[v]','-an','-frames:v',f['frames'],'-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-threads','2','-row-mt','1','-crf','23','-b:v','0','-pix_fmt','yuv420p','-r','25','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',raw])
 meta=';FFMETADATA1\n'
 for i,(t,title)in enumerate(f['chapters']):meta+=f'[CHAPTER]\nTIMEBASE=1/25\nSTART={round(t*25)}\nEND={round(f["chapters"][i+1][0]*25)if i+1<len(f["chapters"])else f["frames"]}\ntitle='+title.replace('=','\\=').replace(';','\\;')+'\n'
 (out/'chapters.ffmeta').write_text(meta,'utf8');run([FF,'-v','error','-y','-i',raw,'-i',out/'chapters.ffmeta','-map','0:v','-map_metadata','1','-map_chapters','1','-c','copy',dest])
 md5=run([FF,'-v','error','-threads','1','-i',dest,'-map','0:v','-f','framemd5','-threads','1','-']).decode();frames=sum(1 for l in md5.splitlines()if l and not l.startswith('#'));assert frames==f['frames']
 probe=json.loads(run([FP,'-v','error','-show_streams','-show_chapters','-of','json',dest]));assert len(probe['chapters'])==len(f['chapters']);assert all(round(float(c['start_time'])*25)==round(f['chapters'][i][0]*25)for i,c in enumerate(probe['chapters']))
 d={k:v for k,v in f.items()if k not in['brandRows','file','sha256','bytes']};d.update(file=dest.relative_to(P).as_posix(),sha256=sha(dest),bytes=dest.stat().st_size,fps=25,width=1920,height=1080,fullDecodedFrames=frames,brandProjection=f['scene']+'/projection.json',brandChanges='Only isolated composer layers / clean-photo compositions; native geographical and factual content remains semantically colored. No gradient, blurfill, caps kicker or blue footer accent in new stills.',chapters=f['chapters'])
 (out/'delivery.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8');print('DONE',f['scene'],frames,flush=True);return d
def qa(f):
 out=P/f['scene'];d=json.loads((out/'delivery.json').read_bytes());source=P/d['file'];samples=[]
 for i,(t,title)in enumerate(f['chapters']):
  st=round(t*25);en=round(f['chapters'][i+1][0]*25)if i+1<len(f['chapters'])else f['frames']
  for tag,n in [('head',st),('head+3',min(st+3,en-1)),('mid',(st+en)//2),('tail-6',max(st,en-6)),('tail-2',max(st,en-2))]:samples.append({'chapter':i,'tag':tag,'frame':n,'title':title})
 frames=sorted(set(x['frame']for x in samples));expr='+'.join(f'eq(n,{x})'for x in frames);folder=out/'qa';folder.mkdir(exist_ok=True)
 run([FF,'-v','error','-y','-threads','1','-i',source,'-vf',f"select='{expr}',scale=480:270",'-fps_mode','vfr','-threads','1',folder/'%03d.jpg']);lookup={n:folder/f'{j+1:03}.jpg'for j,n in enumerate(frames)}
 for page,offset in enumerate(range(0,len(samples),24)):
  board=Image.new('RGB',(1920,1800),'#F4F6FC');draw=ImageDraw.Draw(board)
  for j,s in enumerate(samples[offset:offset+24]):
   x=j%4*480;y=j//4*300;board.paste(Image.open(lookup[s['frame']]),(x,y));draw.text((x+4,y+274),f'{s["chapter"]} {s["tag"]} {s["frame"]/25:g}s',font=ImageFont.truetype(str(R/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Regular.otf'),18),fill='black')
  board.save(out/f'boundary-{page}.jpg',quality=92)
 mids=[s for s in samples if s['tag']=='mid'];board=Image.new('RGB',(1920,300*((len(mids)+3)//4)),'white');draw=ImageDraw.Draw(board)
 for j,s in enumerate(mids):x=j%4*480;y=j//4*300;board.paste(Image.open(lookup[s['frame']]),(x,y));draw.text((x+4,y+274),f'{s["chapter"]} {s["frame"]/25:g}s',font=ImageFont.truetype(str(R/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Regular.otf'),18),fill='black')
 board.save(out/'contact.jpg',quality=94);(out/'evidence.json').write_text(json.dumps({'sha256':d['sha256'],'fullDecodedFrames':d['fullDecodedFrames'],'samples':samples,'note':'Actual decoded heads, inner boundaries, midpoints and tails; visual assessment separate.'},ensure_ascii=False,indent=2),'utf8');print('QA',f['scene'],len(samples),flush=True)
if a.render:
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:results=list(pool.map(build,films))
 allresults=[json.loads(p.read_bytes())for p in P.glob('*/delivery.json')];(P/'release.json').write_text(json.dumps({'scope':'23 ordinary main-only brand r03 films; source masters frozen','films':allresults},ensure_ascii=False,indent=2),'utf8')
if a.qa:
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(qa,films))
