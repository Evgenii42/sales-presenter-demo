"""Main-only photographic narrative and meeting closing; author experiments remain immutable."""
import argparse,copy,datetime,hashlib,importlib.util,json,pathlib,re,subprocess,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('apartment',ROOT/'tools/release-apartment-r03.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
P=m.P;OUT=ROOT/'outputs/main-photo-closing-release-2026-12-21';CHANGE=ROOT/'openspec/changes/main-photo-meeting-closing'
CLOSING='C-739c4453-fb56-4517-9e55-b37bc71ec3b9';VERSION='0.40-photo-closing1';MEDIA='media/ui/brand-full.svg'
RUNTIME=['index.html','client.html','manager.js','show.js','meeting-closing.js','meeting-closing.css','video-chapters-data.js']
FRAME=json.dumps(['eko-bunino',CLOSING,'brand','',0,''],ensure_ascii=False,separators=(',',':'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,data):m.m.write(path,data)
def prepare():
    refs=m.fresh();OUT.mkdir(parents=True,exist_ok=True);before=json.loads(m.blob(refs['refs/heads/main'],'presentation-edits.json'));d=copy.deepcopy(before)
    assert '$slide:'+CLOSING not in d['scenes']
    globalfields=d['scenes']['$global']['fields'];globalfields['meeting-closing-enabled']='yes';globalfields['apartment-stories-enabled']='no'
    content=m.m.read(ROOT/'content/brand-2026-12-01/copy.json');hide=next(x['scenes']for x in content['navigation']if x['number']==9)+[k[7:]for k,v in d['scenes'].items()if k.startswith('$slide:')and v.get('fields',{}).get('stage')=='9']
    d['layout']['hidden-slides']=list(dict.fromkeys(d['layout'].get('hidden-slides',[])+hide))
    title='От ваших пожеланий — к вашей квартире'
    d['scenes']['$slide:'+CLOSING]={'fields':{'title':title,'stage':'9','position':'first','after':'','role':'meeting-closing','needsMode':'none','context':''},'images':{'hero':{'src':MEDIA,'fit':'contain'}},'objects':[]}
    d['scenes'][FRAME]={'fields':{'title':title,'intro':'','context':'','manager-cue':'Подведем итог: что для вас важно в квартире и рядом с домом. Сверим пожелания и перейдем к подходящим вариантам в каталоге.','manager-cue-action':'Подтвердите выбранные потребности. При необходимости нажмите «Дополнить потребности»; сохраненные ответы появятся в итоговой карточке. Затем откройте подбор.','manager-cue-action-display':'collapsed','manager-cue-proof':'Показаны примеры по официальным архивным планам Эко Бунино от 19.12.2026, без отделки. Текущие наличие, цена и соответствие бюджету уточняются в каталоге.'},'images':{'hero':{'src':MEDIA,'fit':'contain'}},'captions':[],'objects':[]}
    d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    save(OUT/'before.private.json',before);save(OUT/'candidate.private.json',d);save(OUT/'refs-before.json',refs)
    for path in ['presentation-edits.json',P+'presentation-edits.json']:save(ROOT/path,d)
    assets=[]
    for lot in ['333994','322558','334093','334720']:
        source=ROOT/'outputs/selection-closing-research-2026-12-21/plans'/ (lot+'.webp');assert source.is_file();target='media/editor/closing-plan-'+lot+'.webp';m.mirror(target,source.read_bytes());assets.extend([target,P+target])
    for name in ['index.html','client.html']:
        path=ROOT/P/name;text=path.read_text('utf8')
        if 'meeting-closing.css'not in text:text=text.replace('</head>','  <link rel="stylesheet" href="meeting-closing.css?v='+VERSION+'">\n</head>')
        if 'meeting-closing.js'not in text:text=re.sub(r'(\s*<script src="show.js[^\n]+)',r'\n  <script src="meeting-closing.js?v='+VERSION+r'" defer></script>\1',text,count=1)
        assert 'meeting-closing.js'in text and text.index('meeting-closing.js')<text.index('src="show.js')
        for module in ['manager.js','show.js']:
            text=re.sub(re.escape(module)+r'\?v=[^"\s]+',module+'?v='+VERSION,text)
        path.write_text(text,'utf8')
    save(OUT/'plan.json',{'baseRefs':refs,'closing':CLOSING,'closingFrame':FRAME,'hiddenOldStageNine':hide,'candidateRevision':d['revision'],'ownedAssets':assets,'runtime':RUNTIME,'newFilms':[],'scope':'main only; Evgenii experimental content and other authors preserved'})
    subprocess.run(['node','tools/build.mjs'],cwd=ROOT,check=True);print('Main closing prepared, old stage nine reversibly hidden, author data unchanged')
def films():
    plan=m.m.read(OUT/'plan.json');d=m.m.read(OUT/'candidate.private.json');before=m.m.read(OUT/'before.private.json');chap=json.loads(m.blob(plan['baseRefs']['refs/heads/main'],'content/video-chapters.json'))
    normal=ROOT/'outputs/main-photo-films-2026-12-21';sound=ROOT/'outputs/main-sound-quality-2026-12-21';a=m.m.read(normal/'release.json');b=m.m.read(sound/'release.json');films=a['films']+(b['films']if 'films'in b else [b]);assert len(films)==28 and len({f['oldSrc']for f in films})==28
    assets=list(plan['ownedAssets']);changed=set();deliveries=[]
    for film in films:
        directory=sound if film['scene']=='S71.1'else normal;source=directory/film['file'];assert sha(source)==film['sha256'];alias='media/editor/main-photo-'+film['scene'].replace('.','-').lower()+'-'+film['sha256'][:8]+'.webm';m.mirror(alias,source.read_bytes());assets.extend([alias,P+alias])
        for key in film['recordKeys']:
            assert before['scenes'][key]['images']['hero']['src']==film['oldSrc']
            assert d['scenes'][key]['images']['hero']['src']==film['oldSrc'];d['scenes'][key]['images']['hero']['src']=alias;changed.add(key)
        assert alias not in chap['chapters'];chap['chapters'][alias]=film['chapters']
        deliveries.append({k:film[k]for k in ['scene','oldSrc','sha256','bytes','fps','frames','chapters','recordKeys']}|{'alias':alias,'seconds':film['frames']/film['fps']})
    # Keep every manager/knowledge/overlay field intact, apart from the one sound cue describing removed characters.
    soundkeys=next(f['recordKeys']for f in films if f['scene']=='S71.1')
    cueChanges=[]
    for key in soundkeys:
        fields=d['scenes'][key].get('fields',{})
        for field in ['manager-cue','manager-cue-action']:
            if field in fields and re.search('сказк|звонок|героин|персонаж',fields[field],re.I):
                cueChanges.append({'key':key,'field':field,'before':fields[field]});fields[field]='Покажите на крупной схеме, как передаются разговор и шаги, и почему важны стена, пол и примыкания. Параметры выбранного корпуса уточняются отдельно.'
    save(OUT/'candidate.private.json',d)
    for path in ['presentation-edits.json',P+'presentation-edits.json']:save(ROOT/path,d)
    m.mirror('content/video-chapters.json',(json.dumps(chap,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
    m.mirror('video-chapters-data.js',('window.PresenterVideoChapterData='+json.dumps(chap['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode('utf8'))
    for page in ['index.html','client.html']:
        path=ROOT/P/page;text=path.read_text('utf8');text=re.sub(r'video-chapters-data.js\?v=[^"\s]+','video-chapters-data.js?v='+VERSION,text);path.write_text(text,'utf8')
    unavailable=set(d['layout'].get('skipped-slides',[]))|set(d['layout'].get('hidden-slides',[]))
    plan.update({'ownedAssets':sorted(set(assets)),'newFilms':deliveries,'skippedFilmScenes':[f['scene']for f in deliveries if f['scene']in unavailable],'changedFrameKeys':sorted(changed),'soundCueChanges':cueChanges});save(OUT/'plan.json',plan)
    subprocess.run(['node','tools/build.mjs'],cwd=ROOT,check=True);print('Integrated28 immutable main films; all previous media and authored fields retained')
def publish():
    plan=m.m.read(OUT/'plan.json');refs=m.m.read(OUT/'refs-before.json');assert m.fresh()==refs,'Concurrent ref change: reconcile, never force'
    for name in ['local-checks.json','scope-checks.json']:
        qa=m.m.read(OUT/name);assert not qa.get('errors')and all(x['ok']for x in qa['checks'])
        assert len(qa['checks'])>=(120 if name=='local-checks.json'else 65)
    assert m.m.read(ROOT/'outputs/main-no-characters-audit-2026-12-21/gemma-plan-response.json')['choices'][0]['message']['content'].strip()
    assert m.m.read(ROOT/'outputs/main-sound-quality-2026-12-21/gemma-response.json')['choices'][0]['message']['content'].strip()
    assert len(plan['newFilms'])==28
    for f in plan['newFilms']:assert sha(ROOT/f['alias'])==f['sha256']
    owned=['presentation-edits.json',P+'presentation-edits.json','content/video-chapters.json',P+'content/video-chapters.json']+plan['ownedAssets']+[p for name in RUNTIME for p in [name,P+name]]
    owned+=['tools/release-main-photo-closing.py','tools/check-main-photo-closing.cjs','tests/meeting-closing.cjs','tools/check-meeting-closing.cjs','docs/handoff/MAIN_PHOTO_CLOSING_2026_12_21.md','AGENTS.md','docs/handoff/START_HERE.md']
    owned +=[p.relative_to(ROOT).as_posix()for p in CHANGE.rglob('*')if p.is_file()]
    owned +=['outputs/main-photo-closing-release-2026-12-21/'+x for x in ['plan.json','local-checks.json','scope-checks.json','local-closing-extended-checks.json','source-portability-checks.json','gemma-code-request.json','gemma-code-response.json','gemma-code-disposition.md','REPORT.md']]
    for folder,names in [('outputs/main-no-characters-audit-2026-12-21',['gemma-plan-request.json','gemma-plan-response.json','gemma-plan-disposition.md']),('outputs/main-sound-quality-2026-12-21',['gemma-request.json','gemma-response.json','gemma-disposition.md'])]:owned +=[folder+'/'+name for name in names]
    assert all((ROOT/p).is_file()for p in owned)
    commit=m.create(refs['refs/heads/main'],owned,{},'Recompose main videos without drawn characters and close with apartment needs')
    changed=set(m.m.git('diff-tree','--no-commit-id','--name-only','-r',refs['refs/heads/main'],commit).decode().splitlines());assert changed<=set(owned)
    for path in ['workspaces','team','workspace-registry.json','team-state.json',P+'workspaces',P+'team']:
        assert not m.m.git('diff',refs['refs/heads/main'],commit,'--',path),path
    assert m.fresh()==refs;m.m.git('push','origin',commit+':refs/heads/main');after=m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main')
    save(OUT/'publication.json',{'main':commit,'before':refs,'after':after,'force':False,'authorRefsUnchanged':True,'newFilms':28,'closing':CLOSING,'candidateRevision':plan['candidateRevision']})
    m.m.git('update-ref','refs/heads/codex/main-photo-closing-2026-12-21',commit);print(json.dumps({'main':commit,'authorRefsUnchanged':True}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['prepare','films','publish']);args=parser.parse_args();globals()[args.mode]()
