"""Promote a frozen author document, without resetting any author's ref or baseline."""
import argparse, hashlib, importlib.util, json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location('release', ROOT/'tools/publish-video-review-increment.py')
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
OUT = ROOT/'outputs/promote-evgenii-2026-12-20'
DOC = 'workspaces/evgeniiz/presentation-edits.json'
PREFIX = m.PREFIX
CHANGE = ROOT/'openspec/changes/promote-evgenii-main'

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(ref, path): return m.git('show', ref+':'+path)
def owned():
    return ['presentation-edits.json', PREFIX+'presentation-edits.json', 'tools/promote-evgenii-main.py',
        'tools/check-promoted-main.cjs', 'tools/review-promotion-room-replan.py'] + sorted(
        p.relative_to(ROOT).as_posix() for folder in [CHANGE, OUT] for p in folder.rglob('*')
        if p.is_file() and p.name not in ['publication.json', 'public-checks.json', 'public-checks.jpg'])

def prepare():
    refs = m.refs()
    for ref, commit in refs.items():
        if ref in ['refs/heads/main', m.AUTHOR]: m.git('fetch', 'origin', ref)
    assert m.git('rev-parse', 'HEAD').decode().strip() == refs['refs/heads/main']
    OUT.mkdir(parents=True, exist_ok=True)
    source = blob(refs[m.AUTHOR], DOC)
    previous = blob(refs['refs/heads/main'], 'presentation-edits.json')
    assert (ROOT/'presentation-edits.json').read_bytes() == previous, 'Uncommitted final edits: reconcile first'
    author = json.loads(source); final = json.loads(previous)
    paths = sorted(set(re.findall(r'media/editor/[^\s"<>\\]+', source.decode())))
    media = []
    for p in paths:
        a = blob(refs[m.AUTHOR], p); b = blob(refs['refs/heads/main'], p)
        assert a == b, 'Media missing or different in main: '+p
        media.append({'path': p, 'bytes': len(a), 'sha256': sha(a)})
    (OUT/'previous-final.json').write_bytes(previous)
    (OUT/'source-evgenii.json').write_bytes(source)
    m.write(OUT/'plan.json', {'refs': refs, 'sourceRevision': author['revision'], 'sourceSha256': sha(source),
        'previousFinalSha256': sha(previous), 'records': len(author['scenes']), 'previousRecords': len(final['scenes']),
        'media': media, 'changedRecords': sorted(k for k in author['scenes'].keys()|final['scenes'].keys()
            if author['scenes'].get(k) != final['scenes'].get(k)), 'exactCopy': True})
    for p in ['presentation-edits.json', PREFIX+'presentation-edits.json']: (ROOT/p).write_bytes(source)
    print(json.dumps({'records': len(author['scenes']), 'media': len(media), 'exactCopy': True}))

def verify():
    plan = m.read(OUT/'plan.json'); source = (OUT/'source-evgenii.json').read_bytes()
    assert m.refs() == plan['refs'], 'New remote edits: reconcile first'
    assert sha(source) == plan['sourceSha256']
    assert blob(plan['refs'][m.AUTHOR], DOC) == source
    assert (ROOT/'presentation-edits.json').read_bytes() == (ROOT/PREFIX/'presentation-edits.json').read_bytes() == source
    qa = m.read(OUT/'local-checks.json'); assert not qa['errors'] and all(c['ok'] for c in qa['checks'])
    assert m.read(OUT/'gemma-response.json')['choices'][0]['message']['content'].strip()
    assert not m.git('diff', '--cached', '--name-only').strip(), 'Unrelated staged changes'
    print('Exact author copy, current refs, local checks and first Gemma verified')

def publish():
    verify(); plan = m.read(OUT/'plan.json'); refs = plan['refs']; paths = owned()
    main = m.create(refs['refs/heads/main'], paths, 'Promote Evgenii narrative presentation to main')
    changed = set(m.git('diff-tree', '--no-commit-id', '--name-only', '-r', refs['refs/heads/main'], main).decode().splitlines())
    assert changed <= set(paths)
    for p in ['workspaces', 'team', 'workspace-registry.json', 'team-state.json', 'media']:
        assert not m.git('diff', refs['refs/heads/main'], main, '--', p), p
    assert blob(main, 'presentation-edits.json') == blob(refs[m.AUTHOR], DOC)
    assert m.refs() == refs
    m.git('push', 'origin', main+':refs/heads/main')
    after = m.refs(); assert after['refs/heads/main'] == main
    assert all(v == after.get(k) for k,v in refs.items() if k != 'refs/heads/main')
    branch = m.git('symbolic-ref', '-q', 'HEAD').decode().strip(); assert branch.startswith('refs/heads/codex/')
    m.git('update-ref', branch, main, refs['refs/heads/main']); m.git('reset', '--mixed', main)
    m.write(OUT/'publication.json', {'main': main, 'source': refs[m.AUTHOR], 'exactCopy': True,
        'otherAuthorsUnchanged': True, 'force': False, 'before': refs, 'after': after, 'paths': sorted(changed)})
    print(json.dumps({'main': main, 'source': refs[m.AUTHOR], 'otherAuthorsUnchanged': True}))

def record():
    release=m.read(OUT/'publication.json'); refs=m.refs()
    assert refs==release['after'], 'New edits after release; reconcile first'
    qa=m.read(OUT/'public-checks.json'); assert not qa['errors'] and all(x['ok'] for x in qa['checks'])
    assert all(x['ok'] for x in m.read(OUT/'public-media-checks.json'))
    paths=['tools/promote-evgenii-main.py', 'openspec/changes/promote-evgenii-main/tasks.md'] + [
        (OUT/n).relative_to(ROOT).as_posix() for n in ['REPORT.md','publication.json','public-checks.json',
        'public-media-checks.json','public-final-route-paths.json','public-infrastructure-two-paths.json',
        'public-environment-four-paths.json']]
    paths += [p.relative_to(ROOT).as_posix() for p in OUT.glob('public-initial-*.json')]
    main=m.create(refs['refs/heads/main'], paths, 'Record public acceptance of the promoted main presentation')
    for p in ['presentation-edits.json','workspaces','media','team','workspace-registry.json','index.html']:
        assert not m.git('diff', refs['refs/heads/main'],main,'--',p)
    assert m.refs()==refs
    m.git('push','origin',main+':refs/heads/main')
    after=m.refs(); assert after['refs/heads/main']==main
    assert all(v==after.get(k) for k,v in refs.items() if k!='refs/heads/main')
    branch=m.git('symbolic-ref','-q','HEAD').decode().strip()
    m.git('update-ref',branch,main,refs['refs/heads/main']);m.git('reset','--mixed',main)
    m.write(OUT/'acceptance-publication.json', {'main':main,'contentUnchanged':True,'publicChecks':len(qa['checks']),
        'exactPublicFiles':len(m.read(OUT/'public-media-checks.json')),'otherAuthorsUnchanged':True})
    print(json.dumps({'main':main,'metadataOnly':True}))

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['prepare','verify','publish','record'])
    globals()[p.parse_args().mode]()
