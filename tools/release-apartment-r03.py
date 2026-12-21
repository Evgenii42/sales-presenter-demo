"""Publish five approved review films into Evgenii; preserve final and other authors."""
import argparse,copy,datetime,hashlib,importlib.util,json,os,pathlib,re,shutil,subprocess,tempfile,urllib.request,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/publish-video-review-increment.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
P=m.PREFIX;AUTHOR=m.AUTHOR;CACHE='workspaces/evgeniiz/presentation-edits.json'
OUT=ROOT/'outputs/apartment-r03-release-2026-12-21';PACKAGE='content/meeting-2026-12-21/apartment-life-r03/'
CHANGE=ROOT/'openspec/changes/evgenii-apartment-r03';VERSION='0.39-apartments-r03'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def blob(ref,path):return m.git('show',ref+':'+path)
def mirror(path,data):
    for prefix in ['',P]:
        dest=ROOT/(prefix+path);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
def fresh():
    refs=m.refs()
    for ref in ['refs/heads/main',AUTHOR]:m.git('cat-file','-e',refs[ref]+'^{commit}')
    return refs
def prepare(screening):
    refs=fresh();OUT.mkdir(parents=True,exist_ok=True);screen=pathlib.Path(screening)
    manifest=m.read(screen/'manifest.json');assets=m.read(screen/'integration-assets.json');proposal=m.read(screen/'integration-evgeniiz.json')
    author=json.loads(blob(refs[AUTHOR],'presentation-edits.json'));main=json.loads(blob(refs['refs/heads/main'],'presentation-edits.json'))
    privatebase=m.read(screen.parent/'r03/R02_PARENT_REVIEW.json')
    assert privatebase['approvedOneRoomPublished'] and len(manifest['films'])==6
    keys=set(proposal['scenes'])-set(author['scenes']);assert len(keys)==10
    assert all(proposal['scenes'][k]==v for k,v in author['scenes'].items()),'Author changed since reviewed proposal: reconcile first'
    candidate=copy.deepcopy(author)
    for key in keys:candidate['scenes'][key]=copy.deepcopy(proposal['scenes'][key])
    candidate['revision']=str(uuid.uuid4());candidate['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert candidate['layout']==author['layout'] and all(candidate['scenes'][k]==v for k,v in author['scenes'].items())
    m.write(OUT/'author-before.private.json',author);m.write(OUT/'candidate.private.json',candidate);m.write(OUT/'refs-before.json',refs)
    cachedata=(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n').encode('utf8');mirror(CACHE,cachedata)
    owned=[CACHE,P+CACHE];media=[]
    for alias,item in assets['aliases'].items():
        source=screen/item['file'];assert sha(source)==item['sha256'] and source.stat().st_size==item['bytes'];mirror(alias,source.read_bytes());owned.extend([alias,P+alias]);media.append({'path':alias,'sha256':item['sha256'],'bytes':item['bytes']})
    # The only main document update is Evgenii's deployed cache, never final content.
    assert m.read(ROOT/'presentation-edits.json')==main
    mainchap=json.loads(blob(refs['refs/heads/main'],'content/video-chapters.json'));chap=copy.deepcopy(mainchap)
    for alias,rows in assets['chapters'].items():assert alias not in chap['chapters'];chap['chapters'][alias]=rows
    mirror('content/video-chapters.json',(json.dumps(chap,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
    mirror('video-chapters-data.js',('window.PresenterVideoChapterData='+json.dumps(chap['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode('utf8'))
    index=blob(refs['refs/heads/main'],'index.html').decode('utf8');index,n=re.subn(r'video-chapters-data.js\?v=[^"\s]+','video-chapters-data.js?v='+VERSION,index);assert n==1;mirror('index.html',index.encode('utf8'))
    for name in ['content/video-chapters.json','video-chapters-data.js','index.html']:owned.extend([name,P+name])
    page=(screen/'index.html').read_text('utf8').replace('Планировки и жизнь · Утренний просмотр','Планировки и жизнь · Версия Евгения')
    page=page.replace('Однокомнатная уже опубликована. Остальные пять сохранены для вашего просмотра и последующей доработки.','Все шесть вариантов доступны в рабочей версии Евгения. Для замечаний укажите вариант и время.')
    page=page.replace('<p>Эко Бунино · Подбор квартиры · Полный показ помещений</p>','<p>Эко Бунино · Подбор квартиры · Версия Евгения</p><p><a href="../../../?demo=1&amp;workspace=evgeniiz&amp;v='+VERSION+'">Открыть презентацию Евгения</a></p>')
    public=copy.deepcopy(manifest);public['publication']='Evgenii workspace; five r03 films plus approved one-room r04. Final story unchanged.'
    for film in public['films']:
        key=film['key'];film['published']=True
        if key=='1':
            video='media/editor/apartment-one-room-r04-4c564964.webm';mp4='../../meeting-2026-12-20/one-room-life/visit-r04.mp4'
        else:
            video=next(alias for alias,item in assets['aliases'].items()if item['file']==film['media']['webm']['file']);mp4=key+'.mp4';source=screen/film['media']['mp4']['file'];mirror(PACKAGE+mp4,source.read_bytes());owned.extend([PACKAGE+mp4,P+PACKAGE+mp4])
        page=page.replace('"'+key+'.webm"','"../../../'+video+'"').replace('"'+key+'.mp4"','"'+mp4+'"')
        film['media']['webm']['file']='../../../'+video;film['media']['mp4']['file']=mp4
        for suffix in ['-cast.png','-decoded-scenes.jpg','-all-rooms.jpg']:
            name=key+suffix;mirror(PACKAGE+name,(screen/name).read_bytes());owned.extend([PACKAGE+name,P+PACKAGE+name])
    mirror(PACKAGE+'index.html',page.encode('utf8'));mirror(PACKAGE+'manifest.json',(json.dumps(public,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
    owned.extend([PACKAGE+'index.html',P+PACKAGE+'index.html',PACKAGE+'manifest.json',P+PACKAGE+'manifest.json'])
    for file in CHANGE.rglob('*'):
        if file.is_file():owned.append(file.relative_to(ROOT).as_posix())
    owned.extend(['tools/release-apartment-r03.py','tools/check-apartment-r03.cjs','docs/handoff/EVGENII_APARTMENTS_R03_2026_12_21.md','AGENTS.md','docs/handoff/START_HERE.md'])
    plan={'authorRef':AUTHOR,'cache':CACHE,'baseRefs':refs,'candidateRevision':candidate['revision'],'newSceneKeys':sorted(keys),'targets':assets['targets'],'seconds':assets['seconds'],'chapters':assets['chapters'],'media':media,'package':PACKAGE,'variants':[f['key']for f in manifest['films']],'gallerySeconds':263,'galleryChapters':61,'mainDocumentSha256':hashlib.sha256(blob(refs['refs/heads/main'],'presentation-edits.json')).hexdigest(),'owned':sorted(set(owned))}
    plan['mainWorktreeSha256']=sha(ROOT/'presentation-edits.json')
    plan['mainDocumentGitBlob']=m.git('rev-parse',refs['refs/heads/main']+':presentation-edits.json').decode().strip()
    m.write(OUT/'plan.json',plan)
    subprocess.run(['node','tools/build.mjs'],cwd=ROOT,check=True)
    assert m.read(ROOT/'presentation-edits.json')==main
    print('Prepared five films for Evgenii. Final document and other authors preserved.')
def review():
    plan=m.read(OUT/'plan.json')
    text='Review this targeted publication plan/code for concrete data-loss, wrong-workspace, missing-media/chapter or concurrency risks. First reviewer is local Gemma. No new film/art is being generated. Five reviewed r03 films (studio,2without/with children,3without/with children) go into author evgeniiz only. Main hosts shared immutable assets, adds exact chapter defaults and author-cache, but main presentation-edits stays byte-identical; other author refs and caches/baselines unchanged. Existing first one-room stays. Ten new records are additive. Needs selection must stay on welcome; Next selects one matchingfilm then B09. Gallery exposes allsix for review. Actual stories/cast/full-room samples already reviewed separately. Review the following release code; do not claim you watched video. Return specific blocking findings or no blocking findings.\n\n'+(ROOT/'tools/release-apartment-r03.py').read_text('utf8')
    request={'model':'gemma4-local-review','messages':[{'role':'user','content':text}],'temperature':0.1,'max_tokens':1800,'chat_template_kwargs':{'enable_thinking':False}}
    m.write(OUT/'gemma-request.json',request)
    req=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps(request).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=240)as r:response=json.load(r)
    m.write(OUT/'gemma-response.json',response);print(response['choices'][0]['message']['content'])
def create(parent,paths,overrides,message):
    with tempfile.TemporaryDirectory(prefix='apartment-r03-index-')as tmp:
        env=dict(os.environ,GIT_INDEX_FILE=str(pathlib.Path(tmp)/'index'),GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
        m.git('read-tree',parent,env=env);rows=[]
        for path in sorted(set(paths)|set(overrides)):
            data=overrides.get(path);digest=(m.git('hash-object','-w','--stdin',data=data)if data is not None else m.git('hash-object','-w','--',path)).decode().strip();rows.append(f'100644 {digest}\t{path}\n'.encode('utf8'))
        m.git('update-index','--index-info',data=b''.join(rows),env=env);tree=m.git('write-tree',env=env).decode().strip();return m.git('commit-tree',tree,'-p',parent,'-m',message,env=env).decode().strip()
def publish():
    plan=m.read(OUT/'plan.json');before=m.read(OUT/'refs-before.json');assert fresh()==before,'Concurrent publication; rebase/reconcile without force'
    candidate=m.read(OUT/'candidate.private.json');old=m.read(OUT/'author-before.private.json')
    assert len(candidate['scenes'])==len(old['scenes'])+10 and candidate['layout']==old['layout'] and all(candidate['scenes'][k]==v for k,v in old['scenes'].items())
    assert m.read(OUT/'gemma-response.json')['choices'][0]['message']['content'].strip()and(OUT/'gemma-disposition.md').is_file()
    qa=m.read(OUT/'local-checks.json');assert not qa['errors']and all(x['ok']for x in qa['checks'])
    assert m.read(OUT/'scope-checks.json')['passed']
    for item in plan['media']:assert sha(ROOT/item['path'])==item['sha256']
    assert sha(ROOT/'presentation-edits.json')==plan['mainWorktreeSha256']
    assert m.git('hash-object','--','presentation-edits.json').decode().strip()==plan['mainDocumentGitBlob']
    owned=plan['owned']+['outputs/apartment-r03-release-2026-12-21/'+n for n in ['plan.json','local-checks.json','scope-checks.json','gemma-request.json','gemma-response.json','gemma-disposition.md']]
    assert all((ROOT/p).is_file()for p in owned)
    main=create(before['refs/heads/main'],owned,{},'Publish apartment r03 media and Evgenii review workspace cache')
    data=(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n').encode('utf8');overrides={'presentation-edits.json':data,P+'presentation-edits.json':data}
    achap=json.loads(blob(before[AUTHOR],'content/video-chapters.json'))
    for alias,chapters in plan['chapters'].items():assert alias not in achap['chapters'];achap['chapters'][alias]=chapters
    chapterbytes=(json.dumps(achap,ensure_ascii=False,indent=2)+'\n').encode('utf8');script=('window.PresenterVideoChapterData='+json.dumps(achap['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode('utf8')
    for name,data2 in [('content/video-chapters.json',chapterbytes),('video-chapters-data.js',script)]:
        for prefix in ['',P]:overrides[prefix+name]=data2
    for prefix in ['',P]:
        index=blob(before[AUTHOR],prefix+'index.html').decode('utf8');index,n=re.subn(r'video-chapters-data.js\?v=[^"\s]+','video-chapters-data.js?v='+VERSION,index);assert n==1;overrides[prefix+'index.html']=index.encode('utf8')
    author=create(before[AUTHOR],owned,overrides,'Connect five r03 apartment life films to Evgenii selection')
    assert not m.git('diff',before['refs/heads/main'],main,'--','presentation-edits.json',P+'presentation-edits.json')
    allowed=set(owned);authorallowed=allowed|set(overrides)
    for parent,commit,paths in [(before['refs/heads/main'],main,allowed),(before[AUTHOR],author,authorallowed)]:
        changed=set(m.git('diff-tree','--no-commit-id','--name-only','-r',parent,commit).decode().splitlines());assert changed<=paths
        for protected in ['team','workspace-registry.json','team-state.json','workspaces/marial','workspaces/nikitas','workspaces/zhanna',P+'team',P+'workspaces/marial',P+'workspaces/nikitas',P+'workspaces/zhanna']:
            assert not m.git('diff',parent,commit,'--',protected),protected
        assert all(m.git('show',commit+':'+x)for x in [CACHE,P+CACHE])
    assert fresh()==before
    m.write(OUT/'prepared-publication.json',{'main':main,'author':author,'base':before,'paths':sorted(allowed),'authorExtraPaths':sorted(set(overrides)-allowed)})
    m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR)
    after=fresh();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(after.get(k)==v for k,v in before.items()if k not in ['refs/heads/main',AUTHOR])
    m.git('update-ref','refs/heads/codex/publish-apartment-r03-2026-12-21',main)
    m.write(OUT/'publication.json',{'main':main,'author':author,'before':before,'after':after,'atomic':True,'force':False,'mainDocumentUnchanged':True,'otherAuthorsUnchanged':True,'oldAuthorRecordsPreserved':len(old['scenes']),'newAuthorRecords':10,'candidateRevision':candidate['revision']})
    print(json.dumps({'main':main,'author':author,'workspace':'evgeniiz','mainStoryUnchanged':True}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['prepare','review','publish']);parser.add_argument('--screening');args=parser.parse_args()
    if args.mode=='prepare':assert args.screening;prepare(args.screening)
    else:globals()[args.mode]()
