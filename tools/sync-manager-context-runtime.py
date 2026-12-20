"""Sync only compatible optional context-link UI, preserving every author payload."""
import importlib.util,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]

def main():
    s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-narrative-blocks.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
    s=importlib.util.spec_from_file_location('runtime',ROOT/'tools/publish-needs-stay.py');n=importlib.util.module_from_spec(s);s.loader.exec_module(n)
    m=r.m;before=m.refs();release=r.read(r.locations('block7-evening-r02')[0]/'publication.json')
    assert before==release['refsAfter'],'Fresh edits must be reconciled'
    baseline=r.read(r.locations('block5-friends-r02')[0]/'refs-before.json')['refs/heads/main']
    paths=['editor.js',r.PREFIX+'editor.js'];updates={};checks=[]
    for workspace in r.read(ROOT/'workspace-registry.json')['workspaces']:
        ref='refs/heads/'+workspace['ref'];parent=before[ref]
        if workspace['id']in ['final','evgeniiz']:
            assert all(m.git('rev-parse',parent+':'+p)==m.git('hash-object',str(ROOT/p))for p in paths);continue
        m.git('fetch','origin',workspace['ref'])
        assert all(m.git('rev-parse',parent+':'+p)==m.git('rev-parse',baseline+':'+p)for p in paths),'Independent runtime changes: reconcile'
        overrides={p:(ROOT/p).read_bytes().replace(b'\r\n',b'\n')for p in paths}
        for p in ['index.html',r.PREFIX+'index.html']:
            text=m.git('show',parent+':'+p);overrides[p]=re.sub(rb'(?<![\w-])editor\.js\?v=[^"\s]+',b'editor.js?v=0.38-context1',text)
        commit=n.custom_commit(parent,overrides,'Sync optional manager context link; preserve author content',release['main'])
        changed=set(m.git('diff-tree','--no-commit-id','--name-only','-r',parent,commit).decode().splitlines());assert changed<=set(overrides)
        assert not m.git('diff',parent,commit,'--','presentation-edits.json','workspaces','team','media','content','workspace-registry.json','team-state.json','brand-public.js','brand-manager.js','story-public.js')
        updates[ref]=commit;checks.append({'workspace':workspace['id'],'before':parent,'after':commit,'changed':sorted(changed),'allAuthorContentMediaAndGraphsExact':True})
    assert m.refs()==before;m.git('push','--atomic','origin',*[sha+':'+ref for ref,sha in updates.items()]);after=m.refs()
    assert all(after[ref]==sha for ref,sha in updates.items())and all(after.get(ref)==sha for ref,sha in before.items()if ref not in updates)
    r.write(ROOT/'outputs/blocks-five-seven-2026-12-20/runtime-sync.json',{'updates':checks,'allAuthorContentMediaAndGraphsExact':True,'atomic':True,'force':False})
    release['contentReleaseOtherAuthorsUnchanged']=release.pop('otherAuthorsUnchanged');release['otherAuthorContentExact']=True;release['runtimeSync']=checks;release['refsAfter']=after
    r.write(r.locations('block7-evening-r02')[0]/'publication.json',release);print(json.dumps({'compatibleRuntimeCopies':len(checks),'authorContentUnchanged':True}))

if __name__=='__main__':main()
