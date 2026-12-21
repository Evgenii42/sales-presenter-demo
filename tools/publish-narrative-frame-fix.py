"""Fix inherited movie clipping in all active runtimes without changing any content."""
import importlib.util,json,pathlib,re,os,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]

def main():
    s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-narrative-blocks.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
    s=importlib.util.spec_from_file_location('runtime',ROOT/'tools/publish-needs-stay.py');n=importlib.util.module_from_spec(s);s.loader.exec_module(n)
    m=r.m;out=ROOT/'outputs/blocks-five-seven-2026-12-20';before=m.refs();baseline=before['refs/heads/main'];modules=['editor.css',r.PREFIX+'editor.css'];extras=['tools/publish-narrative-frame-fix.py','tools/sync-manager-context-runtime.py','tools/check-final-narrative-route.cjs']
    qa=r.read(out/'local-final-route-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
    for p in (ROOT/'openspec/changes/complete-blocks-five-seven').rglob('*'):
        if p.is_file():extras.append(p.relative_to(ROOT).as_posix())
    extras.extend((out/x).relative_to(ROOT).as_posix()for x in ['local-final-route-checks.json','local-final-route-paths.json','runtime-sync.json','final-preservation.json','video-geometry-debug.json'])
    updates={};checks=[]
    def create(parent,override,second=None):
        with tempfile.TemporaryDirectory(prefix='samolet-frame-index-')as directory:
            env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(directory)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
            m.git('read-tree',parent,env=env);rows=[]
            for path,content in override.items():
                blob=m.git('hash-object','-w','--stdin',data=content).decode().strip();rows.append(('100644 '+blob+'\t'+path+'\n').encode())
            m.git('update-index','--index-info',data=b''.join(rows),env=env);tree=m.git('write-tree',env=env).decode().strip();args=['commit-tree',tree,'-p',parent]
            if second:args+=['-p',second]
            return m.git(*args,'-m','Fit complete inherited films and captions; preserve authored content',env=env).decode().strip()
    for w in r.read(ROOT/'workspace-registry.json')['workspaces']:
        ref='refs/heads/'+w['ref'];parent=before[ref]
        assert all(m.git('rev-parse',parent+':'+p)==m.git('rev-parse',baseline+':'+p)for p in modules),'Independent CSS change: reconcile'
        override={p:(ROOT/p).read_bytes().replace(b'\r\n',b'\n')for p in modules}
        for p in ['index.html','client.html',r.PREFIX+'index.html',r.PREFIX+'client.html']:
            text=m.git('show',parent+':'+p);override[p]=re.sub(rb'(?<![\w-])editor\.css\?v=[^"\s]+',b'editor.css?v=0.38-whole-video1',text)
        if w['id']in ['final','evgeniiz']:
            override.update({p:(ROOT/p).read_bytes().replace(b'\r\n',b'\n')for p in extras})
        commit=create(parent,override,updates.get('refs/heads/main')if ref!='refs/heads/main'else None)
        changed=set(m.git('diff-tree','--no-commit-id','--name-only','-r',parent,commit).decode().splitlines());assert changed<=set(override)
        assert not m.git('diff',parent,commit,'--','presentation-edits.json','workspaces','team','media','content','workspace-registry.json','team-state.json','brand-public.js','brand-manager.js','story-public.js','manager.js','route-graph.js','video-chapters-data.js','video-review-data.json')
        updates[ref]=commit;checks.append({'workspace':w['id'],'before':parent,'after':commit,'changed':sorted(changed),'allAuthorContentMediaAndGraphsExact':True})
    assert m.refs()==before;m.git('push','--atomic','origin',*[sha+':'+ref for ref,sha in updates.items()]);after=m.refs()
    assert all(after[ref]==sha for ref,sha in updates.items())and all(after.get(ref)==sha for ref,sha in before.items()if ref not in updates)
    r.old.advance(after['refs/heads/main'],before['refs/heads/main'])
    for p in ['index.html','client.html',r.PREFIX+'index.html',r.PREFIX+'client.html']:(ROOT/p).write_bytes(m.git('show',after['refs/heads/main']+':'+p))
    r.write(out/'frame-fix-publication.json',{'updates':checks,'allAuthorContentMediaAndGraphsExact':True,'atomic':True,'force':False,'refsAfter':after})
    print(json.dumps({'updatedRuntimes':len(checks),'main':after['refs/heads/main'],'author':after[r.AUTHOR],'authorContentUnchanged':True}))

if __name__=='__main__':main()
