"""Read-only inspection of the supplied meeting package; do not execute its renderer."""
import hashlib,json,os,pathlib,re,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'content/meeting-2026-12-16'
OUT=ROOT/'outputs/meeting-update-analysis-2026-12-17'
OUT.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
import imageio_ffmpeg

def write(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

manifest=json.loads((BASE/'manifest.json').read_text(encoding='utf-8'))
hashes=[{'path':x['path'],'sameHash':hashlib.sha256((BASE/x['path']).read_bytes()).hexdigest()==x['sha256']} for x in manifest['files']]
write('source-checks.json',hashes)
assert all(x['sameHash'] for x in hashes)
ff=imageio_ffmpeg.get_ffmpeg_exe();results=[]
for path in sorted((BASE/'sources').glob('*.webm')):
    info=subprocess.run([ff,'-hide_banner','-i',str(path)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    decoded=subprocess.run([ff,'-hide_banner','-v','error','-xerror','-i',str(path),'-map','0:v:0','-an','-f','null','-','-progress','pipe:1'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=120)
    counts=re.findall(r'^frame=(\d+)',decoded.stdout,re.M)
    results.append({'file':path.name,'decoded':decoded.returncode==0,'decodedFrames':int(counts[-1]) if counts else None,'errors':decoded.stderr,'streamInfo':info.stderr})
write('video-decode.json',results)
assert all(x['decoded'] for x in results)

integration=[]
for name,ref,path in [('final','origin/main','presentation-edits.json'),('nikitas','origin/codex/edit/nikitas','workspaces/nikitas/presentation-edits.json'),('marial','origin/codex/edit/marial','workspaces/marial/presentation-edits.json')]:
    doc=json.loads(subprocess.check_output(['git','show',ref+':'+path],cwd=ROOT))
    videos=[{'sceneKey':key,'target':target,'src':image['src']} for key,record in doc['scenes'].items() for target,image in record.get('images',{}).items() if image.get('src','').lower().endswith(('.webm','.mp4'))]
    integration.append({'id':name,'sha':subprocess.check_output(['git','rev-parse',ref],cwd=ROOT).decode().strip(),'revision':doc['revision'],'videos':videos})
write('integration-check.json',integration)
print(json.dumps({'unchangedOriginals':len(hashes),'decodedVideos':len(results),'frames':sum(x['decodedFrames'] for x in results),'workspaceVideoRecords':[{'id':x['id'],'count':len(x['videos'])} for x in integration]},ensure_ascii=False))
