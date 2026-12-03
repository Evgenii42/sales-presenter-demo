from pathlib import Path
import json,urllib.request,subprocess,time,hashlib,sys
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[2];LAB=Path(__file__).parent
sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SalesPresenterVerification'}),timeout=20)as response:return response.status,response.read()
for attempt in range(10):
 _,raw=get('https://api.github.com/repos/Evgenii42/sales-presenter-demo/actions/runs?per_page=5')
 run=next((x for x in json.loads(raw)['workflow_runs']if x['head_sha']==sha),None)
 if run and run['status']=='completed':break
 time.sleep(5)
else:raise RuntimeError('Deployment remains pending')
assert run['conclusion']=='success',run['conclusion']
def check(file):
 status,raw=get('https://evgenii42.github.io/sales-presenter-demo/'+file+'?verify='+sha)
 normalized=raw.replace(b'\r\n',b'\n');return {'file':file,'status':status,'match':normalized==subprocess.check_output(['git','show',sha+':'+file],cwd=ROOT).replace(b'\r\n',b'\n'),'sha256':hashlib.sha256(normalized).hexdigest()}
files=['index.html','client.html','show.js','manager.js','design.js','design.css','editor.js','editor.css','brand-public.js','brand-manager.js','projects.js','catalog-share.js','route-graph.js','media/routes-city.webp','media/routes-metro.webp','media/routes-future-metro.webp','media/routes-bus.webp','media/company-scale-reference.webp','presentation-edits.json','media/infrastructure-clinic.webp','media/infrastructure-clubs.webp','media/infrastructure-mall.webp','media/infrastructure-market.webp','media/infrastructure-pharmacy.webp','media/infrastructure-social.webp','media/environment-dog-training.webp']
with ThreadPoolExecutor(max_workers=3)as executor:assets=list(executor.map(check,files))
record={'runtimeCommit':sha,'workflow':run['html_url'],'deployment':run['conclusion'],'assets':assets}
(Path(sys.argv[1]) if len(sys.argv)>1 else LAB/'deployment-opening.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert all(x['status']==200 and x['match']for x in assets if x['file']!='presentation-edits.json')
print(json.dumps({'deployment':run['conclusion'],'matched':sum(x['match'] for x in assets),'assets':len(assets),'commit':sha}))
