"""Sync only compatible need-selection runtime into the five active workspaces."""
import argparse,datetime,hashlib,importlib.util,json,os,pathlib,re,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/needs-stay-on-slide-2026-12-20';PREFIX='outputs/eco-bunino-hugo/static/';CHANGE=ROOT/'openspec/changes/need-selection-stays'
spec=importlib.util.spec_from_file_location('safe',ROOT/'tools/publish-video-review-increment.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def read(p):return json.loads(p.read_bytes())
def write(p,d):m.write(p,d)
def registry():return read(ROOT/'workspace-registry.json')['workspaces']
RUNTIME=['manager.js','route-graph.js'];RUNTIME+= [PREFIX+p for p in list(RUNTIME)]
def html(data):return re.sub(rb'(?<![\w-])(manager|route-graph)\.js\?v=[^"\s]+',lambda x:x[1]+b'.js?v=0.37-needs-stay1',data)
def owned():
 p=RUNTIME+['index.html',PREFIX+'index.html','tests/needs-stay-on-slide.cjs','tests/needs-stay-workspaces.cjs','tests/walking-need-stays.cjs','tools/publish-needs-stay.py']
 p += [x.relative_to(ROOT).as_posix()for x in CHANGE.rglob('*')if x.is_file()]
 p += [(OUT/n).relative_to(ROOT).as_posix()for n in ['refs-before.json','baseline-checks.json','local-checks.json','local-workspaces.json','walking-checks.json','full-suite.log','gemma-request.json','gemma-response.json','gemma-adjudication.md','REPORT.md']]
 return sorted(set(p))
def verify():
 refs=read(OUT/'refs-before.json');assert m.refs()==refs,'Fresh publication: reconcile, never overwrite'
 for name in ['local-checks.json','local-workspaces.json']:
  q=read(OUT/name);assert not q['errors']and all(c['ok']for c in q['checks']),name
 assert read(OUT/'gemma-response.json')['content'].strip();main=refs['refs/heads/main']
 for w in registry():
  for name in RUNTIME:assert m.git('rev-parse',refs['refs/heads/'+w['ref']]+':'+name)==m.git('rev-parse',main+':'+name),'Runtime diverged; apply a semantic patch instead'
 for p in ['manager.js','route-graph.js','index.html']:assert(ROOT/p).read_bytes()==(ROOT/PREFIX/p).read_bytes()
 assert not m.git('diff','--cached','--name-only').strip();assert all((ROOT/p).is_file()for p in owned());print('Five compatible runtimes verified; author documents remain untouched')
def custom_commit(parent,overrides,message,second):
 with tempfile.TemporaryDirectory(prefix='samolet-needs-index-')as directory:
  env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(directory)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com');m.git('read-tree',parent,env=env);rows=[]
  for p,content in overrides.items():
   blob=m.git('hash-object','-w','--stdin',data=content).decode().strip();rows.append(('100644 '+blob+'\t'+p+'\n').encode())
  m.git('update-index','--index-info',data=b''.join(rows),env=env);tree=m.git('write-tree',env=env).decode().strip();return m.git('commit-tree',tree,'-p',parent,'-p',second,'-m',message,env=env).decode().strip()
def publish():
 verify();before=m.refs();paths=owned();main=m.create(before['refs/heads/main'],paths,'Keep need selection on the current slide');updates={'refs/heads/main':main};checks=[]
 for w in registry():
  ref='refs/heads/'+w['ref'];old=before[ref]
  if ref=='refs/heads/main':new=main;allowed=set(paths)
  else:
   overrides={p:(ROOT/p).read_bytes().replace(b'\r\n',b'\n')for p in RUNTIME}
   for p in ['index.html',PREFIX+'index.html']:overrides[p]=html(m.git('show',old+':'+p))
   new=custom_commit(old,overrides,'Keep need selection on the same slide; preserve author content',main);updates[ref]=new;allowed=set(overrides)
  changed=set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines());assert changed<=allowed
  # Explicit allowlist proves every JSON, media, base, accepted snapshot and graph blob remains exact.
  assert not m.git('diff',old,new,'--','presentation-edits.json','workspaces','team','media','content/brand-2026-12-01','workspace-registry.json','team-state.json')
  for p in RUNTIME:assert m.git('rev-parse',new+':'+p)==m.git('hash-object',str(ROOT/p))
  checks.append({'workspace':w['id'],'ref':ref,'before':old,'after':new,'changed':sorted(changed),'allContentMediaAndGraphsExact':True})
 assert m.refs()==before;m.git('push','--atomic','origin',*[sha+':'+ref for ref,sha in updates.items()]);after=m.refs();assert all(after[ref]==sha for ref,sha in updates.items())and all(after.get(ref)==sha for ref,sha in before.items()if ref not in updates)
 write(OUT/'publication.json',{'main':main,'updates':checks,'refsAfter':after,'atomic':True,'force':False,'inactiveRefsUnchanged':True});branch=m.git('symbolic-ref','-q','HEAD').decode().strip();m.git('update-ref',branch,main,before['refs/heads/main']);m.git('reset','--mixed',main);print(json.dumps({'main':main,'workspaces':len(checks),'allContentMediaAndGraphsExact':True}))
def record():
 pub=read(OUT/'publication.json');refs=m.refs();assert refs==pub['refsAfter'];q=read(OUT/'public-workspaces.json');assert not q['errors']and all(c['ok']for c in q['checks'])
 p=[(OUT/n).relative_to(ROOT).as_posix()for n in ['REPORT.md','publication.json','public-workspaces.json']]+['openspec/changes/need-selection-stays/tasks.md'];new=m.create(refs['refs/heads/main'],p,'Record public checks of need selection in all workspaces');assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',refs['refs/heads/main'],new).decode().splitlines())<=set(p);assert m.refs()==refs;m.git('push','origin',new+':refs/heads/main');branch=m.git('symbolic-ref','-q','HEAD').decode().strip();m.git('update-ref',branch,new,refs['refs/heads/main']);m.git('reset','--mixed',new);write(OUT/'acceptance-publication.json',{'main':new,'metadataOnly':True,'authorRefsUnchanged':True,'publicChecks':len(q['checks'])});print(new)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['verify','publish','record']);globals()[p.parse_args().mode]()
