"""Read-only deployment verification. No tokens or mutable API calls."""
import argparse, concurrent.futures, hashlib, json, pathlib, subprocess, time, urllib.request

parser=argparse.ArgumentParser()
parser.add_argument('--commit')
args=parser.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
sha=args.commit or subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip()
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PresenterReadOnlyVerification'}),timeout=20) as response:
        return response.status,response.read()
for attempt in range(10):
    _,raw=get('https://api.github.com/repos/Evgenii42/sales-presenter-demo/actions/runs?per_page=5')
    run=next((x for x in json.loads(raw)['workflow_runs'] if x['head_sha']==sha),None)
    if run and run['status']=='completed':
        break
    time.sleep(5)
else:
    raise RuntimeError('Deployment remains pending; rerun verification later')
assert run['conclusion']=='success',run['conclusion']
files=['index.html','client.html','workspaces.html','workspace.css','workspaces.js','workspace-dashboard.js','workspace-github.js','workspace-merge.js','editor-model.js','editor-media-store.js','media-playback.js','editor-images.js','editor.js','manager.js','show.js','catalog-share.js','design.css','brand-public.js','brand-manager.js','presentation-edits.json','workspaces/base.json','workspaces/editor-1/presentation-edits.json','workspaces/editor-2/presentation-edits.json']
def check(file):
    status,raw=get('https://evgenii42.github.io/sales-presenter-demo/'+file+'?verify='+sha)
    normalized=raw.replace(b'\r\n',b'\n')
    local=subprocess.check_output(['git','show',sha+':'+file],cwd=root).replace(b'\r\n',b'\n')
    return {'file':file,'status':status,'match':normalized==local,'sha256':hashlib.sha256(normalized).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    assets=list(executor.map(check,files))
dest=root/'outputs/workspaces-video-2026-12-03/deployment.json'
dest.write_text(json.dumps({'runtimeCommit':sha,'workflow':run['html_url'],'deployment':run['conclusion'],'assets':assets},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert all(x['status']==200 and x['match'] for x in assets), 'Deployment assets differ from requested commit; inspect report before proceeding'
print(json.dumps({'commit':sha,'deployment':run['conclusion'],'matched':len(assets)}))
