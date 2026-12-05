"""Isolated API probe, non-destructive author migration, and main role protection."""
import base64,concurrent.futures,json,os,pathlib,subprocess,sys,urllib.request,urllib.error,urllib.parse,uuid
root=pathlib.Path(__file__).resolve().parents[1];out=root/'outputs/reliable-team-editing-2026-12-05';out.mkdir(exist_ok=True)
repo='https://api.github.com/repos/Evgenii42/sales-presenter-demo';mode=sys.argv[1]
env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'Never'}
r=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath=Evgenii42/sales-presenter-demo.git\n\n',text=True,capture_output=True,env=env,cwd=root,timeout=20)
if r.returncode:raise RuntimeError('No non-interactive Git credential available')
v=dict(line.split('=',1) for line in r.stdout.splitlines() if '=' in line)
authorization='Basic '+base64.b64encode((v.get('username','git')+':'+v['password']).encode()).decode()
def api(method,path,body=None,optional=False):
 req=urllib.request.Request(repo+path,data=None if body is None else json.dumps(body).encode(),method=method,headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'PresenterTeamAdmin','Authorization':authorization,'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=45) as response:
   data=response.read();return response.status,json.loads(data) if data else None
 except urllib.error.HTTPError as error:
  if optional:return error.code,None
  raise RuntimeError(f'GitHub HTTP {error.code}: {method} {path}') from None
def refpath(ref,write=False):return '/git/'+('refs' if write else 'ref')+'/heads/'+urllib.parse.quote(ref,safe='')
report={'mode':mode}
if mode=='probe':
 prefix='codex/qa-isolated-'+uuid.uuid4().hex[:12]+'-';created=[]
 try:
  _,main=api('GET',refpath('main'));sha=main['object']['sha'];report['mainBefore']=sha
  for i in range(4):
   ref=prefix+str(i);api('POST','/git/refs',{'ref':'refs/heads/'+ref,'sha':sha});created.append(ref)
  def save(ref):
   status,_=api('PUT','/contents/.qa-concurrency/isolated.json',{'branch':ref,'message':'Isolated author-ref concurrency QA','content':base64.b64encode(json.dumps({'author':ref}).encode()).decode()},True)
   return {'ref':ref,'status':status}
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:report['writes']=list(pool.map(save,created))
  report['allAccepted']=all(x['status'] in [200,201] for x in report['writes'])
  media=min((root/'media').glob('*.webp'),key=lambda p:p.stat().st_size).read_bytes()
  _,uploaded=api('PUT','/contents/.qa-concurrency/fixture.webp',{'branch':created[0],'message':'QA immutable media blob','content':base64.b64encode(media).decode()})
  source=uploaded['commit']['sha'];_,source_file=api('GET','/contents/.qa-concurrency/fixture.webp?ref='+source)
  _,dest=api('GET',refpath(created[1]));dest_sha=dest['object']['sha'];_,dest_commit=api('GET','/git/commits/'+dest_sha)
  _,tree=api('POST','/git/trees',{'base_tree':dest_commit['tree']['sha'],'tree':[{'path':'.qa-concurrency/promoted.webp','mode':'100644','type':'blob','sha':source_file['sha']}]})
  _,next_commit=api('POST','/git/commits',{'message':'QA promote existing immutable media blob','tree':tree['sha'],'parents':[dest_sha]})
  api('PATCH',refpath(created[1],True),{'sha':next_commit['sha'],'force':False})
  _,promoted=api('GET','/contents/.qa-concurrency/promoted.webp?ref='+next_commit['sha'])
  report['mediaPromotion']={'sameBlob':source_file['sha']==promoted['sha'],'bytes':len(media),'sourceCommit':source,'targetCommit':next_commit['sha']}
  report['mainUnchanged']=api('GET',refpath('main'))[1]['object']['sha']==sha
 finally:
  report['cleanup']=[]
  for ref in created:
   assert ref.startswith(prefix) and ref!='main'
   status,_=api('DELETE',refpath(ref,True),optional=True);report['cleanup'].append({'ref':ref,'deleted':status==204})
elif mode=='migrate':
 _,main=api('GET',refpath('main'));sha=main['object']['sha'];report['source']=sha;report['authors']=[]
 registry=json.loads((root/'workspace-registry.json').read_text(encoding='utf-8'))
 for author in registry['workspaces']:
  if author['id']=='final':continue
  assert author['ref']=='codex/edit/'+author['id'] and author['id'] in ['editor-1','editor-2']
  status,existing=api('GET',refpath(author['ref']),optional=True)
  if status==404:api('POST','/git/refs',{'ref':'refs/heads/'+author['ref'],'sha':sha});source=sha
  elif status==200:source=existing['object']['sha']
  else:raise RuntimeError('Cannot inspect author ref')
  for path in [author['path'],author['basePath']]:
   _,file=api('GET','/contents/'+path+'?ref='+source)
   value=json.loads(base64.b64decode(file['content']));assert 'scenes' in value and 'layout' in value
  report['authors'].append({'id':author['id'],'ref':author['ref'],'source':source,'preservedExisting':status==200})
elif mode=='protect':
 status,existing=api('GET','/branches/main/protection',optional=True)
 if status==200:report['preservedExisting']=True;report['protection']=existing
 elif status==404:
  _,protection=api('PUT','/branches/main/protection',{'required_status_checks':None,'enforce_admins':False,'required_pull_request_reviews':{'dismiss_stale_reviews':True,'require_code_owner_reviews':False,'required_approving_review_count':1},'restrictions':None,'allow_force_pushes':False,'allow_deletions':False})
  report['protection']=protection
 else:raise RuntimeError('Cannot inspect existing protection')
elif mode=='status':
 _,repoInfo=api('GET','');_,pages=api('GET','/pages');report['permissions']=repoInfo.get('permissions');report['pages']=pages.get('source');report['mainProtected']=api('GET','/branches/main')[1]['protected']
else:raise RuntimeError('Unknown mode')
(out/f'github-{mode}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report if mode!='protect' else {'mode':mode,'protected':True,'enforceAdmins':report['protection']['enforce_admins']['enabled']},ensure_ascii=False))
if mode=='probe':assert report['allAccepted'] and report['mainUnchanged'] and report['mediaPromotion']['sameBlob'] and all(x['deleted'] for x in report['cleanup'])
