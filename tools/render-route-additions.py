"""Generate separate editable graphic layers for the three new Resolve timelines.

No input video is opened or modified. Native Resolve performs the final montage
and export; the transparent animation is a reproducible graphic source clip.
"""
import argparse, json, math, os, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-additions'
spec=json.loads((SRC/'storyboard.json').read_text(encoding='utf-8'))
W,H,FPS=spec['width'],spec['height'],spec['fps']
S=2
parser=argparse.ArgumentParser();parser.add_argument('--previews',action='store_true');parser.add_argument('--animation-only');parser.add_argument('--static-video',action='store_true');parser.add_argument('--static-only');args=parser.parse_args()
sys.path.insert(0,str(pathlib.Path(os.environ.get('TEMP','/tmp'))/'samolet-video-audit-deps'))
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()

def font(size,regular=False):
    return ImageFont.truetype(str(ROOT/spec['fontDirectory']/('CoFoSans-Regular.otf' if regular else 'CoFoSans-Medium.otf')),size*S)

def fresh():return Image.new('RGBA',(W*S,H*S),(0,0,0,0))
def down(im):return im.resize((W,H),Image.Resampling.LANCZOS)
def circle(d,xy,r,fill,outline=None,width=1):
    x,y=xy;d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill,outline,width*S)

def label_image(v):
    im=fresh();d=ImageDraw.Draw(im);x,y=v['at'];lines=v['text'];sizes=[25]+[21]*(len(lines)-1)
    widths=[d.textlength(t,font=font(z,i>0))/S for i,(t,z) in enumerate(zip(lines,sizes))]
    width=math.ceil(max(widths))+36;height=48 if len(lines)==1 else 20+31*len(lines)
    assert 20<=x and x+width<=W-20 and 20<=y and y+height<=H-44, (v,width,height)
    if v.get('leader'):
        ax,ay=v['anchor'];d.line([(ax*S,ay*S),((x+width/2)*S,(y+height)*S)],fill='#9BACBE',width=2*S)
    fill=v.get('color','#FFFFFF');fg='#FFFFFF' if 'color' in v else '#172E58'
    d.rounded_rectangle((x*S,y*S,(x+width)*S,(y+height)*S),radius=24*S,fill=fill)
    for i,(t,z) in enumerate(zip(lines,sizes)):
        d.text(((x+18)*S,(y+10+i*31)*S),t,font=font(z,i>0),fill=fg,stroke_width=0)
    if 'anchor' in v:
        circle(d,v['anchor'],12,'white','#172E58',2)
        circle(d,v['anchor'],5,fill if 'color' in v else '#172E58')
    return down(im),(x,y,width,height)

def partial(points,progress):
    lengths=[math.dist(a,b) for a,b in zip(points,points[1:])];remain=sum(lengths)*progress;out=[points[0]]
    for a,b,l in zip(points,points[1:],lengths):
        if remain>=l:out.append(b);remain-=l
        else:
            if l:out.append([a[0]+(b[0]-a[0])*remain/l,a[1]+(b[1]-a[1])*remain/l])
            break
    return out

def line(d,points,color,planned=False):
    if len(points)<2:return
    pts=[(x*S,y*S) for x,y in points]
    if not planned:
        d.line(pts,fill='#DCE7F4',width=23*S,joint='curve');d.line(pts,fill='white',width=15*S,joint='curve');d.line(pts,fill=color,width=9*S,joint='curve')
    else:
        total=sum(math.dist(a,b) for a,b in zip(points,points[1:]));at=0
        while at<total:
            a=partial(points,at/total)[-1];b=partial(points,min(at+13,total)/total)[-1]
            d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill='white',width=13*S)
            d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=color,width=8*S);at+=23

assets=[]
for clip in spec['clips']:
    folder=SRC/'layers'/clip['id'];folder.mkdir(parents=True,exist_ok=True)
    base=Image.new('RGBA',(W*S,H*S),'#F4F6FC');d=ImageDraw.Draw(base)
    for route in clip['routes']:
        d.line([(x*S,y*S) for x,y in route['points']],fill='#E0E7F0',width=4*S,joint='curve')
    # The source credit remains legible at the presentation's typical width.
    d.text((40*S,(H-36)*S),clip['credit'],font=font(18,True),fill='#5D6E85')
    down(base).save(folder/'background.png')
    layers=[]
    for i,v in enumerate(clip['labels']):
        im,box=label_image(v);name=f'label-{i:02}.png';im.save(folder/name)
        layers.append({'file':(folder/name).relative_to(ROOT).as_posix(),'start':round(v['start']*FPS),'end':round(clip['seconds']*FPS)-1,'bounds':box,'text':v['text'],'source':v['source']})
    # Resolve treats ordinary stills as its fixed default duration. Transparent
    # qtrle sources give each native layer an exact, reproducible frame count.
    if args.static_video:
        images=[(folder/'background.png',round(clip['seconds']*FPS))]+[(ROOT/v['file'],v['end']-v['start']+1) for v in layers]
        for path,frames in images:
            if args.static_only and folder.name+'/'+path.stem!=args.static_only:continue
            subprocess.run([FF,'-hide_banner','-v','error','-y','-loop','1','-framerate',str(FPS),'-i',str(path),'-frames:v',str(frames),'-an','-c:v','qtrle','-pix_fmt','argb',str(path.with_suffix('.mov'))],check=True)
    def animation(t):
        im=fresh();d=ImageDraw.Draw(im)
        for route in clip['routes']:
            u=max(0,min(1,(t-route['start'])/route['duration']));p=partial(route['points'],u)
            if u>0:
                line(d,p,route['color'],route.get('planned',False))
                if u<1:
                    circle(d,p[-1],14,'white');circle(d,p[-1],10,route['color']);circle(d,p[-1],4,'white')
        return down(im)
    final=down(base);final.alpha_composite(animation(clip['seconds']))
    for layer in layers:final.alpha_composite(Image.open(ROOT/layer['file']))
    final.convert('RGB').save(SRC/(clip['id']+'-final.png'))
    if not args.previews and (not args.animation_only or clip['id'] in args.animation_only.split(',')):
        movie=folder/'routes.mov'
        proc=subprocess.Popen([FF,'-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','qtrle','-pix_fmt','argb',str(movie)],stdin=subprocess.PIPE)
        for i in range(round(clip['seconds']*FPS)):proc.stdin.write(animation(i/FPS).tobytes())
        proc.stdin.close();assert proc.wait()==0
    assets.append({'id':clip['id'],'scene':clip['scene'],'frames':round(clip['seconds']*FPS),'background':(folder/'background.png').relative_to(ROOT).as_posix(),'animation':(folder/'routes.mov').relative_to(ROOT).as_posix(),'labels':layers})
(SRC/'layers.json').write_text(json.dumps({'width':W,'height':H,'fps':FPS,'clips':assets},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'clips':len(assets),'previews':args.previews,'frames':[c['frames'] for c in assets]}))
