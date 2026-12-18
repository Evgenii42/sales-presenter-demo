"""Selective approved client sync; immutable inputs, content-only commits and non-force refs."""
import argparse,base64,copy,datetime,hashlib,json,pathlib,re,subprocess,urllib.request,urllib.error,urllib.parse,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/client-sync-layers-2026-12-09';OUT.mkdir(exist_ok=True)
API='https://api.github.com/repos/Evgenii42/sales-presenter-demo'
SCOPE={'P01','P02','U01','U02','U03','U04','U05','U06','U07','E01.1',*(f'T02.{i}' for i in range(1,7)),*(f'T01.{i}' for i in range(1,4))}
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT).decode('utf-8')
def read(ref,path):return json.loads(git('show',ref+':'+path))
def client_field(key):return key in {'title','intro','context'} or key.startswith(('slide-meta-','overlay-layer-')) or bool(re.fullmatch(r'evidence-(title|text|caption)-\d',key))
def scene_id(key):
 try:return json.loads(key)[1]
 except (ValueError,TypeError,IndexError):return None
def sync(source,target):
 result=copy.deepcopy(target);changed=[]
 for key,scene in source['scenes'].items():
  if scene_id(key) not in SCOPE:continue
  before=copy.deepcopy(result['scenes'].get(key));record=result['scenes'].setdefault(key,{'fields':{},'objects':[],'images':{}})
  record['fields']={k:v for k,v in record.get('fields',{}).items() if not client_field(k)}
  record['fields'].update({k:v for k,v in scene.get('fields',{}).items() if client_field(k)})
  for prop in ['objects','images','captions','positions','layers']:
   if prop in scene:record[prop]=copy.deepcopy(scene[prop])
   else:record.pop(prop,None)
  if record!=before:changed.append(key)
 if changed:result.update(revision=str(uuid.uuid4()),updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
 return result,changed
def encoded(value):return json.dumps(value,ensure_ascii=False,indent=2)+'\n'
def entry(path,doc):return {'path':path,'mode':'100644','type':'blob','content':encoded(doc)}
def media(doc):return {image['src'] for s in doc['scenes'].values() for image in s.get('images',{}).values() if re.fullmatch(r'media/editor/[a-fA-F0-9-]{36}\.(webp|webm|png|jpg)',image['src'])}
def plan():
 registry=json.loads((ROOT/'workspace-registry.json').read_text(encoding='utf-8'));copies=[]
 ids=set()
 for w in registry['workspaces']:
  ident=w['id'];assert re.fullmatch(r'final|[a-z][a-z0-9-]{1,39}',ident) and ident not in ids;ids.add(ident)
  assert w['ref']==('main' if ident=='final' else 'codex/edit/'+ident)
  assert w['path']==('presentation-edits.json' if ident=='final' else f'workspaces/{ident}/presentation-edits.json')
  if ident!='final':assert w['basePath'] in [f'workspaces/{ident}/base.json','workspaces/base.json']
  ref='origin/'+w['ref'];copies.append({**w,'sha':git('rev-parse',ref).strip(),'doc':read(ref,w['path']),**({'base':read(ref,w['basePath'])} if w['id']!='final' else {})})
 assert {'final','marial'}<=ids
 source=next(w for w in copies if w['id']=='marial');steps=[]
 for w in copies:
  doc,changed=sync(source['doc'],w['doc']);step={**w,'next':doc,'changed':changed}
  if w['id']!='final':step['nextBase'],step['baseChanged']=sync(source['doc'],w['base'])
  steps.append(step)
 # Properties outside the client scope must be unchanged in every copy.
 for step in steps:
  for key,old in step['doc']['scenes'].items():
   now=step['next']['scenes'][key]
   assert {k:v for k,v in old.get('fields',{}).items() if not client_field(k)}=={k:v for k,v in now.get('fields',{}).items() if not client_field(k)}
   if scene_id(key) not in SCOPE:assert old==now
  assert step['doc'].get('layout',{})==step['next'].get('layout',{})
 selected={k:v for k,v in source['doc']['scenes'].items() if scene_id(k) in SCOPE};paths=media({'scenes':selected})
 sourceBlobs={p:git('rev-parse',source['sha']+':'+p).strip() for p in paths}
 data={'source':source['sha'],'selectedSceneIds':sorted({scene_id(k) for k in selected}),'selectedRecords':len(selected),'media':sourceBlobs,'steps':steps}
 (OUT/'sync-plan.private.json').write_text(encoded(data),encoding='utf-8')
 summary={'source':data['source'],'selectedSceneIds':data['selectedSceneIds'],'selectedRecords':len(selected),'mediaCount':len(paths),'targets':[{'id':w['id'],'head':w['sha'],'changedRecords':len(w['changed']),'baseChangedRecords':len(w.get('baseChanged',[]))} for w in steps],'preserved':['manager fields','navigation fields','layout','out-of-scope records']}
 (OUT/'sync-plan.json').write_text(encoded(summary),encoding='utf-8');print(encoded(summary));return data
def api(method,path,body=None,optional=False):
 req=urllib.request.Request(API+path,method=method,headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Authorization':AUTH,'User-Agent':'PresenterSelectiveSync','Content-Type':'application/json'},data=None if body is None else json.dumps(body).encode())
 try:
  with urllib.request.urlopen(req,timeout=60) as response:return json.load(response)
 except urllib.error.HTTPError as error:
  if optional and error.code==404:return None
  raise RuntimeError(f'GitHub {error.code}: {method} {path}') from None
def refpath(ref):return '/git/ref/heads/'+urllib.parse.quote(ref,safe='')
def head(ref):return api('GET',refpath(ref))['object']['sha']
def getfile(path,sha):return api('GET','/contents/'+path+'?ref='+sha,optional=True)
def commit(ref,parent,entries,message,prepared):
 current=head(ref)
 if current!=parent:raise RuntimeError('Head changed, refusing stale write: '+ref)
 base=api('GET','/git/commits/'+parent);tree=api('POST','/git/trees',{'base_tree':base['tree']['sha'],'tree':entries});result=api('POST','/git/commits',{'message':message,'tree':tree['sha'],'parents':[parent]})
 prepared(result['sha'])
 api('PATCH','/git/refs/heads/'+urllib.parse.quote(ref,safe=''),{'sha':result['sha'],'force':False});return result['sha']
def apply(data):
 global AUTH
 env={**__import__('os').environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'Never'}
 credential=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath=Evgenii42/sales-presenter-demo.git\n\n',text=True,capture_output=True,env=env,cwd=ROOT,timeout=20)
 if credential.returncode:raise RuntimeError('Git credential unavailable')
 values=dict(line.split('=',1) for line in credential.stdout.splitlines() if '=' in line);AUTH='Basic '+base64.b64encode((values.get('username','git')+':'+values['password']).encode()).decode()
 receiptPath=OUT/'sync-receipt.json';fingerprint=hashlib.sha256(encoded(data).encode()).hexdigest();receipt={'source':data['source'],'planSha256':fingerprint,'completed':[]}
 if receiptPath.exists():
  previous=json.loads(receiptPath.read_text(encoding='utf-8'))
  if previous.get('planSha256')==fingerprint:receipt=previous
  else:(OUT/('sync-receipt-'+str(uuid.uuid4())+'.json')).write_text(encoded(previous),encoding='utf-8')
 def persist():receiptPath.write_text(encoded(receipt),encoding='utf-8')
 persist()
 if receipt.get('pending'):
  pending=receipt['pending'];actual=head(pending['ref'])
  if actual==pending['after']:
   receipt['completed'].append({k:pending[k] for k in ['id','before','after']});receipt.pop('pending');persist()
  elif actual!=pending['before']:raise RuntimeError('Pending branch has new changes; replan without overwriting: '+pending['ref'])
 done={item['id']:item for item in receipt['completed']}
 # Read and preflight all four heads/media before the first write.
 for w in data['steps']:
  expected=done.get(w['id'],{}).get('after',w['sha'])
  if head(w['ref'])!=expected:raise RuntimeError('Plan is stale: '+w['ref'])
  for path,sha in data['media'].items():
   existing=getfile(path,expected)
   if existing and existing['sha']!=sha:raise RuntimeError('Media UUID collision: '+path)
 # Author branches are updated by appending commits, never reset or merged as source code.
 def save(w,entries,message):
  def prepared(sha):receipt['pending']={'id':w['id'],'ref':w['ref'],'before':w['sha'],'after':sha};persist()
  sha=commit(w['ref'],w['sha'],entries,message,prepared) if entries else w['sha']
  receipt['completed'].append({'id':w['id'],'before':w['sha'],'after':sha});receipt.pop('pending',None);persist();return sha
 for w in [w for w in data['steps'] if w['id']!='final' and w['id'] not in done]:
  entries=[]
  if w['changed']:entries.append(entry(w['path'],w['next']))
  if w['baseChanged']:entries.append(entry(w['basePath'],w['nextBase']))
  for path,sha in data['media'].items():
   if not getfile(path,w['sha']):entries.append({'path':path,'mode':'100644','type':'blob','sha':sha})
  newSha=save(w,entries,'Sync approved Maria client content through infrastructure');print(w['id'],newSha)
 if 'final' in done:receipt['done']=True;persist();return
 final=next(w for w in data['steps'] if w['id']=='final');entries=[entry('presentation-edits.json',final['next']),entry('outputs/eco-bunino-hugo/static/presentation-edits.json',final['next'])]
 for w in data['steps']:
  if w['id']=='final':continue
  for path,doc in [(w['path'],w['next']),(w['basePath'],w['nextBase'])]:entries.extend([entry(path,doc),entry('outputs/eco-bunino-hugo/static/'+path,doc)])
 for path,sha in data['media'].items():
  if not getfile(path,final['sha']):entries.extend([{'path':path,'mode':'100644','type':'blob','sha':sha},{'path':'outputs/eco-bunino-hugo/static/'+path,'mode':'100644','type':'blob','sha':sha}])
 # Existing accepted snapshots, if any, receive only the same approved client slice.
 for w in data['steps']:
  if w['id']=='final':continue
  path='team/accepted/'+w['id']+'.json';existing=getfile(path,final['sha'])
  if existing:
   old=json.loads(base64.b64decode(existing['content']));doc,_=sync(next(s for s in data['steps'] if s['id']=='marial')['doc'],old);entries.append(entry(path,doc))
 newSha=save(final,entries,'Approve and synchronize Maria client content through infrastructure')
 receipt['done']=True;persist();print('final',newSha)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--apply-plan',action='store_true');args=parser.parse_args()
 if args.apply_plan:apply(json.loads((OUT/'sync-plan.private.json').read_text(encoding='utf-8')))
 else:plan()
