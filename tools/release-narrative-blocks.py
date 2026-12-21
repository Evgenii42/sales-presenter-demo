"""Scoped, immutable film delivery to Evgenii. Fresh refs, isolated index, atomic push."""
import argparse,copy,datetime,hashlib,importlib.util,json,os,pathlib,re,shutil,subprocess,sys,uuid,urllib.request

ROOT=pathlib.Path(__file__).resolve().parents[1]
STATIC=ROOT/'outputs/eco-bunino-hugo/static';PREFIX='outputs/eco-bunino-hugo/static/'
AUTHOR='refs/heads/codex/edit/evgeniiz';DOC='workspaces/evgeniiz/presentation-edits.json'
BASE='https://evgenii42.github.io/sales-presenter-demo/'
CHANGE=ROOT/'openspec/changes/complete-blocks-five-seven'
spec=importlib.util.spec_from_file_location('prior',ROOT/'tools/release-block4-routes-r02.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old);m=old.m
read=old.read;write=old.write;clean=old.clean;sid=old.sid

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def public_edl(value):
    if isinstance(value,dict):return {k:public_edl(v) for k,v in value.items()}
    if isinstance(value,list):return [public_edl(v) for v in value]
    if isinstance(value,str)and re.match(r'^[A-Za-z]:[\\/]',value):
        normalized=value.replace('\\','/');root=ROOT.as_posix()+'/'
        return normalized[len(root):]if normalized.startswith(root)else 'source/'+normalized.rsplit('/',1)[-1]
    return value
def locations(slug):
    assert re.fullmatch(r'block[567]-[a-z0-9-]+',slug),slug
    return ROOT/'outputs/blocks-five-seven-2026-12-20'/slug,ROOT/'content/meeting-2026-12-20'/slug

def expected(record,film):
    result=copy.deepcopy(record)
    result.setdefault('images',{}).setdefault('hero',{}).update({'src':film['src'],'kind':'video','fit':'contain','muted':True,'loop':False})
    fields=result.setdefault('fields',{});fields.pop('media-chapters-hero',None)
    fields['video-autostart-delay-ms']='2000'
    fields['route-review']='v1'
    if film.get('contextUrl'):fields['manager-context-url']=film['contextUrl']
    if result.get('captions')or film.get('hasBaseCaptions'):fields['video-caption-placement']='below'
    return result

def with_updates(record,updates):
    result=copy.deepcopy(record)
    for update in updates:
        if update['kind']=='field':
            assert update['field']in['manager-cue-action','manager-cue-proof']
            assert result['fields'].get(update['field'],'')==update['previous']
            assert len(update['proposed'])<=1200
            result['fields'][update['field']]=clean(update['proposed'])
        elif update['kind']=='caption':
            caption=next(c for c in result['captions']if c['id']==update['id'])
            assert caption['text']==update['previous']
            caption['text']=clean(update['proposed'])
        else:raise AssertionError('Unknown scoped content update')
    return result

def apply_updates(slug,path):
    out,pkg=locations(slug);plan=read(out/'plan.json');before=read(out/'before.json');d=read(out/'candidate.json')
    assert not plan.get('recordUpdates'),'Content updates are immutable once applied'
    updates=read(pathlib.Path(path));assert all(u.get('reason')for u in updates)
    for key in {u['recordKey']for u in updates}:
        assert key in before['scenes']and sid(key)in set(plan['scenes'])|({'B06R'}if slug.startswith('block6-')else set())
        d['scenes'][key]=with_updates(d['scenes'][key],[u for u in updates if u['recordKey']==key])
    plan['recordUpdates']=updates;plan['changedKeys']=sorted(set(plan['changedKeys'])|{u['recordKey']for u in updates})
    write(out/'plan.json',plan)
    for p in [out/'candidate.json',ROOT/DOC,STATIC/DOC]:write(p,d)
    write(pkg/'context-updates.json',public_edl(updates));write(STATIC/pkg.relative_to(ROOT)/'context-updates.json',public_edl(updates))
    print('Applied',len(updates),'explicit context updates')

def prepare(slug,source,unskip):
    source=pathlib.Path(source);out,pkg=locations(slug)
    assert not(out/'candidate.json').exists(),'Prepared snapshot exists; never overwrite it with a stale author state'
    out.mkdir(parents=True,exist_ok=True);pkg.mkdir(parents=True,exist_ok=True)
    refs=m.refs();assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main']
    assert not m.git('diff','--cached','--name-only').strip(),'Unrelated staged changes'
    before=json.loads(m.git('show',refs[AUTHOR]+':'+DOC));candidate=copy.deepcopy(before)
    release=read(source/'release.json');chapters=read(source/'chapters.json')
    assert all(x in before['layout']['skipped-slides'] for x in unskip)
    assert set(unskip)<=set(release['films']), 'Every restored screen needs an actual film'
    films=[];keys=[];gallery=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'))
    catalog=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'))
    cards=[]
    sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
    for scene,delivered in release['films'].items():
        assert (scene.startswith(('E01','E02','E03','E04')) or scene=='U07R') if slug.startswith('block5-') else True
        assert scene in chapters
        primary=delivered['recordKey'];assert sid(primary)==scene
        baseline=before['scenes'].get(primary,{'fields':{},'objects':[],'images':{}})
        previous=baseline.get('images',{}).get('hero',{}).get('src')
        if primary not in before['scenes']:
            assert delivered.get('integration')=='replace-base-image-with-film'and json.loads(primary)[5]==delivered['previousHero'],(scene,'unapproved new record')
            previous=delivered['previousHero']
        assert previous==delivered['previousHero'],(scene,'stale previous hero')
        if previous:assert sha(ROOT/previous)==delivered['previousHeroSha256']
        video=source/delivered['sourceFile'];digest=sha(video)
        assert digest==delivered['sha256']==chapters[scene]['sha256']
        assert video.stat().st_size==delivered['bytes']<20*1024**2
        count=delivered['frames'];shots=chapters[scene]['shots']
        assert delivered['fps']==25 and shots[0]['frame']==0
        assert all(a['frame']+a['count']==b['frame'] for a,b in zip(shots,shots[1:]))
        assert shots[-1]['frame']+shots[-1]['count']==count
        src='media/editor/'+slug+'-'+scene.lower().replace('.','-')+'-'+digest[:8]+'.webm'
        affected=[k for k,v in before['scenes'].items() if sid(k)==scene and (k==primary or previous is not None and v.get('images',{}).get('hero',{}).get('src')==previous)]
        if primary not in affected:affected.insert(0,primary)
        film={'id':slug+'-'+scene.lower().replace('.','-'),'scene':scene,'title':clean(delivered['title']),'src':src,'sha256':digest,'bytes':delivered['bytes'],'frames':count,'seconds':count/25,'fps':25,'width':1920,'height':1080,'previousSrc':previous,'keys':affected,'goal':clean(delivered.get('goal','')),'chapters':[{'time':s['frame']/25,'title':clean(s['chapter'])}for s in shots]}
        if primary not in before['scenes']:
            text=m.git('show',refs['refs/heads/main']+':brand-public.js').decode('utf-8-sig');base=json.JSONDecoder().raw_decode(text[text.index('{'):])[0]
            film['hasBaseCaptions']=bool(base['scenes'][scene].get('captions'))
        if (source/'manager-context.html').exists():film['contextUrl']=(pkg/'manager-context.html').relative_to(ROOT).as_posix()+'#'+scene
        for key in affected:candidate['scenes'][key]=expected(before['scenes'].get(key,{'fields':{},'objects':[],'images':{}}),film);keys.append(key)
        target=STATIC/src;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(video,target)
        # A poster sampled from this exact master, not the previous version.
        poster=pkg/(scene+'.jpg')
        process=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-ss',str(min(2,film['seconds']/2)),'-i',str(video),'-frames:v','1','-vf','scale=960:-2','-q:v','3','-y',str(poster)],capture_output=True)
        assert process.returncode==0
        catalog['chapters'][src]=[[c['time'],c['title']]for c in film['chapters']]
        catalog['sources'][src]=(pkg/'manifest.json').relative_to(ROOT).as_posix()
        if src not in catalog['currentEvgeniiPaths']:catalog['currentEvgeniiPaths'].append(src)
        card={k:film[k]for k in ['id','scene','title','src','seconds','bytes','sha256','chapters']}
        card.update({'version':slug,'status':'working','hideStatus':True,'description':film['goal'],'currentSrc':previous if previous and previous.endswith('.webm')else None,'poster':poster.relative_to(ROOT).as_posix()})
        cards.append(card);films.append(film)
    candidate['layout']['skipped-slides']=[x for x in before['layout']['skipped-slides']if x not in unskip]
    candidate['revision']=str(uuid.uuid4());candidate['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    html=clean((source/'index.html').read_text(encoding='utf-8-sig'))
    for f in films:
        html=re.sub(r'src="'+re.escape(release['films'][f['scene']]['sourceFile'])+'"','src="../../../'+f['src']+'"',html)
    assert not re.search(r'(?:file://|(?<![A-Za-z])[A-Za-z]:[\\/]|meeting-1[68]\.txt|snapshot\.json|release\.json)',html),'Internal source link in preview'
    (pkg/'index.html').write_text(html,encoding='utf-8')
    context=source/'manager-context.html'
    if context.exists():
        text=clean(context.read_text(encoding='utf-8-sig'))
        assert not re.search(r'(?:file://|(?<![A-Za-z])[A-Za-z]:[\\/]|meeting-1[68]\.txt|snapshot\.json|release\.json)',text)
        (pkg/'manager-context.html').write_text(text,encoding='utf-8')
    public_films=[{k:v for k,v in film.items()if k!='keys'}for film in films]
    write(pkg/'manifest.json',{'workspace':'evgeniiz','edition':slug,'films':public_films,'unskip':unskip,'sourceMoviesRetained':True,'chapters':sum(len(f['chapters'])for f in films),'frames':sum(f['frames']for f in films)})
    # Production EDL can be shared only after excluding workstation paths and raw meeting files.
    chapter_text=json.dumps(public_edl(chapters),ensure_ascii=False,indent=2)
    assert not re.search(r'(?<![A-Za-z])[A-Za-z]:[\\/]|file://|meeting-1[68]\.txt',chapter_text)
    (pkg/'chapters.json').write_text(clean(chapter_text)+'\n',encoding='utf-8')
    for name in ['CONTEXT_COVERAGE.md','CONTEXT_COVERAGE.json']:
        p=source/name
        if p.exists():
            text=clean(json.dumps(public_edl(read(p)),ensure_ascii=False,indent=2))if name.endswith('.json')else clean(p.read_text(encoding='utf-8-sig'))
            if not re.search(r'(?<![A-Za-z])[A-Za-z]:[\\/]|file://|meeting-1[68]\.txt',text):(pkg/name).write_text(text,encoding='utf-8')
    gallery['latest']=cards+gallery['latest'];gallery['edition']='2026-12-20-'+slug
    plan={'slug':slug,'films':films,'changedKeys':keys,'scenes':list(release['films']),'unskip':unskip,'frames':sum(f['frames']for f in films),'chapters':sum(len(f['chapters'])for f in films),'oldLatestCount':len(gallery['latest'])-len(cards),'originalCurrentCount':len(gallery['current']),'sourceReleaseSha256':sha(source/'release.json')}
    for name,data in [('refs-before.json',refs),('before.json',before),('candidate.json',candidate),('plan.json',plan)]:write(out/name,data)
    for p in [ROOT/DOC,STATIC/DOC]:write(p,candidate)
    write(STATIC/'video-review-data.json',gallery);write(ROOT/'content/video-chapters.json',catalog)
    (STATIC/'video-chapters-data.js').write_text('// Compiled from content/video-chapters.json. Manager-only chapter labels.\nwindow.PresenterVideoChapterData='+json.dumps(catalog['chapters'],ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
    p=STATIC/'index.html';text=re.sub(r'video-chapters-data\.js\?v=[^"\s]+','video-chapters-data.js?v=0.38-'+slug,p.read_text(encoding='utf-8'));text=re.sub(r'editor\.js\?v=[^"\s]+','editor.js?v=0.38-context1',text);p.write_text(text,encoding='utf-8')
    for p in pkg.rglob('*'):
        if p.is_file():target=STATIC/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
    print(json.dumps({k:plan[k]for k in ['slug','scenes','unskip','frames','chapters']}))

def scope(slug):
    out,pkg=locations(slug);refs=read(out/'refs-before.json');assert m.refs()==refs,'Fresh edits: reconcile, never force'
    before=read(out/'before.json');d=read(out/'candidate.json');plan=read(out/'plan.json')
    assert {k for k in before['scenes'].keys()|d['scenes'].keys()if before['scenes'].get(k)!=d['scenes'].get(k)}==set(plan['changedKeys'])
    expected_doc=copy.deepcopy(before)
    for film in plan['films']:
        for key in film['keys']:expected_doc['scenes'][key]=expected(before['scenes'].get(key,{'fields':{},'objects':[],'images':{}}),film)
        assert sha(ROOT/film['src'])==film['sha256']
        assert sha(STATIC/film['src'])==film['sha256']
    for key in {u['recordKey']for u in plan.get('recordUpdates',[])}:
        expected_doc['scenes'][key]=with_updates(expected_doc['scenes'][key],[u for u in plan['recordUpdates']if u['recordKey']==key])
    assert expected_doc['scenes']==d['scenes']
    wanted=copy.deepcopy(before['layout']);wanted['skipped-slides']=[x for x in wanted['skipped-slides']if x not in plan['unskip']]
    assert d['layout']==wanted
    catalog=read(ROOT/'content/video-chapters.json');prior=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'))
    assert all(catalog['chapters'].get(k)==v for k,v in prior['chapters'].items())
    gallery=read(ROOT/'video-review-data.json');prior=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'))
    assert gallery['latest'][len(plan['films']):]==prior['latest']and gallery['current']==prior['current']
    for n in ['manager.js','route-graph.js','editor.css','slide-meta.js']:
        for prefix in ['',PREFIX]:assert m.git('hash-object',str(ROOT/(prefix+n)))==m.git('rev-parse',refs['refs/heads/main']+':'+prefix+n),n
    write(out/'scope-checks.json',{'allUnrelatedRecordsExact':True,'managerFieldsExactExceptListedContextUpdates':True,'objectsPositionsAndCaptionIdsExact':True,'explicitContentUpdates':plan.get('recordUpdates',[]),'graphsNeedsAndScreenDefinitionsExact':True,'onlyUnskipped':plan['unskip'],'earlierMediaAndChaptersRetained':True,'needsStayFixExact':True,'records':len(plan['changedKeys'])})
    print('Scope, chapters, protected context and common runtime exact')

def paths(slug):
    out,pkg=locations(slug);plan=read(out/'plan.json')
    owned=[DOC,PREFIX+DOC,'content/video-chapters.json','tools/release-narrative-blocks.py','tools/audit-narrative-package.py','tools/check-narrative-blocks.cjs','tools/check-context-access.cjs','tools/check-final-narrative-route.cjs']
    for f in plan['films']:owned.extend([f['src'],PREFIX+f['src']])
    for n in ['index.html','editor.js','video-chapters-data.js','video-review-data.json']:owned.extend([n,PREFIX+n])
    for folder in [pkg,STATIC/pkg.relative_to(ROOT),CHANGE]:owned.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
    if slug.startswith('block7-'):
        portal=ROOT/'content/meeting-2026-12-20/increment-5-7'
        for folder in [portal,STATIC/portal.relative_to(ROOT)]:owned.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
        for n in ['local-final-route-checks.json','local-final-route-paths.json','blocks6-7-gemma-request.json','blocks6-7-gemma-response.json']:
            if(out.parent/n).exists():owned.append((out.parent/n).relative_to(ROOT).as_posix())
    for n in ['refs-before.json','plan.json','scope-checks.json','local-checks.json','REPORT.md']:owned.append((out/n).relative_to(ROOT).as_posix())
    owned.extend(p.relative_to(ROOT).as_posix()for p in out.glob('*media-checks.json'))
    owned.extend(p.relative_to(ROOT).as_posix()for p in out.glob('*context-checks.json'))
    for n in ['block5-gemma-request.json','block5-gemma-response.json','block5-gemma-adjudication.md','block5-media-checks.json']:
        p=out.parent/n
        if p.exists():owned.append(p.relative_to(ROOT).as_posix())
    return sorted(set(owned))

def publish(slug):
    out,pkg=locations(slug);scope(slug);checks=read(out/'local-checks.json')
    assert not checks['errors']and all(c['ok']for c in checks['checks'])
    owned=paths(slug)
    for name in owned:
        p=ROOT/name;assert p.is_file()and p.stat().st_size<100*1024**2,name
        if not name.startswith(PREFIX)and(STATIC/name).exists():assert p.read_bytes()==(STATIC/name).read_bytes(),name
    assert not m.git('diff','--cached','--name-only').strip()
    refs=m.refs();main,author,after=old.push(refs,owned,'Complete '+slug+' narrative films')
    write(out/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'refsBefore':refs,'refsAfter':after,'otherAuthorsUnchanged':True})
    print(json.dumps({'main':main,'author':author,'slug':slug}))

def public_media(slug):
    out,pkg=locations(slug);plan=read(out/'plan.json');checks=[]
    for f in plan['films']:
        url=BASE+f['src'];data=urllib.request.urlopen(url+'?verify='+f['sha256'][:12],timeout=90).read()
        digest=hashlib.sha256(data).hexdigest();assert digest==f['sha256']and len(data)==f['bytes']
        checks.append({'scene':f['scene'],'url':url,'sha256':digest,'bytes':len(data),'ok':True})
    write(out/'public-media-checks.json',checks)
    url='https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/codex/edit/evgeniiz/'+DOC
    actual=json.load(urllib.request.urlopen(url+'?verify='+str(uuid.uuid4()),timeout=60))
    candidate=read(out/'candidate.json')
    assert all(actual['scenes'].get(k)==candidate['scenes'][k]for k in plan['changedKeys'])
    assert all(x not in actual['layout']['skipped-slides']for x in plan['unskip'])
    write(out/'public-author-document-check.json',{'ok':True,'exactCandidate':actual==candidate,'allReleasedRecordsExact':True,'revision':actual['revision']})
    print('Public movies and Evgenii author document exact')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','scope','publish','public_media','apply_updates']);p.add_argument('slug');p.add_argument('--source');p.add_argument('--updates');p.add_argument('--unskip',nargs='*',default=[]);a=p.parse_args()
    if a.mode=='prepare':prepare(a.slug,a.source,a.unskip)
    elif a.mode=='apply_updates':apply_updates(a.slug,a.updates)
    else:globals()[a.mode](a.slug)
