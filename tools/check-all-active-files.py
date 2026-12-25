"""Decode the exact current active set and verify source/static equality and prefetch limits."""
import concurrent.futures,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
FF=Path('C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools')
d=json.loads((R/'presentation-edits.json').read_bytes())
inv=json.loads((R/'test-results/panel-all-media-before-hybrid/manifest.json').read_bytes())
movies=[v for v in inv['frames'] if v['kind']=='video']
def check(v):
    src=d['scenes'][v['frameKey']]['images']['hero']['src'];p=R/src;data=p.read_bytes();assert len(data)<=8*1024**2
    assert data==(R/'outputs/eco-bunino-hugo/static'/src).read_bytes()
    probe=json.loads(subprocess.check_output([str(FF/'ffprobe.exe'),'-v','error','-show_format','-show_streams','-of','json',str(p)]))
    subprocess.run([str(FF/'ffmpeg.exe'),'-v','error','-xerror','-threads','2','-i',str(p),'-f','null','NUL'],check=True,capture_output=True)
    return {'scene':v['scene'],'src':src,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'seconds':float(probe['format']['duration']),'fullDecode':True,'exactMirror':True}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(check,movies))
assert len(rows)==41 and len({v['src'] for v in rows})==41
out=R/'content/review-2026-12-25/hybrid-quality/decode-all.json';out.write_text(json.dumps({'revision':d['revision'],'movies':rows,'errors':[]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'movies':len(rows),'maxBytes':max(v['bytes'] for v in rows),'allFullyDecoded':True,'allMirrorsExact':True}))
