"""Small CSS-only consistency release after the accepted compact UI."""
import importlib.util,json,pathlib
R=pathlib.Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('release',R/'tools/release-review-increment.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);O=R/'outputs/compact-manager-icons-2026-12-21';P=m.P
def main():
 refs=m.m.fresh();parent=refs['refs/heads/main'];qa=m.read(O/'local-checks.json');assert len(qa['checks'])==8 and not qa['errors'];assert all(x['binaryIntersectionOverUnion']>.95 for x in m.read(O/'local-pixel-checks.json'))
 for pre in ['',P]:
  old=m.m.blob(parent,pre+'brand-system.css').decode();assert(R/(pre+'brand-system.css')).read_text('utf8').startswith(old.rstrip('\r\n'))
  for name in ['index.html','client.html']:
   old=m.m.blob(parent,pre+name).decode();assert 'brand-system.css?v=0.43-compact"'in old;expected=old.replace('brand-system.css?v=0.43-compact"','brand-system.css?v=0.43-compact-icons1"');assert(R/(pre+name)).read_text('utf8')==expected.replace('\r\n','\n')
 files=[pre+n for pre in ['',P]for n in ['brand-system.css','index.html','client.html']]+['tools/release-manager-chevron.py','tools/check-manager-chevron.cjs','openspec/changes/compact-manager-panels/specs/prototype-ui/spec.md']
 commit=m.m.create(parent,files,{},'Unify native and enhanced manager panel chevrons')
 for path in ['presentation-edits.json',P+'presentation-edits.json','media',P+'media','workspaces',P+'workspaces','team',P+'team']:assert not m.m.m.git('diff',parent,commit,'--',path)
 assert m.m.fresh()==refs;m.m.m.git('push','origin',commit+':refs/heads/main');after=m.m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main');m.save(O/'publication.json',{'main':commit,'parent':parent,'before':refs,'after':after,'cssOnly':True,'authoredMediaWorkspacesUnchanged':True});print(json.dumps({'main':commit,'cssOnly':True}))
if __name__=='__main__':main()
