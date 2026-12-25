"""Create labelled before/after review contacts from exact repository movies; no media rewrites."""
import concurrent.futures,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
O=Path('C:/Users/ZEA/Documents/ChatGPT/Самолет/outputs/video-quality-check-2026-12-25')
O.mkdir(parents=True,exist_ok=True)
W=R/'work/panel-quality';W.mkdir(parents=True,exist_ok=True)
FF=Path('C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools')
BEFORE='a0730c1c437984cac1eb917a60158011f89c670a'
AFTER='3794dafde99d02eacc4ba689b703ec0db3c29e0d'
old=json.loads(subprocess.check_output(['git','show',BEFORE+':presentation-edits.json'],cwd=R))
inv=json.loads((R/'test-results/panel-all-media-before-hybrid/manifest.json').read_bytes())
def materialize(src):
    p=R/src
    if not p.exists():p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show',BEFORE+':'+src],cwd=R))
    return p
def seconds(p):
    return float(subprocess.check_output([str(FF/'ffprobe.exe'),'-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],text=True).strip())
rows=[]
for v in inv['frames']:
    if v['kind']!='video':continue
    prev=old['scenes'].get(v['frameKey'],{}).get('images',{}).get('hero',{}).get('src')
    moved=False
    if v['scene']=='U07R':prev=v['source'];moved=True
    assert prev,(v['scene'],v['frameKey'])
    p=materialize(prev);q=R/v['source'];assert q.exists()
    a=hashlib.sha256(p.read_bytes()).hexdigest();b=hashlib.sha256(q.read_bytes()).hexdigest()
    rows.append({'scene':v['scene'],'title':v['title'],'before':prev,'after':v['source'],'changed':a!=b,'relocated':moved,'beforeSha256':a,'afterSha256':b,'beforeSeconds':seconds(p),'afterSeconds':seconds(q)})
def review(row):
    sid=row['scene'];files=[]
    for label,src,duration in [('before',row['before'],row['beforeSeconds']),('after',row['after'],row['afterSeconds'])]:
        for i,u in enumerate([.1,.5,.9]):
            p=W/(sid+'-'+label+'-'+str(i)+'.png')
            subprocess.run([str(FF/'ffmpeg.exe'),'-v','error','-y','-threads','2','-ss',str(round(duration*u,3)),'-i',str(R/src),'-frames:v','1','-vf','scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2','-threads','2',str(p)],check=True,capture_output=True)
            files.append(p)
    dst=O/(sid+'-before-top-after-bottom.jpg')
    args=[str(FF/'ffmpeg.exe'),'-v','error','-y']
    for f in files:args+=['-i',str(f)]
    args+=['-filter_complex','[0:v][1:v][2:v]hstack=inputs=3[top];[3:v][4:v][5:v]hstack=inputs=3[bottom];[top][bottom]vstack=inputs=2','-frames:v','1','-q:v','2','-threads','2',str(dst)]
    subprocess.run(args,check=True,capture_output=True)
    row['contact']=str(dst);print(sid,'contact ready',flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(review,[r for r in rows if r['changed']]))
(O/'comparison.json').write_text(json.dumps({'before':BEFORE,'after':AFTER,'activeMovies':len(rows),'changed':sum(r['changed'] for r in rows),'unchanged':sum(not r['changed'] for r in rows),'movies':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'activeMovies':len(rows),'changed':sum(r['changed'] for r in rows),'unchanged':sum(not r['changed'] for r in rows)}))
