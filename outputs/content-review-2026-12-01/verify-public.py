from pathlib import Path
import json,urllib.request,subprocess,time,hashlib,sys
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[2];LAB=Path(__file__).parent;sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();api='https://api.github.com/repos/Evgenii42/sales-presenter-demo'
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SalesPresenterVerification'}),timeout=20)as r:return r.status,r.read()
run=None
for attempt in range(8):
 status,raw=get(api+'/actions/runs?per_page=4');runs=json.loads(raw)['workflow_runs'];run=next((item for item in runs if item['head_sha']==sha),None)
 if run and run['status']=='completed':break
 time.sleep(5)
if not run or run['status']!='completed':print(json.dumps({'deployment':'pending','sha':sha}));sys.exit(2)
if run['conclusion']!='success':raise RuntimeError('Pages deployment failed: '+str(run['conclusion']))
files=['index.html','client.html','show.js','manager.js','brand-public.js','brand-manager.js','design.js','design.css','presentation-edits.json']
def check(name):
 status,raw=get('https://evgenii42.github.io/sales-presenter-demo/'+name+'?verify='+sha)
 expected=(ROOT/name).read_bytes();normalized=raw.replace(b'\r\n',b'\n');return {'file':name,'status':status,'match':normalized==expected.replace(b'\r\n',b'\n'),'sha256':hashlib.sha256(normalized).hexdigest()}
with ThreadPoolExecutor(max_workers=3)as executor:results=list(executor.map(check,files))
record={'runtimeCommit':sha,'workflowId':run['id'],'workflowUrl':run['html_url'],'deployment':'success','assets':results}
(LAB/'deployment.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'deployment':'success','sha':sha,'matched':sum(x['match']for x in results),'assets':len(results)}))
if any(x['status']!=200 or not x['match']for x in results):sys.exit(1)
