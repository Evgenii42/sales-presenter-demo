"""Portable frozen-composition rebuild; does not edit authored documents or publish."""
import argparse,concurrent.futures,hashlib,json,os,pathlib,shutil,subprocess,tempfile
PACKAGE=pathlib.Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args):
    p=subprocess.run([str(x) for x in args],capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace')[-2500:])
    return p.stdout
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=pathlib.Path,default=PACKAGE.parents[2]);p.add_argument('--out',type=pathlib.Path)
    p.add_argument('--scene',action='append',help='Repeat to select scenes; default all27.')
    p.add_argument('--verify-only',action='store_true',help='Validate frozen source/still hashes without rendering.')
    p.add_argument('--jobs',type=int,choices=[1,2],default=1);p.add_argument('--threads',type=int,choices=[1,2],default=2)
    p.add_argument('--font',default=os.environ.get('FONT_FILE'));a=p.parse_args()
    data=json.loads((PACKAGE/'source-manifest.json').read_text('utf8'));films=[f for f in data['films']if not a.scene or f['scene']in a.scene]
    if not films:p.error('No selected scenes.')
    for f in films:
        assert digest(a.repo/f['original'])==f['originalSha256'],f['original']
        assert f['edl'][0]['startFrame']==0 and f['edl'][-1]['endFrame']==f['frames']
        assert all(x['endFrame']==y['startFrame']for x,y in zip(f['edl'],f['edl'][1:]))
        for row in f['edl']:
            if row['source']=='prepared-still':assert digest(PACKAGE/row['file'])==row['sha256'],row['file']
    if a.verify_only:print('Verified',len(films),'source movies and all frozen prepared stills; no render.');return
    if a.out is None:p.error('--out is required for rendering; use a new outputs directory.')
    ff=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg');fp=os.environ.get('FFPROBE_BIN')or shutil.which('ffprobe')
    if not ff or not fp:p.error('Set FFMPEG_BIN / FFPROBE_BIN or add ffmpeg / ffprobe to PATH.')
    font=a.font or next((x for x in ['C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']if pathlib.Path(x).is_file()),None)
    if not font:p.error('Set FONT_FILE or --font to a Cyrillic-capable font.')
    font=pathlib.Path(font).resolve().as_posix().replace(':','\\:')
    a.out.mkdir(parents=True,exist_ok=True)
    def build(f):
        out=a.out/f['scene'];out.mkdir(exist_ok=True);target=out/(f['scene'].replace('.','-').lower()+'-rebuilt.webm')
        if target.exists():raise RuntimeError('Refusing to overwrite '+str(target))
        args=[ff,'-v','error','-y','-filter_complex_threads','1','-threads','1','-i',a.repo/f['original']];filters=[];names=[];n=1
        for i,row in enumerate(f['edl']):
            count=row['endFrame']-row['startFrame']
            if row['source']=='prepared-still':
                args+=['-loop','1','-framerate','25','-i',PACKAGE/row['file']];s=f'[{n}:v]trim=end_frame={count},setpts=PTS-STARTPTS';n+=1
            else:s=f'[0:v]trim=start_frame={row["startFrame"]}:end_frame={row["endFrame"]},setpts=PTS-STARTPTS'
            if row.get('topicBadge'):
                title=row['topicBadge'].replace("'",'').replace(':','\\:')
                s+=f",drawbox=x=35:y=22:w=450:h=62:color=white@0.96:t=fill,drawtext=fontfile='{font}':text='{title}':x=53:y=36:fontsize=29:fontcolor=0x173957"
            filters.append(s+f',setsar=1,format=yuv420p[v{i}]');names.append(f'[v{i}]')
        filters.append(''.join(names)+f'concat=n={len(names)}:v=1:a=0[v]')
        args+=['-filter_complex',';'.join(filters),'-map','[v]','-an','-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-row-mt','1','-threads',a.threads,'-crf','24','-b:v','0','-pix_fmt','yuv420p','-r','25','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out/'encoded.webm'];run(args)
        meta=';FFMETADATA1\n'
        for row in f['edl']:
            title=row['title'].replace('=','\\=').replace(';','\\;').replace('\n',' ')
            meta+=f'[CHAPTER]\nTIMEBASE=1/25\nSTART={row["startFrame"]}\nEND={row["endFrame"]}\ntitle={title}\n'
        (out/'chapters.ffmeta').write_text(meta,'utf8')
        run([ff,'-v','error','-y','-i',out/'encoded.webm','-i',out/'chapters.ffmeta','-map','0:v','-map_metadata','1','-map_chapters','1','-c','copy',target])
        raw=run([ff,'-v','error','-threads','1','-i',target,'-map','0:v:0','-f','framemd5','-threads','1','-']).decode();count=sum(1 for line in raw.splitlines()if line and not line.startswith('#'));assert count==f['frames']
        probe=json.loads(run([fp,'-v','error','-show_streams','-show_chapters','-of','json',target]));assert len(probe['chapters'])==len(f['chapters'])
        assert all(round(float(c['start_time'])*25)==f['edl'][i]['startFrame']for i,c in enumerate(probe['chapters']))
        result={'scene':f['scene'],'file':target.name,'sha256':digest(target),'decodedFrames':count,'fps':25,'chapters':f['chapters'],'note':'New codec/still encoding may differ from accepted master bytes; validate picture and timing before publication.'}
        (out/'rebuilt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs)as pool:results=list(pool.map(build,films))
    (a.out/'rebuild-manifest.json').write_text(json.dumps({'films':results},ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':main()
