"""Publish manager density/disclosures only; no authored, workspace or media change."""
import argparse,hashlib,importlib.util,json,pathlib
R=pathlib.Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('release',R/'tools/release-review-increment.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);O=R/'outputs/compact-manager-2026-12-21';P=m.P
def read(p):return json.loads(p.read_bytes())
def save(p,v):m.save(p,v)
def publish():
 refs=m.m.fresh();parent=refs['refs/heads/main'];qa=read(O/'after-checks.json');disclosure=read(O/'local-disclosure-checks.json');assert len(qa['checks'])>=257 and not qa['errors']and all(x['ok']for x in qa['checks']);assert len(disclosure['checks'])>=20 and not disclosure['errors'];assert(O/'gemma-response.json').exists()
 for name in ['index.html','client.html']:
  old=m.m.blob(parent,name).decode();expected=old.replace('brand-system.css?v=0.42-review-increment1','brand-system.css?v=0.43-compact')
  if name=='index.html':expected=expected.replace('</head>','<script src="manager-panels.js?v=0.43-compact" defer></script>\n</head>')
  assert(R/name).read_text('utf8')==expected.replace('\r\n','\n'),name+' has unrelated changes'
 owned=[pre+name for pre in ['',P]for name in ['brand-system.css','manager-panels.js','index.html','client.html']]
 owned+=['tools/release-compact-manager.py','tools/check-compact-layout.cjs','tools/check-manager-panels.cjs','docs/handoff/COMPACT_MANAGER_2026_12_21.md']
 owned+=[x.relative_to(R).as_posix()for x in(R/'openspec/changes/compact-manager-panels').rglob('*')if x.is_file()]
 owned+=['outputs/compact-manager-2026-12-21/'+x for x in ['before-checks.json','after-checks.json','local-disclosure-checks.json','gemma-response.json','gemma-disposition.md','density-metrics.json','REPORT.md']]
 commit=m.m.create(parent,owned,{},'Compact manager controls and add persistent collapsible panels')
 changed=set(m.m.m.git('diff-tree','--no-commit-id','--name-only','-r',parent,commit).decode().splitlines());assert changed<=set(owned)
 for path in ['presentation-edits.json',P+'presentation-edits.json','media',P+'media','workspaces',P+'workspaces','team',P+'team','workspace-registry.json','team-state.json']:assert not m.m.m.git('diff',parent,commit,'--',path),path
 assert m.m.fresh()==refs;save(O/'prepared-publication.json',{'parent':parent,'main':commit,'before':refs,'paths':sorted(set(owned)),'authoredSha256':hashlib.sha256(m.m.blob(parent,'presentation-edits.json')).hexdigest()});m.m.m.git('push','origin',commit+':refs/heads/main');after=m.m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main');save(O/'publication.json',{'main':commit,'parent':parent,'before':refs,'after':after,'authorRefsUnchanged':True,'authoredMediaWorkspacesUnchanged':True,'force':False});m.m.m.git('update-ref','refs/heads/codex/compact-manager-2026-12-21',commit);print(json.dumps({'main':commit,'authoredMediaWorkspacesUnchanged':True}))
def accept():
 pub=read(O/'publication.json');refs=m.m.fresh();assert refs==pub['after'];qa=read(O/'public-checks.json');disclosure=read(O/'public-disclosure-checks.json');assert len(qa['checks'])>=257 and not qa['errors']and all(x['ok']for x in qa['checks']);assert len(disclosure['checks'])>=20 and not disclosure['errors'];assert read(O/'public-resource-checks.json')['passed']
 p=R/'openspec/changes/compact-manager-panels/tasks.md';p.write_text(p.read_text('utf8').replace('- [ ]','- [x]'),'utf8');p=O/'REPORT.md';p.write_text(p.read_text('utf8')+f'\nActual public acceptance: {len(qa["checks"])} layout checks across42scenes, {len(disclosure["checks"])} disclosure/state/edit checks,0errors; actual stylesheet/script/HTML match Git blobs. Author/media/workspace content unchanged. Content commit {pub["main"]}.\n','utf8')
 files=['tools/release-compact-manager.py','tools/check-compact-deployment.py','openspec/changes/compact-manager-panels/tasks.md','AGENTS.md','docs/handoff/START_HERE.md','outputs/review-increment-2026-12-21/STATE.md','outputs/compact-manager-2026-12-21/REPORT.md','outputs/compact-manager-2026-12-21/publication.json','outputs/compact-manager-2026-12-21/public-checks.json','outputs/compact-manager-2026-12-21/public-disclosure-checks.json','outputs/compact-manager-2026-12-21/public-resource-checks.json']
 commit=m.m.create(pub['main'],files,{},'Record public compact-manager acceptance');assert m.m.fresh()==refs;m.m.m.git('push','origin',commit+':refs/heads/main');after=m.m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main');save(O/'acceptance-publication.json',{'main':commit,'contentMain':pub['main'],'metadataOnly':True});print(json.dumps({'main':commit,'layoutChecks':len(qa['checks']),'disclosureChecks':len(disclosure['checks'])}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['publish','accept']);globals()[p.parse_args().mode]()
