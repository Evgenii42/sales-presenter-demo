"""Publish the reviewed CSS-only intrinsic-ratio correction, using an isolated index."""
import importlib.util,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-apartment-r03.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
OUT=ROOT/'outputs/main-video-bands-2026-12-21';P=m.P
def main():
 refs=m.fresh();qa=json.loads((OUT/'local-checks.json').read_bytes());assert len(qa['checks'])>=28 and not qa['errors'] and all(x['ok']for x in qa['checks'])
 assert json.loads((OUT/'gemma-response.json').read_bytes())['choices'][0]['message']['content'].strip()
 for name in ['index.html','client.html']:
  p=ROOT/P/name;t=p.read_text('utf8');t,n=re.subn(r'editor.css\?v=[^"\s]+','editor.css?v=0.41-intrinsic-video1',t);assert n==1;p.write_text(t,'utf8')
 subprocess.run(['node','tools/build.mjs'],cwd=ROOT,check=True)
 paths=[pre+f for pre in ['',P]for f in ['editor.css','index.html','client.html']]
 paths+=['tools/publish-video-frame-fix.py']+[p.relative_to(ROOT).as_posix()for p in (ROOT/'openspec/changes/video-framing-without-bands').rglob('*')if p.is_file()]
 paths += ['outputs/main-video-bands-2026-12-21/'+x for x in ['README.md','gemma-request.json','gemma-response.json','gemma-disposition.md','local-checks.json','geometry.json','source-bands-audit.json','legacy-source.json','check-video-bands.cjs']]
 commit=m.create(refs['refs/heads/main'],paths,{},'Remove artificial video side bands without cropping')
 changed=set(m.m.git('diff-tree','--no-commit-id','--name-only','-r',refs['refs/heads/main'],commit).decode().splitlines());assert changed<=set(paths)
 for protected in ['presentation-edits.json',P+'presentation-edits.json','workspaces',P+'workspaces','team','media',P+'media','content',P+'content','workspace-registry.json','team-state.json']:
  assert not m.m.git('diff',refs['refs/heads/main'],commit,'--',protected),protected
 assert m.fresh()==refs
 m.m.git('push','origin',commit+':refs/heads/main');after=m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main')
 (OUT/'publication.json').write_text(json.dumps({'main':commit,'before':refs,'after':after,'authorRefsUnchanged':True,'authoredDataUnchanged':True,'force':False},indent=2)+'\n','utf8')
 m.m.git('update-ref','refs/heads/codex/video-framing-2026-12-21',commit);print(json.dumps({'main':commit,'authorRefsUnchanged':True}))
if __name__=='__main__':main()
