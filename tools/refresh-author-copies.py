"""One-shot, guarded refresh of explicitly requested workspaces from frozen main.

No credentials are read by this tool. Git uses the existing credential manager.
Author commits retain their old head as a parent; the multi-ref push is atomic.
"""
import argparse, datetime, hashlib, json, os, pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/author-refresh-2026-12-19'
IDS = ['nikitas', 'evgeniiz', 'zhanna']
PREFIX = 'outputs/eco-bunino-hugo/static/'

def git(*args, data=None, env=None):
    result = subprocess.run(['git', *args], cwd=ROOT, input=data, capture_output=True,
                            env=env, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', 'replace').strip())
    return result.stdout

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))

def read(path):
    return json.loads(path.read_bytes())

def snapshot(sha, path):
    return git('show', sha + ':' + path)

def refs():
    return {ref: sha for sha, ref in (line.split() for line in git(
        'ls-remote', 'origin', 'refs/heads/main', 'refs/heads/codex/edit/*'
    ).decode().splitlines())}

def guard(plan):
    current = refs()
    for ref in ['refs/heads/main', *('refs/heads/codex/edit/' + i for i in IDS)]:
        if current.get(ref) != plan['refsBefore'].get(ref):
            raise RuntimeError('Ref changed; create a fresh plan instead of overwriting: ' + ref)

def plan():
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / 'plan.json').exists():
        raise RuntimeError('Plan already exists; preserve the evidence and use a new dated package')
    before = refs()
    main = before['refs/heads/main']
    assert git('rev-parse', 'HEAD').decode().strip() == main, 'Refresh local main before planning'
    registry = json.loads(snapshot(main, 'workspace-registry.json'))
    assert not any(w['id'] == 'zhanna' for w in registry['workspaces']), 'Zhanna already registered'
    assert 'refs/heads/codex/edit/zhanna' not in before, 'Existing unregistered branch needs inspection'
    for ident in IDS[:2]:
        author = next(w for w in registry['workspaces'] if w['id'] == ident)
        assert author['ref'] == 'codex/edit/' + ident
        for path in [author['path'], author['basePath']]:
            json.loads(snapshot(before['refs/heads/' + author['ref']], path))
    registry['workspaces'].append({'id': 'zhanna', 'title': 'Жанна', 'ref': 'codex/edit/zhanna',
                                  'path': 'workspaces/zhanna/presentation-edits.json',
                                  'basePath': 'workspaces/zhanna/base.json'})
    source = snapshot(main, 'presentation-edits.json')
    assert json.loads((ROOT / 'presentation-edits.json').read_bytes()) == json.loads(source)
    tree = {}
    for line in git('ls-tree', '-r', '-z', main).split(b'\0'):
        if line:
            attrs, path = line.split(b'\t', 1)
            tree[path.decode('utf-8')] = attrs.decode().split()[2]
    media = sorted({image['src'] for record in json.loads(source)['scenes'].values()
                    for image in record.get('images', {}).values()})
    assert all(path.startswith('media/') and path in tree for path in media), 'Missing source media'
    state = json.loads(snapshot(main, 'team-state.json')) if 'team-state.json' in tree else {'schemaVersion': 1, 'receipts': {}}
    assert state['schemaVersion'] == 1 and isinstance(state['receipts'], dict)
    value = {'main': main, 'revision': json.loads(source)['revision'], 'refsBefore': before,
             'sourceSha256': hashlib.sha256(source).hexdigest(), 'registry': registry,
             'stateBefore': state, 'mediaBlobs': {p: tree[p] for p in media},
             'createdAt': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (OUT / 'source.json').write_bytes(source)
    write(OUT / 'plan.json', value)
    print(json.dumps({'main': main, 'revision': value['revision'], 'targets': IDS, 'media': len(media)}))

def author_commit(plan, ident, source):
    changes = {f'workspaces/{ident}/presentation-edits.json': source,
               f'workspaces/{ident}/base.json': source,
               'workspace-registry.json': encoded(plan['registry'])}
    changes.update({PREFIX + p: b for p, b in list(changes.items())})
    with tempfile.TemporaryDirectory(prefix='presenter-author-index-') as temp:
        env = dict(os.environ, GIT_INDEX_FILE=str(pathlib.Path(temp) / 'index'),
                   GIT_AUTHOR_NAME='Codex', GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',
                   GIT_COMMITTER_NAME='Codex', GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
        git('read-tree', plan['main'], env=env)
        for path, data in changes.items():
            blob = git('hash-object', '-w', '--stdin', data=data).decode().strip()
            git('update-index', '--add', '--cacheinfo', '100644,' + blob + ',' + path, env=env)
        tree = git('write-tree', env=env).decode().strip()
        old = plan['refsBefore'].get('refs/heads/codex/edit/' + ident)
        parents = [old, plan['main']] if old and old != plan['main'] else [plan['main']]
        args = ['commit-tree', tree]
        for parent in parents:
            args += ['-p', parent]
        sha = git(*args, '-m', 'Refresh ' + ident + ' workspace from agreed final presentation', env=env).decode().strip()
        return {'id': ident, 'ref': 'refs/heads/codex/edit/' + ident, 'before': old, 'after': sha,
                'parents': parents, 'tree': tree}

def prepare():
    plan = read(OUT / 'plan.json')
    guard(plan)
    if (OUT / 'prepared.json').exists():
        raise RuntimeError('Prepared commits already exist; do not generate a second set')
    review = read(OUT / 'gemma-response.json')
    assert review['choices'][0]['finish_reason'] == 'stop', 'Complete first Gemma review before preparing'
    source = (OUT / 'source.json').read_bytes()
    assert hashlib.sha256(source).hexdigest() == plan['sourceSha256']
    assert (ROOT / 'presentation-edits.json').read_bytes().replace(b'\r\n', b'\n') == source.replace(b'\r\n', b'\n')
    authors = [author_commit(plan, ident, source) for ident in IDS]
    state = json.loads(json.dumps(plan['stateBefore']))
    for author in authors:
        state['receipts'][author['id']] = {'sourceSha': author['after'], 'acceptedAt': plan['createdAt']}
    changes = {'workspace-registry.json': encoded(plan['registry']), 'team-state.json': encoded(state)}
    for ident in IDS:
        changes.update({f'workspaces/{ident}/presentation-edits.json': source,
                        f'workspaces/{ident}/base.json': source,
                        f'team/accepted/{ident}.json': source})
    changes.update({PREFIX + p: b for p, b in list(changes.items())})
    for path, data in changes.items():
        dest = ROOT / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    write(OUT / 'prepared.json', {'main': plan['main'], 'authors': authors, 'changedPaths': sorted(changes),
                                'fileSha256': {p: hashlib.sha256(b.replace(b'\r\n', b'\n')).hexdigest() for p, b in changes.items()}})
    print(json.dumps({'prepared': authors, 'mainPaths': len(changes)}))

def verify():
    plan, prepared = read(OUT / 'plan.json'), read(OUT / 'prepared.json')
    source = json.loads((OUT / 'source.json').read_bytes())
    checks = []
    def check(name, passed):
        checks.append({'name': name, 'ok': passed})
        if not passed:
            raise RuntimeError(name)
    for author in prepared['authors']:
        sha, ident = author['after'], author['id']
        for path in [f'workspaces/{ident}/presentation-edits.json', f'workspaces/{ident}/base.json', 'presentation-edits.json']:
            check(ident + ' prepared content equals final: ' + path, json.loads(snapshot(sha, path)) == source)
        for path in [f'workspaces/{ident}/presentation-edits.json', f'workspaces/{ident}/base.json', f'team/accepted/{ident}.json']:
            check(ident + ' deployed snapshot/baseline: ' + path, json.loads((ROOT / path).read_bytes()) == source)
        parents = git('show', '-s', '--format=%P', sha).decode().split()
        check(ident + ' retains prior history and frozen main', parents == author['parents'])
        check(ident + ' every referenced media blob equals main', all(
            git('rev-parse', sha + ':' + path).decode().strip() == blob for path, blob in plan['mediaBlobs'].items()))
        check(ident + ' accepted receipt references the prepared head', read(ROOT / 'team-state.json')['receipts'][ident]['sourceSha'] == sha)
    check('Final presentation is unchanged', json.loads((ROOT / 'presentation-edits.json').read_bytes()) == source)
    for path in ['workspaces/marial/presentation-edits.json', 'workspaces/marial/base.json']:
        check('Maria fallback remains exact: ' + path,
              (ROOT / path).read_bytes().replace(b'\r\n', b'\n') == snapshot(plan['main'], path).replace(b'\r\n', b'\n'))
    check('Registry preserves all existing authors and adds only Zhanna', read(ROOT / 'workspace-registry.json') == plan['registry'])
    write(OUT / 'candidate-checks.json', {'checks': checks, 'errors': []})
    print(json.dumps({'passed': len(checks), 'errors': []}))

def publish():
    plan, prepared = read(OUT / 'plan.json'), read(OUT / 'prepared.json')
    guard(plan)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert git('show', '-s', '--format=%P', head).decode().split() == [plan['main']], 'Main must append to frozen main'
    assert json.loads(snapshot(head, 'presentation-edits.json')) == json.loads((OUT / 'source.json').read_bytes())
    for path, digest in prepared['fileSha256'].items():
        assert hashlib.sha256(snapshot(head, path).replace(b'\r\n', b'\n')).hexdigest() == digest, 'Uncommitted or altered refresh file: ' + path
    verify()
    result = git('push', '--atomic', 'origin', 'HEAD:refs/heads/main',
                 *(author['after'] + ':' + author['ref'] for author in prepared['authors']))
    after = refs()
    assert after['refs/heads/main'] == head
    assert all(after[a['ref']] == a['after'] for a in prepared['authors'])
    write(OUT / 'publication.json', {'main': head, 'authors': prepared['authors'], 'refsAfter': after,
                                   'atomic': True, 'force': False,
                                   'mariaUnchanged': after.get('refs/heads/codex/edit/marial') == plan['refsBefore'].get('refs/heads/codex/edit/marial')})
    print(json.dumps({'main': head, 'atomic': True, 'force': False, 'authors': [a['id'] for a in prepared['authors']]}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['plan', 'prepare', 'verify', 'publish'])
    globals()[parser.parse_args().mode]()
