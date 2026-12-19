"""Verify a narrow owner-only increment; atomic main/author update without force."""
import argparse,hashlib,importlib.util,json,os,pathlib,subprocess,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/first-seven-sales-review-2026-12-19';SRC=ROOT/'content/meeting-2026-12-19/sales-story-review'
s=importlib.util.spec_from_file_location('pub',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def verify():
 before=m.read(OUT/'before.json');doc=m.read(OUT/'candidate.json');plan=m.read(OUT/'plan.json');refs=m.read(OUT/'refs-before.json');checks=[]
 def check(name,value):checks.append({'name':name,'ok':bool(value)});assert value,name
 changed={k for k in before['scenes'].keys()|doc['scenes'].keys()if before['scenes'].get(k)!=doc['scenes'].get(k)}
 check('Exactly four selected film records',changed==set(plan['changedKeys'])and {m.sid(k)for k in changed}=={'S61.1','B07','B07C','S71.1'})
 check('Every other authored record is exact',all(before['scenes'].get(k)==doc['scenes'].get(k)for k in before['scenes'].keys()|doc['scenes'].keys()if k not in changed))
 check('All graph, visibility, order and layout settings are exact',before['layout']==doc['layout'])
 check('Both owner fallbacks match the reviewed candidate',m.read(ROOT/m.PATH)==doc and m.read(ROOT/m.PREFIX/m.PATH)==doc)
 protected=['presentation-edits.json',m.PREFIX+'presentation-edits.json','workspace-registry.json','team-state.json']
 protected+=m.git('ls-tree','-r','--name-only',refs['refs/heads/main'],'--','workspaces','team').decode().splitlines()
 for path in sorted(set(protected)-{m.PATH}):
  check('Preserved '+path,(ROOT/path).read_bytes().replace(b'\r\n',b'\n')==m.git('show',refs['refs/heads/main']+':'+path).replace(b'\r\n',b'\n'))
 oldpaths={i['src']for r in before['scenes'].values()for i in r.get('images',{}).values()if isinstance(i,dict)and i.get('src','').startswith('media/')}
 check('Every previously referenced source media remains exact',all(m.git('hash-object',str(ROOT/p)).decode().strip()==m.git('rev-parse',refs[m.AUTHOR]+':'+p).decode().strip()for p in oldpaths))
 for item in plan['media']:
  data=(ROOT/item['path']).read_bytes();check('Reviewed delivery '+item['id'],hashlib.sha256(data).hexdigest()==item['sha256']and len(data)<20*1024*1024 and item['seconds']<=30)
  key=next(k for k in changed if m.sid(k)==item['scene']);f=doc['scenes'][key]['fields'];check('Normal editable chapter override '+item['id'],len(f['media-chapters-hero'].splitlines())==len(item['chapters'])and f['video-autostart-delay-ms']=='2000')
 check('Independent complete media decode passes',all(x['ok']for x in m.read(OUT/'media-checks.json')))
 browser=m.read(OUT/'local-checks.json');check('Local manager/client and comparison checks pass',not browser['errors']and all(x['ok']for x in browser['checks']))
 desk=m.read(OUT/'local-desk-checks.json');check('Selected-path comparison and narrow viewport pass',not desk['errors']and all(x['ok']for x in desk['checks']))
 check('Actual selected paths were inspected',len(m.read(OUT/'selected-paths.json'))==14)
 check('Visible first-model review retained',bool(m.read(OUT/'gemma-plan-retry-response.json')['choices'][0]['message']['content']))
 m.write(OUT/'scope-checks.json',{'checks':checks,'errors':[]});print('Scope checks:',len(checks))
def release_paths():
 paths=[m.PATH,m.PREFIX+m.PATH,'AGENTS.md','docs/handoff/START_HERE.md',m.PREFIX+'EDITOR.md']
 for prefix in ['content/meeting-2026-12-19/sales-story-review','openspec/changes/first-seven-sales-review']:
  paths.extend(p.relative_to(ROOT).as_posix()for p in(ROOT/prefix).rglob('*')if p.is_file()and '__pycache__'not in p.parts and not p.name.endswith('.log'))
 paths+=['tools/'+n for n in ['audit-first-seven-sales.cjs','audit-selected-sales-paths.cjs','retime-courtyard-family.py','build-sales-review-page.py','prepare-seven-sales-increment.py','check-seven-sales-increment.cjs','publish-seven-sales-increment.py']]
 for name in ['story-review.html','story-review.js','story-review-data.json','architecture-preview.html']:
  paths.extend([name,m.PREFIX+name])
 for p in(ROOT/'media/story-review').glob('*.jpg'):paths.extend([p.relative_to(ROOT).as_posix(),m.PREFIX+p.relative_to(ROOT).as_posix()])
 for item in m.read(SRC/'media.json'):paths.extend([item['path'],m.PREFIX+item['path']])
 for name in ['refs-before.json','before.json','candidate.json','plan.json','rendered-story.json','selected-paths.json','scope-checks.json','local-checks.json','local-desk-checks.json','regression-checks.json','media-checks.json','gemma-plan-request.json','gemma-plan-error.txt','gemma-plan-retry-request.json','gemma-plan-retry-response.json','REPORT.md','delivered-films-contact.jpg']:
  paths.append((OUT/name).relative_to(ROOT).as_posix())
 for p in OUT.glob('stage-*-manager.jpg'):paths.append(p.relative_to(ROOT).as_posix())
 for pattern in ['local-*-manager.jpg','local-*-client.jpg','*-independent-decode.txt','local-comparison.jpg']:
  paths.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob(pattern))
 paths.append('openspec/changes/architecture-emtalk-animation/tasks.md')
 return sorted(set(paths))
def stage():
 verify();paths=release_paths();assert all((ROOT/p).exists()for p in paths)
 assert max((ROOT/p).stat().st_size for p in paths)<100*1024*1024
 # Explicit list only: preexisting modified or untracked work stays outside the index.
 for i in range(0,len(paths),70):m.git('add','-f','--',*paths[i:i+70])
 staged=m.git('diff','--cached','--name-only').decode().splitlines();assert set(staged)<=set(paths)
 m.write(OUT/'release-paths.json',paths);print('Staged owned paths:',len(staged))
def publish():
 verify();refs=m.read(OUT/'refs-before.json');fresh=m.refs()
 assert all(fresh[r]==refs[r]for r in ['refs/heads/main',m.AUTHOR]),'Fresh author change; reconcile, do not force'
 head=m.git('rev-parse','HEAD').decode().strip();assert m.git('show','-s','--format=%P',head).decode().split()==[refs['refs/heads/main']]
 assert json.loads(m.git('show',head+':'+m.PATH))==m.read(OUT/'candidate.json')
 paths=m.git('diff-tree','--no-commit-id','--name-only','-r',head).decode().splitlines();assert set(paths)<=set(release_paths())
 with tempfile.TemporaryDirectory(prefix='samolet-seven-index-')as tmp:
  env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(tmp)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
  m.git('read-tree',refs[m.AUTHOR],env=env)
  entries=[]
  for p in paths:
   record=m.git('ls-tree',head,'--',p);assert record;entries.append(record.replace(b'blob ',b''))
  # ls-tree uses "mode blob sha<TAB>path"; update-index requires "mode sha<TAB>path".
  m.git('update-index','--index-info',data=b''.join(entries),env=env)
  tree=m.git('write-tree',env=env).decode().strip()
  author=m.git('commit-tree',tree,'-p',refs[m.AUTHOR],'-p',head,'-m','Review seven-block sales story and animate architecture in Evgenii workspace',env=env).decode().strip()
  changed=m.git('diff-tree','--no-commit-id','--name-only','-r',refs[m.AUTHOR],author).decode().splitlines();assert set(changed)<=set(paths)
  m.write(OUT/'prepared-author.json',{'before':refs[m.AUTHOR],'after':author,'main':head,'paths':changed})
  m.git('push','--atomic','origin','HEAD:refs/heads/main',author+':'+m.AUTHOR)
 after=m.refs();assert after['refs/heads/main']==head and after[m.AUTHOR]==author
 assert all(sha==after.get(ref)for ref,sha in fresh.items()if ref not in ['refs/heads/main',m.AUTHOR])
 m.write(OUT/'publication.json',{'main':head,'author':author,'atomic':True,'force':False,'otherAuthorsUnchanged':True,'refsAfter':after});print(json.dumps({'main':head,'author':author,'atomic':True}))
def publish_catalog():
 """A follow-up for defaults only; the four reviewed author records remain exact."""
 release=m.read(OUT/'publication.json');fresh=m.refs();head=m.git('rev-parse','HEAD').decode().strip()
 assert fresh['refs/heads/main']==release['main']and fresh[m.AUTHOR]==release['author']
 assert m.git('show','-s','--format=%P',head).decode().split()==[release['main']]
 assert m.git('rev-parse',head+':'+m.PATH)==m.git('rev-parse',release['author']+':'+m.PATH)
 qa=m.read(OUT/'local-default-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
 paths=['content/video-chapters.json','index.html',m.PREFIX+'index.html','architecture-preview.html',m.PREFIX+'architecture-preview.html','video-chapters-data.js',m.PREFIX+'video-chapters-data.js','tools/prepare-video-chapters.py','tools/check-new-film-defaults.cjs','tools/publish-seven-sales-increment.py']
 old=json.loads(m.git('show',release['main']+':content/video-chapters.json'))['chapters'];new=m.read(ROOT/'content/video-chapters.json')['chapters']
 assert all(new.get(p)==rows for p,rows in old.items())
 assert set(new)-set(old)=={f['path']for f in m.read(SRC/'media.json')}
 with tempfile.TemporaryDirectory(prefix='samolet-defaults-index-')as tmp:
  env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(tmp)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
  m.git('read-tree',release['author'],env=env);entries=[m.git('ls-tree',head,'--',p).replace(b'blob ',b'')for p in paths];assert all(entries)
  m.git('update-index','--index-info',data=b''.join(entries),env=env);tree=m.git('write-tree',env=env).decode().strip()
  author=m.git('commit-tree',tree,'-p',release['author'],'-p',head,'-m','Restore source chapters for new sales-story films',env=env).decode().strip()
  changed=m.git('diff-tree','--no-commit-id','--name-only','-r',release['author'],author).decode().splitlines();assert set(changed)<=set(paths)
  m.git('push','--atomic','origin','HEAD:refs/heads/main',author+':'+m.AUTHOR)
 after=m.refs();assert after['refs/heads/main']==head and after[m.AUTHOR]==author and all(sha==after.get(ref)for ref,sha in fresh.items()if ref not in ['refs/heads/main',m.AUTHOR])
 m.write(OUT/'catalog-publication.json',{'main':head,'author':author,'atomic':True,'force':False,'authorRecordsUnchanged':True,'oldChaptersUnchanged':True,'otherAuthorsUnchanged':True,'refsAfter':after});print(json.dumps({'main':head,'author':author,'catalogOnly':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['verify','stage','publish','publish_catalog']);globals()[p.parse_args().mode]()
