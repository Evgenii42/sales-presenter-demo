"""Promote the frozen Friday showcase, preserve Evgenii, atomically refresh editor refs.

Uses isolated Git indexes and immutable blobs. Never resets or stages the working tree.
"""
import argparse, copy, datetime, hashlib, json, os, pathlib, subprocess, tempfile, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/friday-main-sync-2026-12-21'
P = 'outputs/eco-bunino-hugo/static/'
ARCHIVE = 'evgeniiz-archive-2026-12-21'
AREF = 'refs/heads/codex/edit/' + ARCHIVE
CHANGE = ROOT / 'openspec/changes/promote-friday-and-sync'

def git(*args, data=None, env=None):
    r = subprocess.run(['git', *args], cwd=ROOT, input=data, capture_output=True, env=env)
    if r.returncode:
        raise RuntimeError(r.stderr.decode('utf-8', 'replace'))
    return r.stdout

def refs():
    return {ref: sha for sha, ref in (line.split() for line in git(
        'ls-remote', 'origin', 'refs/heads/main', 'refs/heads/codex/edit/*').decode().splitlines())}

def blob(ref, path): return git('show', ref + ':' + path)
def encoded(value): return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
def digest(data): return hashlib.sha256(data).hexdigest()
def read(name): return json.loads((OUT / name).read_bytes())
def save(name, value):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))

def tree(ref):
    result = {}
    for row in git('ls-tree', '-r', '-z', ref).split(b'\0'):
        if row:
            attrs, path = row.split(b'\t', 1)
            mode, kind, sha = attrs.decode().split()
            result[path.decode('utf-8')] = (mode, sha)
    return result

def media_refs(value):
    result = set()
    if isinstance(value, dict):
        for item in value.values(): result |= media_refs(item)
    elif isinstance(value, list):
        for item in value: result |= media_refs(item)
    elif isinstance(value, str) and value.startswith(('media/', 'content/')) and '\n' not in value and ' ' not in value:
        path = value.split('?', 1)[0].split('#', 1)[0]
        if pathlib.PurePosixPath(path).suffix.lower() in ['.webm','.mp4','.webp','.png','.jpg','.jpeg','.svg','.avif']:
            assert '..' not in path.split('/')
            result.add(path)
    return result

def changed(old, new):
    return set(git('diff', '--name-only', old, new).decode().splitlines())

def make_commit(base, parents, changes, message):
    with tempfile.TemporaryDirectory(prefix='friday-sync-index-') as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(pathlib.Path(tmp) / 'index'),
                   GIT_AUTHOR_NAME='Codex', GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',
                   GIT_COMMITTER_NAME='Codex', GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
        git('read-tree', base, env=env)
        rows = []
        for path, value in sorted(changes.items()):
            if isinstance(value, bytes):
                mode, sha = '100644', git('hash-object', '-w', '--stdin', data=value).decode().strip()
            else: mode, sha = value
            rows.append(f'{mode} {sha}\t{path}\n'.encode('utf-8'))
        git('update-index', '--index-info', data=b''.join(rows), env=env)
        new_tree = git('write-tree', env=env).decode().strip()
        args = ['commit-tree', new_tree]
        for parent in dict.fromkeys(parents): args += ['-p', parent]
        return git(*args, '-m', message, env=env).decode().strip()

def mirrors(changes):
    return changes | {P + path: value for path, value in changes.items()}

def plan():
    OUT.mkdir(parents=True, exist_ok=True)
    assert not (OUT / 'plan.json').exists(), 'Keep existing evidence; do not overwrite a plan'
    before = refs()
    assert AREF not in before
    for ref, sha in before.items():
        if subprocess.run(['git','cat-file','-e',sha+'^{commit}'],cwd=ROOT,capture_output=True).returncode:
            git('fetch', '--no-tags', 'origin', ref)
    main = before['refs/heads/main']
    friday = before['refs/heads/codex/edit/friday-789']
    evgenii = before['refs/heads/codex/edit/evgeniiz']
    source = blob(friday, 'workspaces/friday-789/presentation-edits.json')
    archive = blob(evgenii, 'workspaces/evgeniiz/presentation-edits.json')
    registry = json.loads(blob(main, 'workspace-registry.json'))
    assert not any(w['id'] == ARCHIVE for w in registry['workspaces'])
    active = {w['id'] for w in registry['workspaces'] if w['id'] != 'final'}
    targets = sorted(ref.removeprefix('refs/heads/codex/edit/') for ref in before if ref.startswith('refs/heads/codex/edit/'))
    assert set(targets) == active | {'editor-1','editor-2'}, 'Inspect unrecognized editor/archive branches before syncing'
    registry['workspaces'].append({'id':ARCHIVE,'title':'Евгений — архив до синхронизации 21.12',
        'ref':'codex/edit/'+ARCHIVE,'path':f'workspaces/{ARCHIVE}/presentation-edits.json',
        'basePath':f'workspaces/{ARCHIVE}/base.json'})
    main_tree, friday_tree, archive_tree = tree(main), tree(friday), tree(evgenii)
    source_media, archive_media = media_refs(json.loads(source)), media_refs(json.loads(archive))
    assert source_media and archive_media
    assert source_media <= friday_tree.keys(), source_media - friday_tree.keys()
    assert archive_media <= archive_tree.keys(), archive_media - archive_tree.keys()
    catalog = json.loads(blob(main, 'content/video-chapters.json'))['chapters']
    missing_chapters = []
    old_catalog = json.loads(blob(evgenii, 'content/video-chapters.json'))['chapters']
    for path in archive_media:
        if path.endswith('.webm') and path in old_catalog:
            assert path not in catalog or catalog[path] == old_catalog[path], 'Conflicting archived chapter definition'
            if path not in catalog: missing_chapters.append(path)
    (OUT / 'source.private.json').write_bytes(source)
    (OUT / 'archive.private.json').write_bytes(archive)
    save('registry.json', registry)
    save('plan.json', {'before':before,'main':main,'friday':friday,'evgenii':evgenii,'targets':targets,
        'active':sorted(active),'archiveId':ARCHIVE,'archiveRef':AREF,
        'sourceRevision':json.loads(source)['revision'],'archiveRevision':json.loads(archive)['revision'],
        'sourceSha256':digest(source),'archiveSha256':digest(archive),
        'sourceRecords':len(json.loads(source)['scenes']),'archiveRecords':len(json.loads(archive)['scenes']),
        'sourceMedia':{path:friday_tree[path] for path in sorted(source_media)},
        'archiveMedia':{path:archive_tree[path] for path in sorted(archive_media)},
        'mediaOverrides':[path for path in sorted(source_media) if main_tree.get(path) != friday_tree[path]],
        'archivedChaptersToAdd':missing_chapters,'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    print('Frozen Friday source; targets:',targets,'archive records:',len(json.loads(archive)['scenes']),
          'media:',len(source_media),len(archive_media))

def review():
    p = read('plan.json')
    prompt = '''First model reviewer: local Gemma. Review the explicit user-authorized operation: promote the latest immutable Friday+7,8,9 snapshot to main, then synchronize ALL editor content branches, and preserve the original Evgenii experimental story in a separate registered archive with its own URL. No video/runtime edits. Exact Friday document bytes become main, seven editor documents, baselines, and accepted snapshots. Old heads stay ancestors (no reset/force). Archive branch starts from old Evgenii tree and parent, with exact old document in a new isolated workspace id; original media, previous baseline, scripts and history remain in its tree/history. Its own new baseline/accepted snapshot equals its archived document, so merely adding archive cannot inject old content into the next team merge. Main caches register the archive. Media verified by immutable Git blobs, old/new catalogs must retain archived chapters. Every editor commit uses current main runtime/assets, parents old editor and frozen main; main release receipts point to the exact new editor commits. Atomic multi-ref push includes new archive and main; all remote heads rechecked immediately before push, unrelated refs untouched. Temporary Git indexes avoid dirty working-tree leakage. Public Pages and manager/client checks follow, no tokens or local drafts included. Browser-local unpublished drafts cannot be copied from other machines; runtime's existing changed-base recovery archives them instead of silently publishing them. Find concrete blocking risks, do not claim independent media/browser verification. <=300 words.\n'''
    req = {'model':'gemma4-local-review','messages':[{'role':'user','content':prompt+json.dumps({k:p[k] for k in ['targets','sourceRevision','archiveRevision','sourceRecords','archiveRecords','mediaOverrides','archivedChaptersToAdd']})}],
           'temperature':0.1,'max_tokens':1000,'chat_template_kwargs':{'enable_thinking':False}}
    save('gemma-request.private.json',req)
    with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',
            data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=180) as r:
        response=json.load(r)
    save('gemma-response.json',response)
    print(response['choices'][0]['message']['content'])

def prepare():
    p = read('plan.json')
    assert refs() == p['before'], 'Concurrent edit: reconcile from fresh refs without force'
    assert not (OUT/'prepared.json').exists()
    assert read('gemma-response.json')['choices'][0]['message']['content'].strip()
    assert (OUT/'gemma-disposition.md').is_file()
    source=(OUT/'source.private.json').read_bytes();archive=(OUT/'archive.private.json').read_bytes()
    assert digest(source)==p['sourceSha256'] and digest(archive)==p['archiveSha256']
    registry=encoded(read('registry.json'));main=p['main'];ev=p['evgenii']
    audit=encoded({'schemaVersion':1,'kind':'preserved-author-story','sourceRef':'codex/edit/evgeniiz',
        'sourceCommit':ev,'sourcePath':'workspaces/evgeniiz/presentation-edits.json',
        'revision':p['archiveRevision'],'sha256':p['archiveSha256'],'archivedAt':p['createdAt'],
        'reason':'Preserve experimental films and apartment stories before Friday content synchronization.'})
    archive_changes=mirrors({f'workspaces/{ARCHIVE}/presentation-edits.json':archive,
        f'workspaces/{ARCHIVE}/base.json':archive,f'workspaces/{ARCHIVE}/archive.json':audit,
        'workspace-registry.json':registry})
    archived=make_commit(ev,[ev],archive_changes,'Preserve Evgenii experimental story before agreed Friday synchronization')
    common=mirrors({'presentation-edits.json':source,'workspace-registry.json':registry,
        f'workspaces/{ARCHIVE}/presentation-edits.json':archive,f'workspaces/{ARCHIVE}/base.json':archive,
        f'workspaces/{ARCHIVE}/archive.json':audit,f'team/accepted/{ARCHIVE}.json':archive})
    for path in p['mediaOverrides']:
        common[path]=tuple(p['sourceMedia'][path]);common[P+path]=tuple(p['sourceMedia'][path])
    if p['archivedChaptersToAdd']:
        catalog=json.loads(blob(main,'content/video-chapters.json'))
        old=json.loads(blob(ev,'content/video-chapters.json'))['chapters']
        for path in p['archivedChaptersToAdd']:catalog['chapters'][path]=old[path]
        common |= mirrors({'content/video-chapters.json':encoded(catalog),
            'video-chapters-data.js':('window.PresenterVideoChapterData='+json.dumps(catalog['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode('utf-8')})
    authors=[]
    for ident in p['targets']:
        ref='refs/heads/codex/edit/'+ident;old=p['before'][ref]
        changes=common | mirrors({f'workspaces/{ident}/presentation-edits.json':source,
            f'workspaces/{ident}/base.json':source,f'team/accepted/{ident}.json':source})
        commit=make_commit(main,[old,main],changes,'Synchronize '+ident+' with approved Friday plus blocks 7–9')
        authors.append({'id':ident,'ref':ref,'before':old,'after':commit,'paths':sorted(changes)})
    state=json.loads(blob(main,'team-state.json'))
    changes=copy.copy(common)
    for a in authors:
        ident=a['id'];changes |= mirrors({f'workspaces/{ident}/presentation-edits.json':source,
            f'workspaces/{ident}/base.json':source,f'team/accepted/{ident}.json':source})
        state['receipts'][ident]={'sourceSha':a['after'],'acceptedAt':p['createdAt']}
    state['receipts'][ARCHIVE]={'sourceSha':archived,'acceptedAt':p['createdAt']}
    changes |= mirrors({'team-state.json':encoded(state)})
    docs=['tools/promote-friday-sync.py','tools/check-friday-main-sync.cjs','docs/handoff/FRIDAY_MAIN_SYNC_2026_12_21.md']
    docs += [path.relative_to(ROOT).as_posix() for path in CHANGE.rglob('*') if path.is_file()]
    for path in docs:changes[path]=(ROOT/path).read_bytes()
    update=('21 декабря, последнее явное поручение владельца: «Пятница + 7, 8, 9» становится основной историей; '
        'все редакторские refs синхронизируются с ее точным снимком. Прежняя экспериментальная история Евгения '
        'сохранена отдельно: workspace evgeniiz-archive-2026-12-21. Активная evgeniiz теперь равна основной. '
        'Навигация, управление и белые плашки сохранены. Актуальный вход: '
        'docs/handoff/FRIDAY_MAIN_SYNC_2026_12_21.md; фактические хэши/проверки — '
        'outputs/friday-main-sync-2026-12-21/. Старые запреты на эту синхронизацию ниже относятся к предыдущим задачам.\n\n').encode('utf-8')
    for path in ['AGENTS.md','docs/handoff/START_HERE.md']:
        changes[path]=update+blob(main,path)
    prepared_main=make_commit(main,[main],changes,'Promote Friday showcase to main and synchronize editors with preserved Evgenii archive')
    expected=p['before'] | {AREF:archived,'refs/heads/main':prepared_main} | {a['ref']:a['after'] for a in authors}
    save('prepared.json',{'main':prepared_main,'authors':authors,'archive':archived,'archivePaths':sorted(archive_changes),
        'mainPaths':sorted(changes),'expectedRefs':expected})
    # Only the explicitly owned deployment data are mirrored for the local browser check.
    for path,value in changes.items():
        if isinstance(value,bytes) and (path.endswith('.json') or path.endswith('video-chapters-data.js')) and not path.startswith('openspec/'):
            destination=ROOT/path;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(value)
    print('Prepared main,',len(authors),'editor commits and preserved archive; HEAD/index unchanged')

def verify():
    p,z=read('plan.json'),read('prepared.json');source=(OUT/'source.private.json').read_bytes();archive=(OUT/'archive.private.json').read_bytes();checks=[]
    def check(name,ok):
        checks.append({'name':name,'ok':bool(ok)})
        assert ok,name
    for commit,old,allow in [(z['main'],p['main'],set(z['mainPaths'])),
            (z['archive'],p['evgenii'],set(z['archivePaths']))]:
        check('exact allowed paths '+commit[:9],changed(old,commit)<=allow)
    for pre in ['',P]:
        check('main exact Friday '+pre,blob(z['main'],pre+'presentation-edits.json')==source)
        check('archive exact Evgenii '+pre,blob(z['main'],pre+f'workspaces/{ARCHIVE}/presentation-edits.json')==archive)
        for ident in p['targets']:
            for suffix in ['presentation-edits.json','base.json']:
                check(ident+' main snapshot '+pre+suffix,blob(z['main'],pre+f'workspaces/{ident}/'+suffix)==source)
            check(ident+' main accepted '+pre,blob(z['main'],pre+f'team/accepted/{ident}.json')==source)
    archive_tree=tree(z['archive'])
    old_tree=tree(p['evgenii'])
    check('archive every preexisting file exact except additive registry',all(archive_tree[path]==value for path,value in old_tree.items() if path not in ['workspace-registry.json',P+'workspace-registry.json']))
    check('archive parent preserves old Evgenii history',git('show','-s','--format=%P',z['archive']).decode().split()==[p['evgenii']])
    state=json.loads(blob(z['main'],'team-state.json'))
    for a in z['authors']:
        commit,ident=a['after'],a['id']
        check(ident+' guarded changes against frozen current runtime',changed(p['main'],commit)<=set(a['paths']))
        check(ident+' retains prior history',subprocess.run(['git','merge-base','--is-ancestor',a['before'],commit],cwd=ROOT).returncode==0)
        for pre in ['',P]:
            for path in ['presentation-edits.json',f'workspaces/{ident}/presentation-edits.json',f'workspaces/{ident}/base.json',f'team/accepted/{ident}.json']:
                check(ident+' exact source '+pre+path,blob(commit,pre+path)==source)
        t=tree(commit)
        check(ident+' every source media blob preserved',all(tuple(t[path])==tuple(value) for path,value in p['sourceMedia'].items()))
        check(ident+' accepted receipt pins refreshed head',state['receipts'][ident]['sourceSha']==commit)
    check('archive accepted snapshot creates no pending old edits',blob(z['main'],f'team/accepted/{ARCHIVE}.json')==archive)
    protected=['index.html','client.html','workspaces.js','manager.js','show.js','editor.js','brand-system.css','block-navigation.js','media-controls.js','meeting-closing.js']
    check('shared runtime remains exact',not git('diff',p['main'],z['main'],'--',*protected,*[P+x for x in protected]))
    save('candidate-checks.json',{'passed':True,'checks':checks});print('Candidate data checks:',len(checks))

def finalize():
    p,z=read('plan.json'),read('prepared.json')
    assert refs()==p['before']
    assert read('candidate-checks.json')['passed'] and read('local-browser.json')['passed']
    names=['plan.json','registry.json','gemma-response.json','gemma-disposition.md',
           'candidate-checks.json','local-browser.json']
    additions={'outputs/friday-main-sync-2026-12-21/'+name:(OUT/name).read_bytes() for name in names}
    additions['tools/promote-friday-sync.py']=(ROOT/'tools/promote-friday-sync.py').read_bytes()
    for path in CHANGE.rglob('*'):
        if path.is_file():additions[path.relative_to(ROOT).as_posix()]=path.read_bytes()
    z['main']=make_commit(z['main'],[p['main']],additions,'Promote Friday showcase to main; preserve Evgenii archive and synchronize editor baselines')
    z['mainPaths']=sorted(set(z['mainPaths'])|set(additions))
    z['expectedRefs']['refs/heads/main']=z['main']
    save('prepared.json',z)
    print('Recorded actual local verification in the guarded release:',z['main'])

def publish():
    p,z=read('plan.json'),read('prepared.json')
    assert refs()==p['before'],'Concurrent publication: reconcile, never force'
    assert read('candidate-checks.json')['passed']
    assert read('local-browser.json')['passed']
    assert (OUT/'gemma-disposition.md').is_file()
    args=['push','--atomic','origin',z['main']+':refs/heads/main',z['archive']+':'+AREF]
    args += [a['after']+':'+a['ref'] for a in z['authors']]
    git(*args)
    after=refs();assert after==z['expectedRefs']
    save('publication.json',{'main':z['main'],'archive':z['archive'],'authors':z['authors'],
        'before':p['before'],'after':after,'atomic':True,'force':False,'sourceRevision':p['sourceRevision'],
        'archiveRevision':p['archiveRevision']})
    git('update-ref','refs/heads/codex/promote-friday-and-sync-2026-12-21',z['main'])
    print('Published main, seven refreshed editor refs and preserved archive:',z['main'])

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['plan','review','prepare','verify','finalize','publish'])
    globals()[parser.parse_args().mode]()
