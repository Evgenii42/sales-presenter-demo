"""Sync opt-in annotation-layout compatibility only; never copy author content."""
import importlib.util,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-block4-current.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
s=importlib.util.spec_from_file_location('runtime_sync',ROOT/'tools/publish-needs-stay.py');n=importlib.util.module_from_spec(s);s.loader.exec_module(n)
m=r.m;pub=r.read(r.OUT/'publication.json');before=m.refs();assert before==pub['refsAfter'];baseline=pub['refsBefore']['refs/heads/main'];modules=['editor.js','editor.css','slide-meta.js'];paths=modules+[r.PREFIX+p for p in modules];updates={};checks=[]
for w in r.read(ROOT/'workspace-registry.json')['workspaces']:
 ref='refs/heads/'+w['ref'];parent=before[ref]
 if w['id']in ['final','evgeniiz']:
  assert all(m.git('rev-parse',parent+':'+p)==m.git('hash-object',str(ROOT/p))for p in paths);continue
 m.git('fetch','origin',w['ref'])
 assert all(m.git('rev-parse',parent+':'+p)==m.git('rev-parse',baseline+':'+p)for p in paths),'Runtime changed independently; reconcile instead of overwriting'
 override={p:(ROOT/p).read_bytes().replace(b'\r\n',b'\n')for p in paths}
 for p in ['index.html',r.PREFIX+'index.html']:
  text=m.git('show',parent+':'+p);text=re.sub(rb'(?<![\w-])editor\.(js|css)\?v=[^"\s]+',lambda a:b'editor.'+a[1]+b'?v=0.37-video-notes-below1',text);text=re.sub(rb'slide-meta\.js\?v=[^"\s]+',b'slide-meta.js?v=0.37-video-notes-below1',text);override[p]=text
 new=n.custom_commit(parent,override,'Sync opt-in video note layout; preserve author content',pub['main']);changed=set(m.git('diff-tree','--no-commit-id','--name-only','-r',parent,new).decode().splitlines());assert changed<=set(override)
 assert not m.git('diff',parent,new,'--','presentation-edits.json','workspaces','team','media','content','workspace-registry.json','team-state.json')
 updates[ref]=new;checks.append({'workspace':w['id'],'ref':ref,'before':parent,'after':new,'changed':sorted(changed),'allAuthorContentMediaAndGraphsExact':True})
assert m.refs()==before;m.git('push','--atomic','origin',*[sha+':'+ref for ref,sha in updates.items()]);after=m.refs();assert all(after[ref]==sha for ref,sha in updates.items())and all(after.get(ref)==sha for ref,sha in before.items()if ref not in updates)
r.write(r.OUT/'runtime-sync.json',{'updates':checks,'allAuthorContentMediaAndGraphsExact':True,'atomic':True,'force':False});pub['contentReleaseOtherAuthorsUnchanged']=pub.pop('otherAuthorsUnchanged');pub['otherAuthorContentExact']=True;pub['runtimeSync']=checks;pub['refsAfter']=after;r.write(r.OUT/'publication.json',pub);print(json.dumps({'updatedCompatibleRuntimes':len(updates),'allAuthorContentMediaAndGraphsExact':True}))
