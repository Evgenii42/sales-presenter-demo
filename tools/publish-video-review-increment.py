"""Guarded review-only publication: no authored documents or other editor refs change."""
import argparse,datetime,hashlib,json,os,pathlib,subprocess,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/video-review-latest-2026-12-19';PREFIX='outputs/eco-bunino-hugo/static/';AUTHOR='refs/heads/codex/edit/evgeniiz'
def git(*args,data=None,env=None):
 p=subprocess.run(['git',*args],cwd=ROOT,input=data,capture_output=True,env=env)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace'))
 return p.stdout
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def refs():return{r:s for s,r in(x.split()for x in git('ls-remote','origin','refs/heads/main','refs/heads/codex/edit/*').decode().splitlines())}
def paths():
 owned=[]
 for n in ['video-review.html','video-review.js','video-review.css','video-review-data.json','story-review.html']:
  owned.extend([n,PREFIX+n])
 for folder in ['media/video-review-2026-12-19','content/meeting-2026-12-19/video-review-latest']:
  for p in(ROOT/folder).rglob('*'):
   if p.is_file():owned.extend([p.relative_to(ROOT).as_posix(),PREFIX+p.relative_to(ROOT).as_posix()])
 owned.extend(p.relative_to(ROOT).as_posix()for p in(ROOT/'openspec/changes/latest-video-review').rglob('*')if p.is_file())
 owned.extend('tools/'+n for n in ['build-video-review-increment.py','check-video-review.cjs','publish-video-review-increment.py'])
 for name in ['refs-before.json','media-checks.json','local-checks.json','gemma-request.json','gemma-error.txt','gemma-retry-request.json','gemma-response.json','gemma-adjudication.md','REPORT.md']:
  owned.append((OUT/name).relative_to(ROOT).as_posix())
 for pattern in ['*-contact.jpg','local-checks-*.png']:
  owned.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob(pattern))
 return sorted(set(owned))
def verify():
 before=read(OUT/'refs-before.json');fresh=refs()
 assert fresh['refs/heads/main']==before['refs/heads/main'] and fresh[AUTHOR]==before[AUTHOR],'Fresh publication detected; reconcile, do not force'
 assert git('rev-parse','HEAD').decode().strip()==before['refs/heads/main']
 qa=read(OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
 assert all(c['ok']for c in read(OUT/'media-checks.json'))
 assert read(OUT/'gemma-response.json')['content'].strip()
 manifest=read(ROOT/'video-review-data.json');assert len(manifest['latest'])==8 and len(manifest['current'])==21
 for item in manifest['latest']:
  p=ROOT/item['src'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']and p.stat().st_size==item['bytes']
 for p in paths():
  assert (ROOT/p).is_file(),p
  assert (ROOT/p).stat().st_size<100*1024*1024,p
  if not p.startswith(PREFIX) and (ROOT/PREFIX/p).exists():assert(ROOT/p).read_bytes()==(ROOT/PREFIX/p).read_bytes(),p
 assert not git('diff','--cached','--name-only').strip(),'Unrelated staged changes exist'
 print('Verified review-only release:',len(paths()),'paths')
def create(parent,owned,message,second=None):
 with tempfile.TemporaryDirectory(prefix='samolet-review-index-')as temp:
  env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(temp)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
  git('read-tree',parent,env=env)
  rows=[]
  for p in owned:
   blob=git('hash-object','-w','--',p).decode().strip();rows.append(f'100644 {blob}\t{p}\n'.encode('utf-8'))
  git('update-index','--index-info',data=b''.join(rows),env=env);tree=git('write-tree',env=env).decode().strip()
  args=['commit-tree',tree,'-p',parent]
  if second:args+=['-p',second]
  args+=['-m',message];return git(*args,env=env).decode().strip()
def publish():
 verify();before=refs();owned=paths();main=create(before['refs/heads/main'],owned,'Publish latest video review library for Evgenii')
 author=create(before[AUTHOR],owned,'Add frozen video-review deliveries to Evgenii workspace',main)
 checks=[]
 for old,new in [(before['refs/heads/main'],main),(before[AUTHOR],author)]:
  changed=git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines();assert set(changed)<=set(owned)
  for folder in ['workspaces','team','presentation-edits.json','workspace-registry.json','team-state.json']:
   assert git('diff',old,new,'--',folder)==b'',(folder,'Protected content changed')
  checks.append({'parent':old,'commit':new,'changedPaths':len(changed),'authoredContentUnchanged':True})
 assert refs()==before,'Refs changed while building release; reconcile'
 write(OUT/'prepared-publication.json',{'main':main,'author':author,'checks':checks,'paths':owned})
 git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR)
 after=refs();assert after['refs/heads/main']==main and after[AUTHOR]==author
 assert all(s==after.get(r)for r,s in before.items()if r not in ['refs/heads/main',AUTHOR])
 write(OUT/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'otherAuthorsUnchanged':True,'authoredContentUnchanged':True,'checks':checks,'before':before,'after':after})
 # Advance only this local task ref, leaving the user's unrelated unstaged file untouched.
 branch=git('symbolic-ref','-q','HEAD').decode().strip()
 if branch.startswith('refs/heads/codex/'):
  git('update-ref',branch,main,before['refs/heads/main'])
  git('reset','--mixed',main)
 print(json.dumps({'main':main,'author':author,'paths':len(owned),'otherAuthorsUnchanged':True}))
def record_acceptance():
 release=read(OUT/'publication.json');before=refs()
 assert before['refs/heads/main']==release['main']and before[AUTHOR]==release['author']
 public=read(OUT/'public-checks.json');assert not public['errors']and all(c['ok']for c in public['checks'])
 assert all(c['ok']for c in read(OUT/'public-media-checks.json'))
 owned=['openspec/changes/latest-video-review/tasks.md','tools/publish-video-review-increment.py']+[(OUT/n).relative_to(ROOT).as_posix()for n in ['REPORT.md','publication.json','public-checks.json','public-media-checks.json','public-initial-deploy-wait.json']]
 main=create(before['refs/heads/main'],owned,'Record public video-review acceptance')
 author=create(before[AUTHOR],owned,'Record public checks for Evgenii video review',main)
 for old,new in[(before['refs/heads/main'],main),(before[AUTHOR],author)]:
  changed=git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines();assert set(changed)<=set(owned)
  for path in ['video-review-data.json','video-review.html','video-review.js','video-review.css','media','workspaces','team','presentation-edits.json']:
   assert git('diff',old,new,'--',path)==b'',path
 assert refs()==before
 git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR)
 after=refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(r)for r,s in before.items()if r not in ['refs/heads/main',AUTHOR])
 write(OUT/'acceptance-publication.json',{'main':main,'author':author,'runtimeAndAuthorContentUnchanged':True,'atomic':True,'force':False,'publicChecks':len(public['checks']),'exactPublicMedia':8})
 branch=git('symbolic-ref','-q','HEAD').decode().strip()
 if branch.startswith('refs/heads/codex/'):
  git('update-ref',branch,main,before['refs/heads/main']);git('reset','--mixed',main)
 print(json.dumps({'main':main,'author':author,'metadataOnly':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['verify','publish','record_acceptance']);globals()[p.parse_args().mode]()
