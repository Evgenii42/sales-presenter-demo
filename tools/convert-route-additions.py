"""Convert only new native exports to VP9 and completely decode both versions."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys
parser=argparse.ArgumentParser();parser.add_argument('--variant',default='');args=parser.parse_args()
assert not args.variant or args.variant.isalnum()
suffix='-'+args.variant if args.variant else ''
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-additions'
OUT=ROOT/'outputs/route-video-production-2026-12-18'
sys.path.insert(0,str(pathlib.Path(os.environ.get('TEMP','/tmp'))/'samolet-video-audit-deps'))
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
def decode(path,expected,prefix):
    result=subprocess.run([FF,'-hide_banner','-i',str(path),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    (OUT/(prefix+'-decode.log')).write_text(result.stderr+'\n'+result.stdout,encoding='utf-8')
    assert result.returncode==0,result.stderr
    frames=[int(v) for v in re.findall(r'^frame=(\d+)',result.stdout,re.M)]
    assert frames and frames[-1]==expected,(path,frames[-1] if frames else None,expected)
    assert 'Audio:' not in result.stderr,path
    reader=imageio_ffmpeg.read_frames(str(path));meta=next(reader);reader.close()
    assert meta['size']==(1536,746) and meta['fps']==25,meta
    return {'frames':frames[-1],'seconds':meta['duration'],'size':meta['size'],'fps':meta['fps'],'audio':False,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
report=[]
for name,frames in [('04-general-routes'+suffix,1500),('02-future'+suffix,400)]:
    source=OUT/'resolve-renders'/(name+'.mp4');dest=SRC/(name+'.webm')
    assert source.exists() and not dest.exists(),'Never overwrite a delivery film; version it instead'
    native=decode(source,frames,name+'-native')
    subprocess.run([FF,'-hide_banner','-v','error','-i',str(source),'-an','-c:v','libvpx-vp9','-crf','20','-b:v','0','-pix_fmt','yuv420p','-r','25','-fps_mode','cfr','-threads','4',str(dest)],check=True)
    delivery=decode(dest,frames,name+'-webm')
    for t,shot_label in [(0,'first'),(frames/25-0.04,'final')]+([(12,'city'),(38,'stadiums'),(57,'other-interests')] if name.startswith('04') else [(3.5,'current'),(7.5,'construction')]):
        subprocess.run([FF,'-hide_banner','-v','error','-ss',str(t),'-i',str(dest),'-frames:v','1',str(OUT/(name+'-'+shot_label+'.png'))],check=True)
    (SRC/(name+'-final.png')).write_bytes((OUT/(name+'-final.png')).read_bytes())
    report.append({'name':name,'native':native,'delivery':delivery})
    (OUT/('video-decode'+suffix+'-checks.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'name':name,'frames':delivery['frames'],'bytes':delivery['bytes']}),flush=True)
