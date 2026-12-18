"""Append content to Nikita's frozen branch only. No reset, merge, or baseline change."""
import base64,concurrent.futures,hashlib,json,os,pathlib,subprocess,urllib.request,urllib.error,urllib.parse
root=pathlib.Path(__file__).resolve().parents[1];out=root/'outputs/nikita-import-2026-12-11';prepared=out/'prepared';source=json.loads((prepared/'source.json').read_text(encoding='utf-8'));doc=json.loads((prepared/'next.json').read_text(encoding='utf-8'));receiptPath=out/'receipt.json';ref='codex/edit/nikitas';apiRoot='https://api.github.com/repos/Evgenii42/sales-presenter-demo'
credential=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath=Evgenii42/sales-presenter-demo.git\n\n',text=True,capture_output=True,env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'Never'},cwd=root,timeout=20)
if credential.returncode:raise RuntimeError('Existing Git credential unavailable')
v=dict(s.split('=',1) for s in credential.stdout.splitlines() if '=' in s);auth='Basic '+base64.b64encode((v.get('username','git')+':'+v['password']).encode()).decode()
def api(method,path,body=None):
 req=urllib.request.Request(apiRoot+path,method=method,headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Authorization':auth,'Content-Type':'application/json'},data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(req,timeout=90) as r:return json.load(r)
refPath='/git/ref/heads/'+urllib.parse.quote(ref,safe='');patchPath='/git/refs/heads/'+urllib.parse.quote(ref,safe='')
fingerprint=hashlib.sha256((prepared/'next.json').read_bytes()).hexdigest()
receipt={'branch':ref,'before':source['authorHead'],'archiveSha256':source['archiveSha256'],'payloadSha256':fingerprint,'done':False}
if receiptPath.exists():
 previous=json.loads(receiptPath.read_text(encoding='utf-8'))
 if previous.get('payloadSha256')!=fingerprint:raise RuntimeError('Different import receipt exists. Reconcile without replacing it.')
 receipt=previous
def persist():receiptPath.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
current=api('GET',refPath)['object']['sha']
if receipt.get('after') and current==receipt['after']:
 receipt['done']=True;persist();print('Import already committed',receipt['after']);raise SystemExit()
if current!=receipt['before']:raise RuntimeError('Nikita branch changed; stale import refused')
if receipt.get('after'):
 api('PATCH',patchPath,{'sha':receipt['after'],'force':False});receipt['done']=True;persist();print('Resumed',receipt['after']);raise SystemExit()
base=api('GET','/git/commits/'+current)
existing=subprocess.check_output(['git','ls-tree','-r',current,'--','media/editor'],cwd=root,text=True);existing=dict((s.split('\t',1)[1],s.split()[2]) for s in existing.splitlines())
paths={a['path']:prepared/a['path'] for a in source['assets']}
for path,file in paths.items():
 raw=file.read_bytes();sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if path in existing and existing[path]!=sha:raise RuntimeError('Media collision: '+path)
def blob(item):
 path,file=item;raw=file.read_bytes();result=api('POST','/git/blobs',{'content':base64.b64encode(raw).decode(),'encoding':'base64'});return {'path':path,'mode':'100644','type':'blob','sha':result['sha']}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:entries=list(executor.map(blob,paths.items()))
def textentry(path,value):return {'path':path,'mode':'100644','type':'blob','content':json.dumps(value,ensure_ascii=False,indent=2)+'\n'}
entries += [textentry('workspaces/nikitas/presentation-edits.json',doc),textentry('content/nikita-prototype-2026-12-11/source.json',source),textentry('content/nikita-prototype-2026-12-11/mapping.json',json.loads((out/'mapping.json').read_text(encoding='utf-8')))]
assert all(e['path']=='workspaces/nikitas/presentation-edits.json' or e['path'].startswith(('media/editor/','content/nikita-prototype-2026-12-11/')) for e in entries)
if api('GET',refPath)['object']['sha']!=current:raise RuntimeError('Nikita branch changed during media preparation; no branch update made')
tree=api('POST','/git/trees',{'base_tree':base['tree']['sha'],'tree':entries});commit=api('POST','/git/commits',{'message':'Import Nikita prototype: 26 screens and 24 branch introductions','tree':tree['sha'],'parents':[current]})
receipt.update(after=commit['sha'],paths=[e['path'] for e in entries]);persist() # recover acknowledgment loss without a second write
api('PATCH',patchPath,{'sha':commit['sha'],'force':False});receipt['done']=True;persist();print(json.dumps({'branch':ref,'commit':commit['sha'],'paths':len(entries)}))
