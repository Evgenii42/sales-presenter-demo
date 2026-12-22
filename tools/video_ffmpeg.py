"""Portable CPU montage of repository videos/stills. No Resolve, host paths or model services.

python tools/video_ffmpeg.py doctor
python tools/video_ffmpeg.py render docs/handoff/ffmpeg/example.timeline.json --output outputs/local-video/example.webm
"""
import argparse, fractions, hashlib, json, os, pathlib, shutil, subprocess, sys

ROOT=pathlib.Path(__file__).resolve().parents[1]
FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Regular.otf'

def binary(name):
    value=os.environ.get(name.upper()+'_BIN') or shutil.which(name)
    if not value and name=='ffprobe' and os.environ.get('FFMPEG_BIN'):
        candidate=pathlib.Path(os.environ['FFMPEG_BIN']).with_name('ffprobe.exe' if os.name=='nt' else 'ffprobe')
        if candidate.is_file():value=str(candidate)
    if not value:raise ValueError(f'Install {name} and add it to PATH, or set {name.upper()}_BIN')
    return str(value)

def run(args):
    result=subprocess.run([str(x) for x in args],capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode('utf-8','replace')[-6000:])
    return result.stdout

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf-8')

def source_path(value):
    if not isinstance(value,str) or not value or pathlib.PurePosixPath(value).is_absolute() or '..' in pathlib.PurePosixPath(value).parts or '\\' in value or ':' in value:
        raise ValueError('Sources must be repository-relative paths without ..: '+str(value))
    path=(ROOT/value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():raise ValueError('Missing repository input: '+value)
    return path

def probe(path,count=False):
    args=[binary('ffprobe'),'-v','error']
    if count:args+=['-count_frames']
    return json.loads(run(args+['-show_streams','-show_format','-show_chapters','-of','json',path]))

def doctor(catalog=None):
    from PIL import __version__ as pillow_version
    checks={'python':sys.version.split()[0],'pillow':pillow_version,'fontPresent':FONT.is_file()}
    for name in ['ffmpeg','ffprobe']:checks[name]=run([binary(name),'-version']).decode('utf-8','replace').splitlines()[0]
    encoders=run([binary('ffmpeg'),'-hide_banner','-encoders']).decode('utf-8','replace')
    checks['vp9Encoder']='libvpx-vp9' in encoders;checks['opusEncoder']='libopus' in encoders
    if catalog:
        doc=json.loads(pathlib.Path(catalog).read_bytes());rows=[]
        for item in doc['assets']:
            path=source_path(item['path']);rows.append({'path':item['path'],'ok':git_blob(path)==item['gitBlob']})
        checks['repositoryInputs']=rows
    checks['passed']=checks['fontPresent'] and checks['vp9Encoder'] and checks['opusEncoder'] and all(x['ok'] for x in checks.get('repositoryInputs',[]))
    print(json.dumps(checks,ensure_ascii=False,indent=2));return checks['passed']

def git_blob(path):
    data=path.read_bytes();return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def metadata_value(value):
    value=str(value)
    if '\n' in value or '\r' in value:raise ValueError('Chapter titles must be one line')
    return ''.join('\\'+c if c in '\\=;#' else c for c in value)

def render(timeline,output,threads=2):
    from PIL import Image,ImageDraw,ImageFont,ImageOps
    spec=json.loads(pathlib.Path(timeline).read_bytes())
    if spec.get('schemaVersion')!=1:raise ValueError('Expected timeline schemaVersion 1')
    if spec.get('audio') not in ['preserve','silent']:raise ValueError('Explicit audio policy required: preserve or silent')
    fps=spec.get('fps',25)
    if fps!=25:raise ValueError('Delivery timeline v1 uses 25 fps')
    if spec.get('size',[1920,1080])!=[1920,1080]:raise ValueError('Delivery size must be 1920x1080')
    clips=spec.get('clips',[])
    if not isinstance(clips,list) or not 1<=len(clips)<=100:raise ValueError('Timeline must have 1–100 clips')
    output=pathlib.Path(output).resolve()
    if not output.is_relative_to(ROOT/'outputs') or output.suffix.lower()!='.webm':raise ValueError('Write a new WebM under repository outputs/')
    folder=output.parent/(output.stem+'-source')
    if output.exists() or folder.exists():raise ValueError('Output/source folder exists; choose a new version instead of overwriting')
    planned=[];cursor=0;has_audio=False
    for clip in clips:
        path=source_path(clip['source'])
        if clip.get('sha256') and sha(path)!=clip['sha256']:raise ValueError('Source hash mismatch: '+clip['source'])
        if clip.get('gitBlob') and git_blob(path)!=clip['gitBlob']:raise ValueError('Source Git blob mismatch: '+clip['source'])
        info=probe(path);video=next(s for s in info['streams'] if s['codec_type']=='video')
        audio=any(s['codec_type']=='audio' for s in info['streams'])
        still=path.suffix.lower() in ['.png','.jpg','.jpeg','.webp','.avif']
        if still:
            frames=clip.get('frames');start=0;end=frames;rate=fractions.Fraction(25)
            if not isinstance(frames,int) or isinstance(frames,bool) or frames<=0:raise ValueError('Still frames must be a positive integer')
        else:
            start,end=clip.get('inFrame'),clip.get('outFrame')
            if not all(isinstance(v,int) and not isinstance(v,bool) for v in [start,end]) or not 0<=start<end:raise ValueError('Video requires valid inFrame/outFrame')
            rate=fractions.Fraction(video.get('avg_frame_rate') or video['r_frame_rate'])
            if rate<=0:raise ValueError('Unknown source frame rate')
            duration=float(video.get('duration') or info['format']['duration'])
            if end>round(duration*float(rate))+1:raise ValueError('Requested interval exceeds source duration')
            frames=round(fractions.Fraction(end-start)*fps/rate)
            if frames<1:raise ValueError('Clip shorter than one output frame')
        planned.append({'source':clip['source'],'sha256':sha(path),'gitBlob':git_blob(path),
            'inFrame':start,'outFrame':end,'sourceFps':str(rate),'startFrame':cursor,'endFrame':cursor+frames,
            'title':str(clip.get('title','')),'still':still,'sourceHasAudio':audio,'_path':path})
        cursor+=frames;has_audio|=audio
    if spec['audio']=='silent' and has_audio and not spec.get('confirmRemoveAudio',False):
        raise ValueError('Sources contain audio. Preserve it or explicitly confirmRemoveAudio')
    output.parent.mkdir(parents=True,exist_ok=True);folder.mkdir()
    rendered=[];edl=[];samples=[]
    for i,clip in enumerate(planned):
        frames=clip['endFrame']-clip['startFrame'];duration=frames/fps;source=clip['_path']
        args=[binary('ffmpeg'),'-v','error','-n','-threads','1','-filter_complex_threads','1']
        if clip['still']:args+=['-loop','1','-framerate',str(fps)]
        args+=['-i',source]
        preserve=spec['audio']=='preserve'
        if preserve and not clip['sourceHasAudio']:
            args+=['-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000']
        video='[0:v]'
        if not clip['still']:video+=f'trim=start_frame={clip["inFrame"]}:end_frame={clip["outFrame"]},'
        video+='setpts=PTS-STARTPTS,fps=25,scale=1920:1080:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=white,setsar=1,format=yuv420p[v]'
        filters=[video]
        if preserve:
            if clip['sourceHasAudio']:
                t=clip['inFrame']/float(fractions.Fraction(clip['sourceFps']))
                filters.append(f'[0:a]atrim=start={t}:duration={duration},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={duration}[a]')
            else:filters.append(f'[1:a]atrim=duration={duration},asetpts=PTS-STARTPTS[a]')
        piece=folder/f'{i:02}.mkv'
        args+=['-filter_complex',';'.join(filters),'-map','[v]']
        if preserve:args+=['-map','[a]','-c:a','pcm_s16le']
        else:args+=['-an']
        # Lossless intermediate; only the final WebM is encoded with lossy VP9.
        args+=['-frames:v',str(frames),'-c:v','ffv1','-level','3','-threads',str(threads),piece]
        run(args);rendered.append(piece.name)
        edl.append({k:v for k,v in clip.items() if not k.startswith('_')})
    concat=folder/'clips.ffconcat';concat.write_text('ffconcat version 1.0\n'+''.join("file '"+p+"'\nduration "+str((edl[i]['endFrame']-edl[i]['startFrame'])/fps)+'\n' for i,p in enumerate(rendered)),'utf-8')
    meta=folder/'chapters.ffmeta'
    meta.write_text(';FFMETADATA1\n'+''.join('[CHAPTER]\nTIMEBASE=1/25\nSTART='+str(c['startFrame'])+'\nEND='+str(c['endFrame'])+'\ntitle='+metadata_value(c['title'] or 'Сцена '+str(i+1))+'\n' for i,c in enumerate(edl)),'utf-8')
    args=[binary('ffmpeg'),'-v','error','-n','-threads','1','-f','concat','-safe','1','-i',concat,'-i',meta,
          '-map','0:v','-map_chapters','1','-map_metadata','1','-frames:v',str(cursor),'-c:v','libvpx-vp9','-crf','20','-b:v','0',
          '-deadline','good','-cpu-used','4','-row-mt','1','-threads',str(threads)]
    if spec['audio']=='preserve':args+=['-map','0:a','-c:a','libopus','-b:a','128k']
    else:args+=['-an']
    run(args+[output])
    result=probe(output,True);v=next(s for s in result['streams'] if s['codec_type']=='video')
    assert (v['width'],v['height'])==(1920,1080)
    assert int(v['nb_read_frames'])==cursor,(v['nb_read_frames'],cursor)
    assert any(s['codec_type']=='audio' for s in result['streams'])==(spec['audio']=='preserve')
    assert len(result.get('chapters',[]))==len(edl),'Encoded chapters missing'
    for i,chapter in enumerate(result['chapters']):
        assert abs(float(chapter['start_time'])-edl[i]['startFrame']/fps)<.001,'Encoded chapter timing differs'
        assert chapter.get('tags',{}).get('title')==(edl[i]['title'] or 'Сцена '+str(i+1)),'Encoded chapter title differs'
    raw=run([binary('ffmpeg'),'-v','error','-threads','1','-i',output,'-map','0:v','-f','framemd5','-threads','1','-']).decode()
    decoded=sum(bool(line) and not line.startswith('#') for line in raw.splitlines());assert decoded==cursor
    for i,c in enumerate(edl):
        for tag,n in [('head',c['startFrame']),('mid',(c['startFrame']+c['endFrame'])//2),('tail',c['endFrame']-1)]:
            target=folder/f'{i:02}-{tag}.jpg'
            run([binary('ffmpeg'),'-v','error','-n','-ss',str(n/fps),'-i',output,'-frames:v','1','-vf','scale=640:360','-threads','1',target])
            samples.append({'frame':n,'file':target.name})
    sheet=Image.new('RGB',(1920,390*((len(samples)+2)//3)),'white');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(FONT),20)
    for i,sample in enumerate(samples):
        x,y=i%3*640,i//3*390;sheet.paste(Image.open(folder/sample['file']),(x,y));draw.text((x+8,y+362),str(sample['frame'])+' / 25',font=font,fill='black')
    sheet.save(folder/'decoded-contact.jpg',quality=92)
    chapters=[[c['startFrame']/fps,c['title'] or 'Сцена '+str(i+1)] for i,c in enumerate(edl)]
    save(folder/'chapters.json',chapters)
    save(folder/'delivery.json',{'schemaVersion':1,'output':output.relative_to(ROOT).as_posix(),'sha256':sha(output),
        'bytes':output.stat().st_size,'frames':cursor,'fullDecodedFrames':decoded,'fps':fps,'width':1920,'height':1080,
        'audioPolicy':spec['audio'],'codec':v['codec_name'],'chapters':chapters,'edl':edl,'samples':samples,
        'limits':'Montage from existing Git media. No reconstruction of original image/layer/actor production is claimed.'})
    print(json.dumps({'output':output.relative_to(ROOT).as_posix(),'frames':cursor,'sha256':sha(output),'audio':spec['audio']},ensure_ascii=False))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);commands=ap.add_subparsers(dest='command',required=True)
    d=commands.add_parser('doctor');d.add_argument('--catalog')
    r=commands.add_parser('render');r.add_argument('timeline');r.add_argument('--output',required=True);r.add_argument('--threads',type=int,default=2)
    args=ap.parse_args()
    if args.command=='doctor':sys.exit(0 if doctor(args.catalog) else 1)
    else:
        if not 1<=args.threads<=16:ap.error('--threads must be 1–16')
        render(args.timeline,args.output,args.threads)
