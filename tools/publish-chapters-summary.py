"""Atomic compatible-runtime sync to active editor refs; never overwrite their content."""
import argparse,copy,importlib.util,json,os,pathlib,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/video-chapters-courtyard-summary-2026-12-19';PREFIX='outputs/eco-bunino-hugo/static/'
s=importlib.util.spec_from_file_location('publication',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def verify():
 before,d=m.read(OUT/'before.json'),m.read(OUT/'candidate.json');plan=m.read(OUT/'summary-plan.json');checks=[]
 def check(name,value):checks.append({'name':name,'ok':bool(value)});assert value,name
 check('Only one summary record is added',set(d['scenes'])-set(before['scenes'])=={plan['changedKey']})
 check('All existing scene content is exact',all(d['scenes'].get(k)==v for k,v in before['scenes'].items()))
 layout=copy.deepcopy(before['layout']);layout['skipped-slides'].remove('B06R');check('Only summary visibility changes',layout==d['layout'])
 check('No graph transition changes',before['layout']['story-links-six']==d['layout']['story-links-six'])
 check('Fallback and canonical match candidate',m.read(ROOT/m.PATH)==d and m.read(ROOT/PREFIX/m.PATH)==d)
 refs=m.read(OUT/'refs-before.json');main=refs['refs/heads/main']
 for path in ['presentation-edits.json',PREFIX+'presentation-edits.json','workspace-registry.json','team-state.json','workspaces/evgeniiz/base.json','team/accepted/evgeniiz.json','workspaces/nikitas/presentation-edits.json','workspaces/marial/presentation-edits.json','workspaces/zhanna/presentation-edits.json']:
  check('Preserved '+path,(ROOT/path).read_bytes().replace(b'\r\n',b'\n')==m.git('show',main+':'+path).replace(b'\r\n',b'\n'))
 oldmedia={i['src']for r in before['scenes'].values()for i in r.get('images',{}).values()}
 check('All existing media byte-identical',all(m.git('hash-object',str(ROOT/p)).strip()==m.git('rev-parse',refs[m.AUTHOR]+':'+p).strip()for p in oldmedia))
 source=json.loads(m.git('show',main+':content/brand-2026-12-01/copy.json'));check('Linear stage-seven source unchanged',source==m.read(ROOT/'content/brand-2026-12-01/copy.json'))
 m.write(OUT/'scope-checks.json',{'checks':checks});print('Scope checks:',len(checks))
def publish():
 verify();before=m.read(OUT/'refs-before.json');registry=m.read(ROOT/'workspace-registry.json')['workspaces'];active={('refs/heads/'+w['ref'])for w in registry};now=m.refs()
 assert all(now[ref]==before[ref]for ref in active),'A working ref changed; reconcile before publishing'
 head=m.git('rev-parse','HEAD').decode().strip();m.git('merge-base','--is-ancestor',before['refs/heads/main'],head)
 assert json.loads(m.git('show',head+':'+m.PATH))==m.read(OUT/'candidate.json')
 raw=m.git('ls-tree','-r',head).decode().splitlines();entries={}
 for line in raw:
  left,path=line.split('\t',1);mode,kind,sha=left.split()
  if kind=='blob':entries[path]=(mode,sha)
 shared={p for p in entries if p.startswith(PREFIX)and pathlib.Path(p).suffix in ['.js','.css','.html']and not p.startswith((PREFIX+'workspaces/',PREFIX+'team/'))and not p.endswith('/architecture-preview.html')}
 shared|={p[len(PREFIX):]for p in list(shared)if p[len(PREFIX):]in entries}
 shared|={p for p in entries if p in ['content/brand-2026-12-01/copy.json','content/brand-2026-12-01/public.json','content/brand-2026-12-01/manager.json','content/brand-2026-12-01/COPY.md','tools/compile-brand-content.py','content/video-chapters.json']}
 shared|={p for p in entries if p in ['AGENTS.md','EDITOR.md','docs/handoff/START_HERE.md']or p.startswith(('openspec/changes/linear-architecture/','openspec/changes/video-chapters-and-summary/'))}
 updates=[];proof=[];envbase=dict(os.environ,GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
 for w in registry:
  if w['id']=='final':continue
  ref='refs/heads/'+w['ref'];old=before[ref];paths=set(shared)
  if w['id']=='evgeniiz':paths|={w['path'],PREFIX+w['path'],'architecture-preview.html',PREFIX+'architecture-preview.html'}
  with tempfile.TemporaryDirectory(prefix='samolet-ref-sync-')as tmp:
   assert pathlib.Path(tmp).resolve().parent==pathlib.Path(tempfile.gettempdir()).resolve()and pathlib.Path(tmp).name.startswith('samolet-ref-sync-')
   env=dict(envbase,GIT_INDEX_FILE=str(pathlib.Path(tmp)/'index'))
   m.git('read-tree',old,env=env)
   payload=''.join(entries[p][0]+' '+entries[p][1]+'\t'+p+'\n'for p in sorted(paths)).encode()
   m.git('update-index','--index-info',data=payload,env=env);tree=m.git('write-tree',env=env).decode().strip()
  new=m.git('commit-tree',tree,'-p',old,'-p',head,'-m','Sync compatible presenter runtime and linear stage seven; preserve author content',env=envbase).decode().strip()
  changed=set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines());assert changed<=paths
  expected=head if w['id']=='evgeniiz'else old
  assert m.git('rev-parse',new+':'+w['path'])==m.git('rev-parse',expected+':'+w['path'])
  for path in [w.get('basePath','workspaces/'+w['id']+'/base.json'),'team/accepted/'+w['id']+'.json']:
   try:oldblob=m.git('rev-parse',old+':'+path)
   except RuntimeError:continue
   assert m.git('rev-parse',new+':'+path)==oldblob
  assert all(m.git('rev-parse',new+':'+p)==m.git('rev-parse',head+':'+p)for p in shared)
  updates.append((ref,new));proof.append({'workspace':w['id'],'before':old,'after':new,'changedPaths':sorted(changed),'authorContentPreserved':w['id']!='evgeniiz','evgeniiOnlySummary':w['id']=='evgeniiz','sharedRuntimeExact':True,'linearStageSeven':True})
 m.write(OUT/'prepared-refs.json',{'main':head,'updates':proof,'sharedPaths':sorted(shared)})
 fresh=m.refs();assert all(fresh[ref]==before[ref]for ref in active),'Fresh changes detected before push'
 m.git('push','--atomic','origin','HEAD:refs/heads/main',*[sha+':'+ref for ref,sha in updates])
 after=m.refs();assert after['refs/heads/main']==head and all(after[ref]==sha for ref,sha in updates)
 assert all(after.get(ref)==sha for ref,sha in before.items()if ref not in active)
 m.write(OUT/'publication.json',{'main':head,'refsAfter':after,'atomic':True,'force':False,'inactiveRefsUnchanged':True,'activeWorkspaceCount':len(registry)})
 print(json.dumps({'main':head,'updatedAuthors':len(updates),'atomic':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['verify','publish']);globals()[p.parse_args().mode]()
