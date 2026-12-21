"""python render.py story.json or python render.py map.json"""
import json,sys,math,subprocess
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import imageio_ffmpeg
base=Path(sys.argv[1]).resolve().parent
cfg=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
route=cfg["type"]=="map"
W,H,fps=(1536,746,25) if route else (1280,720,30)
ff=imageio_ffmpeg.get_ffmpeg_exe()
blue="#007BFC"
def ease(u):
 return 1-(1-max(0,min(1,u)))**4
def font(n):
 return ImageFont.truetype(str(Path(__file__).parent/"fonts/CoFoSans-Medium.otf"),n)
def tag(im,x,y,s,c=blue,n=32,h=62,pad=22):
 f=font(n);w=round(f.getlength(s))+2*pad
 if x<0 or x+w>W or "\n" in s:raise ValueError("Shorten or move label: "+s)
 m=Image.new("L",(w*4,h*4))
 ImageDraw.Draw(m).rounded_rectangle((0,0,w*4-1,h*4-1),h*2,255)
 im.paste(c,(x,y,x+w,y+h),m.resize((w,h),Image.Resampling.LANCZOS))
 ImageDraw.Draw(im).text((x+pad,y+h//2-1),s,font=f,anchor="lm",fill="white")
def still(p):
 return ImageOps.fit(ImageOps.exif_transpose(Image.open(base/p)).convert("RGB"),(W,H),Image.Resampling.LANCZOS)
def story():
 prev=None
 for scene in cfg["scenes"]:
  count=round(fps*scene["seconds"]);src=scene["file"]
  movie=Path(src).suffix.lower() in [".mp4",".webm",".mov",".mkv"]
  if movie:
   dec=subprocess.Popen([ff,"-v","error","-ss",str(scene.get("in",0)),"-i",str(base/src),"-vf",f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}","-frames:v",str(count),"-pix_fmt","rgb24","-f","rawvideo","-"],stdout=subprocess.PIPE)
  else:photo=still(src)
  for i in range(count):
   frame=Image.frombytes("RGB",(W,H),dec.stdout.read(W*H*3)) if movie else photo.copy()
   im=Image.blend(prev,frame,ease(i/10)) if prev is not None and i<10 else frame.copy()
   a=ease((i/fps-scene.get("delay",.12))/.45)*ease((count-i)/fps/.33)
   if a and scene.get("label"):tag(im,42,round(744-133*a),scene["label"])
   yield im
  prev=frame
  if movie and dec.wait():raise RuntimeError(src)
def paths():
 bg=still(cfg["file"])
 for i in range(round(fps*cfg["seconds"])):
  im=bg.copy();d=ImageDraw.Draw(im,"RGBA")
  for line in cfg["routes"]:
   t=i/fps-line["start"]
   if t<0:continue
   p=line["points"];c=line["color"];lens=[math.dist(a,b) for a,b in zip(p,p[1:])]
   total=sum(lens)
   def point(q):
    for (x,y),(u,v),z in zip(p,p[1:],lens):
     if z and q<=z:return (x+(u-x)*q/z,y+(v-y)*q/z)
     q-=z
    return tuple(p[-1])
   end=total*min(1,t/line["duration"])
   if line.get("planned"):
    for j in range(0,int(end),23):
     for w,col in [(13,"white"),(8,c)]:d.line([point(j),point(min(end,j+13))],col,w)
   else:
    pts=[point(q) for q in range(0,int(end),2)]+[point(end)]
    for w,col in [(23,c+"38"),(15,"white"),(9,c)]:d.line(pts,col,w,joint="curve")
   for x,y in [p[0],point(end)]:
    for r,col in [(14,"white"),(10,c),(4,"white")]:d.ellipse((x-r,y-r,x+r,y+r),col)
   tag(im,*line["at"],line["label"],c,25,48,18)
  d.text((1520,727),cfg["credit"],font=font(18),anchor="rm",fill="#172E58",stroke_width=2,stroke_fill="white")
  yield im
out=base/cfg["output"]
if out.exists() or out.with_suffix(".png").exists():raise FileExistsError(out)
enc=imageio_ffmpeg.write_frames(str(out),(W,H),fps=fps,codec="libvpx-vp9",macro_block_size=1,quality=None,pix_fmt_out="yuv420p",output_params=["-crf","20","-b:v","0","-deadline","realtime","-speed","6","-threads","5","-row-mt","1"])
enc.send(None)
try:
 for frame in (paths() if route else story()):enc.send(frame.tobytes())
finally:enc.close()
frame.save(out.with_suffix(".png"))
