"""Actual FFmpeg acceptance: real Git clip, CFR conversion, still framing, audio and negative guards."""
import array, importlib.util, json, math, pathlib, sys, uuid
from PIL import Image,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('portable_video',ROOT/'tools/video_ffmpeg.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
OUT=ROOT/'outputs/laptop-handoff-2026-12-21';WORK=ROOT/'outputs/local-video'/('acceptance-'+uuid.uuid4().hex[:8]);WORK.mkdir(parents=True)
rows=[]
def check(name,ok):rows.append({'name':name,'ok':bool(ok)});assert ok,name
def relative(path):return path.relative_to(ROOT).as_posix()
tone=WORK/'tone.webm'
v.run([v.binary('ffmpeg'),'-v','error','-n','-f','lavfi','-i','color=c=green:s=320x180:r=30:d=0.333333333',
    '-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=0.333333333','-t','0.333333333',
    '-c:v','libvpx-vp9','-lossless','1','-deadline','realtime','-threads','1','-c:a','libopus',tone])
still=WORK/'corners.png';im=Image.new('RGB',(360,240),'white');d=ImageDraw.Draw(im);d.rectangle((0,0,20,20),fill='red');d.rectangle((339,0,359,20),fill='blue');im.save(still)
spec={'schemaVersion':1,'fps':25,'size':[1920,1080],'audio':'preserve','clips':[
    {'source':relative(tone),'sha256':v.sha(tone),'inFrame':0,'outFrame':10,'title':'Звук; #1 = проверка'},
    {'source':relative(still),'sha256':v.sha(still),'frames':10,'title':'Кадр целиком'}]}
timeline=WORK/'timeline.json';v.save(timeline,spec);output=WORK/'mixed.webm';v.render(timeline,output)
delivery=json.loads((WORK/'mixed-source/delivery.json').read_bytes());info=v.probe(output,True)
check('30fps source is converted to exact25fps frame intervals',delivery['frames']==18 and delivery['edl'][0]['endFrame']==8)
check('Both encoded chapter names and frame-derived times survive',len(info['chapters'])==2 and info['chapters'][0]['tags']['title']=='Звук; #1 = проверка' and abs(float(info['chapters'][1]['start_time'])-.32)<.001)
pcm=v.run([v.binary('ffmpeg'),'-v','error','-i',output,'-map','0:a','-ac','1','-ar','48000','-f','s16le','-'])
a=array.array('h');a.frombytes(pcm)
if sys.byteorder!='little':a.byteswap()
rms=lambda values:math.sqrt(sum(x*x for x in values)/len(values))
check('Existing audible source is retained',rms(a[1000:12000])>500)
check('Still receives silence rather than repeated source audio',rms(a[22000:30000])<100)
frame=WORK/'still-decoded.png';v.run([v.binary('ffmpeg'),'-v','error','-n','-ss','0.48','-i',output,'-frames:v','1',frame]);image=Image.open(frame).convert('RGB')
check('White contain border replaces cropping',min(image.getpixel((20,20)))>240)
check('Both extreme source corners remain visible',image.getpixel((160,10))[0]>200 and image.getpixel((1710,10))[2]>200)
def negative(name,data,destination,expected):
    path=WORK/(name+'.json');v.save(path,data)
    try:v.render(path,destination)
    except ValueError as error:check(name,expected in str(error));return
    raise AssertionError('Guard did not reject '+name)
negative('overwrite-existing',spec,output,'exists')
negative('outside-outputs',spec,ROOT/'not-an-output.webm','under repository outputs')
bad=json.loads(json.dumps(spec));bad['clips'][0]['sha256']='0'*64
negative('modified-input',bad,WORK/'bad-hash.webm','hash mismatch')
bad=json.loads(json.dumps(spec));bad['audio']='silent'
negative('unrequested-audio-loss',bad,WORK/'bad-audio.webm','contain audio')
bad=json.loads(json.dumps(spec));bad['clips'][0]['source']='../outside.webm'
negative('outside-source',bad,WORK/'bad-source.webm','repository-relative')
OUT.mkdir(exist_ok=True,parents=True);v.save(OUT/'portable-video-checks.json',{'passed':True,'checks':rows,'fixtureDirectory':relative(WORK),
    'delivery':delivery,'limits':'Technical montage validation; no client/artistic approval or publication is implied.'})
print('Portable FFmpeg checks:',len(rows))
