import subprocess, json, os,sys, shutil
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
from PIL import Image
P=Path(__file__).resolve().parent;design=json.loads((P/'design.json').read_text('utf8'));timeline=json.loads((P/'sequencer-export.json').read_text('utf8'))
ff=shutil.which('ffmpeg') or str(next(Path(os.environ['TEMP']).glob('samolet-video-audit-deps/imageio_ffmpeg/binaries/*exe')))
@lru_cache(None)
def sprite(n):return Image.open(P/'art'/(n+'.png')).convert('RGBA')
def transform(keys,k):
 i=bisect_right([row[0] for row in keys],k)-1
 a=keys[max(0,i)];b=keys[min(len(keys)-1,i+1)]
 u=(k-a[0])/(b[0]-a[0]) if b[0]>a[0] else 0
 return [x+(y-x)*u for x,y in zip(a[1:],b[1:])]
def scene(shot,k):
 im=Image.new('RGBA',(1920,1080),(20,39,54,255))
 for layer in shot['layers']:
  n=layer['asset'];cx,cy,w,h=design['assets'][n];dx,dy,scale=transform(layer['keys'],k)
  if scale<.002:continue
  img=sprite(n)
  if abs(scale-1)>.0001:
   img=img.resize((max(1,round(w*scale)),max(1,round(h*scale))),Image.Resampling.BICUBIC)
  im.alpha_composite(img,(round(cx+dx-img.width/2),round(cy+dy-img.height/2)))
 return im.convert('RGB')
def run(f):
 shots=timeline[f];final=P/(f+'.webm');out=P/(f+'.rendering.webm')
 p=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','7','-row-mt','1','-threads','8','-b:v','2400k','-pix_fmt','yuv420p','-an',str(out)],stdin=subprocess.PIPE)
 previous=None
 for shot in shots:
  for k in range(shot['end']-shot['start']):
   frame=scene(shot,k)
   if previous is not None and k<9:
    # Short optical dissolve across the two registered compositions.
    frame=Image.blend(previous,frame,(k+1)/10)
   p.stdin.write(frame.tobytes())
  previous=frame
 p.stdin.close();assert p.wait()==0
 assert 0<out.stat().st_size<20*1024**2
 out.replace(final)
if __name__=='__main__':
 for f in sys.argv[1:] or timeline.keys():run(f)
