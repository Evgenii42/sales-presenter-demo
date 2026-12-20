"""Decode immutable production packages and retain actual PTS and review frames."""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys
from PIL import Image, ImageDraw

sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg

def run(source, output, label):
    source=pathlib.Path(source);output=pathlib.Path(output);output.mkdir(parents=True,exist_ok=True)
    release=json.loads((source/'release.json').read_bytes())
    chapters=json.loads((source/'chapters.json').read_bytes());results=[]
    for sid,film in release['films'].items():
        path=source/film['sourceFile'];digest=hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest==film['sha256'], (sid,'hash')
        assert path.stat().st_size==film['bytes']<20*1024**2,(sid,'size')
        shots=chapters[sid]['shots'];assert shots[0]['frame']==0
        assert all(a['frame']+a['count']==b['frame'] for a,b in zip(shots,shots[1:])),(sid,'chapter gaps')
        assert shots[-1]['frame']+shots[-1]['count']==film['frames'],(sid,'end')
        frames=sorted(set([0,film['frames']-1]+[min(film['frames']-1,s['frame']+int(s['count']*.5))for s in shots]))
        dest=output/('frames-'+label+'-'+sid);dest.mkdir(exist_ok=True)
        select='+'.join('eq(n,%d)'%n for n in frames)
        command=[imageio_ffmpeg.get_ffmpeg_exe(),'-threads','2','-i',str(path),'-vf',f"showinfo,select='{select}',scale=480:270",'-fps_mode','passthrough','-q:v','3','-y',str(dest/'%02d.jpg')]
        process=subprocess.run(command,capture_output=True)
        log=process.stderr.decode('utf-8','replace');(dest/'decode.txt').write_text(log,encoding='utf-8')
        assert process.returncode==0,(sid,'decode',log[-1000:])
        pts=[(int(n),float(t))for n,t in re.findall(r'\bn:\s*(\d+).*?\bpts_time:([\d.]+)',log)]
        assert len(pts)==film['frames'],(sid,'frame count',len(pts),film['frames'])
        assert all(n==i and abs(t-i/25)<.001 for i,(n,t)in enumerate(pts)),(sid,'PTS')
        assert '1920x1080' in log and 'Audio:'not in log,(sid,'streams')
        images=sorted(dest.glob('*.jpg'));assert len(images)==len(frames)
        sheet=Image.new('RGB',(480*3,300*((len(images)+2)//3)),'#eef2f8');draw=ImageDraw.Draw(sheet)
        for i,image in enumerate(images):
            x=(i%3)*480;y=(i//3)*300;sheet.paste(Image.open(image),(x,y))
            draw.text((x+8,y+274),f'{sid}  {frames[i]/25:.2f}s  frame {frames[i]}',fill='#172844')
        sheet.save(output/(label+'-'+sid+'-contact.jpg'),quality=85)
        results.append({'scene':sid,'ok':True,'frames':len(pts),'fps':25,'sha256':digest,'bytes':film['bytes'],'sampledFrames':frames,'exactPts':True,'width':1920,'height':1080,'audio':False})
        print(sid,len(pts),'frames verified',flush=True)
        (output/(label+'-media-checks.json')).write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
    print('All',sum(r['frames']for r in results),'frames verified')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source');parser.add_argument('output');parser.add_argument('--label',required=True)
    args=parser.parse_args();run(args.source,args.output,args.label)
