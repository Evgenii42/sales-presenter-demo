"""Copy only the approved selection increment; preserve all author and main slide records."""
import copy,datetime,importlib.util,json,os,pathlib,tempfile,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('welcome',ROOT/'tools/release-selection-welcome.py');w=importlib.util.module_from_spec(s);s.loader.exec_module(w);m=w.m;OUT=w.OUT
AUTHOR=m.AUTHOR;CACHE='workspaces/evgeniiz/presentation-edits.json'
def prepare():
    refs=m.refs();main=m.read(ROOT/'presentation-edits.json');assert main==json.loads(m.git('show',refs['refs/heads/main']+':presentation-edits.json'))
    author=json.loads(m.git('show',refs[AUTHOR]+':presentation-edits.json'));d=copy.deepcopy(author)
    for key in ['$slide:'+w.WELCOME,w.FRAME,'$slide:'+w.FILM,w.FILM_FRAME]:
        assert key not in d['scenes'];d['scenes'][key]=copy.deepcopy(main['scenes'][key])
    d['scenes']['$global']['fields']['apartment-family-min-rooms']='2';d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    m.write(OUT/'author-before.json',author);m.write(OUT/'author-candidate.json',d);m.write(OUT/'author-refs-before.json',refs)
    print('Evgenii candidate prepared; all previous author records retained')
def create(parent,paths,overrides,message):
    with tempfile.TemporaryDirectory(prefix='room-author-index-')as temp:
        env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(temp)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
        m.git('read-tree',parent,env=env);rows=[]
        for path in sorted(set(paths)|set(overrides)):
            data=overrides.get(path)
            blob=(m.git('hash-object','-w','--stdin',data=data)if data is not None else m.git('hash-object','-w','--',path)).decode().strip();rows.append(f'100644 {blob}\t{path}\n'.encode('utf8'))
        m.git('update-index','--index-info',data=b''.join(rows),env=env);tree=m.git('write-tree',env=env).decode().strip();return m.git('commit-tree',tree,'-p',parent,'-m',message,env=env).decode().strip()
def publish():
    refs=m.read(OUT/'author-refs-before.json');assert m.refs()==refs
    before=m.read(OUT/'author-before.json');d=m.read(OUT/'author-candidate.json');restored=copy.deepcopy(d)
    for key in ['$slide:'+w.WELCOME,w.FRAME,'$slide:'+w.FILM,w.FILM_FRAME]:restored['scenes'].pop(key)
    restored['scenes']['$global']['fields'].pop('apartment-family-min-rooms');restored['revision']=before['revision'];restored['updatedAt']=before['updatedAt'];assert restored==before
    qa=m.read(OUT/'author-local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
    for path in [CACHE,w.P+CACHE]:m.write(ROOT/path,d)
    data=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    common=[path for name in w.RUNTIME for path in[name,w.P+name]]+[w.MEDIA,w.P+w.MEDIA,w.VIDEO,w.P+w.VIDEO,'content/video-chapters.json']
    for name in ['index.html','manifest.json','visit-r04.jpg','visit-r04.mp4','visit-r04.pdf','visit-r04.webm','visit-r04-browser.webm']:common.extend([w.PACKAGE+name,w.P+w.PACKAGE+name])
    docs=['tools/sync-approved-room-evgenii.py','tools/check-selection-welcome.cjs','openspec/changes/selection-welcome/tasks.md']+[p.relative_to(ROOT).as_posix()for p in OUT.glob('author-*.json')]+[p.relative_to(ROOT).as_posix()for p in OUT.glob('public-*.json')]
    main=create(refs['refs/heads/main'],docs+[CACHE,w.P+CACHE],{},'Expose approved one-room selection in Evgenii workspace')
    assert m.git('diff',refs['refs/heads/main'],main,'--','presentation-edits.json','media')==b''
    author=create(refs[AUTHOR],common+docs,{'presentation-edits.json':data,w.P+'presentation-edits.json':data,CACHE:data,w.P+CACHE:data},'Connect approved one-room tour and selection welcome for Evgenii')
    assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(after.get(k)==v for k,v in refs.items()if k not in['refs/heads/main',AUTHOR])
    branch=m.git('symbolic-ref','-q','HEAD').decode().strip();m.git('update-ref',branch,main,refs['refs/heads/main']);m.git('reset','--mixed',main)
    m.write(OUT/'author-publication.json',{'main':main,'author':author,'before':refs,'after':after,'atomic':True,'otherAuthorsUnchanged':True,'previousAuthorSceneRecordsPreserved':True});print(json.dumps({'main':main,'author':author}))
if __name__=='__main__':
    import sys
    globals()[sys.argv[1]]()
