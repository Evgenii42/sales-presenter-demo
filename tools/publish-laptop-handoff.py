"""Publish a reviewed documentation/FFmpeg handoff branch; keep main and authors unchanged."""
import argparse, datetime, hashlib, importlib.util, json, os, pathlib, shutil, subprocess, uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/laptop-handoff-2026-12-21'
REF='refs/heads/codex/laptop-handoff-2026-12-21'
s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-apartment-r03.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def git(*args,data=None,env=None):return m.m.git(*args,data=data,env=env)
def encoded(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def read(name):return json.loads((OUT/name).read_bytes())
def save(name,value):(OUT/name).write_bytes(encoded(value))
def refs():return {r:s for s,r in (x.split() for x in git('ls-remote','--heads','origin').decode().splitlines())}

def prepare():
    OUT.mkdir(exist_ok=True,parents=True)
    assert not (OUT/'plan.json').exists(),'Keep an existing one-shot handoff plan'
    before=refs();assert REF not in before
    main=before['refs/heads/main'];catalog=json.loads((ROOT/'docs/handoff/ffmpeg/catalog.json').read_bytes())
    assert catalog['frozenMain']==main,'Remote main changed; reconcile the state and regenerate the catalog'
    assert read('doctor.json')['passed'] and read('portable-video-checks.json')['passed']
    assert read('gemma-response.json')['choices'][0]['message']['content'].strip() and (OUT/'gemma-disposition.md').is_file()
    paths=['README_LAPTOP.md','.gitignore','tools/video_ffmpeg.py','tools/video-requirements.txt','tests/portable-video.py',
           'tools/export-laptop-handoff.py','tools/publish-laptop-handoff.py',
           'docs/handoff/LAPTOP_STATE_2026_12_21.md','docs/handoff/NEW_CHAT_PROMPT.md',
           'tools/check-friday-main-sync.cjs','tools/check-public-clean-media.py','tools/check-three-public-showcases.cjs',
           'openspec/changes/clean-main-video-copy/tasks.md','openspec/changes/promote-friday-and-sync/tasks.md']
    paths += [p.relative_to(ROOT).as_posix() for folder in ['docs/handoff/ffmpeg','openspec/changes/portable-laptop-ffmpeg'] for p in (ROOT/folder).rglob('*') if p.is_file()]
    reports={
      'outputs/friday-main-sync-2026-12-21':['publication.json','PUBLICATION_COMPLETE.md','local-browser.json','public-browser.json','public-pages-data.json','public-snapshot-hashes.json'],
      'outputs/main-video-copy-cleanup-2026-12-21':['publication.json','PUBLICATION_COMPLETE.md','public-media-hashes.json','public-final-smoke.json','public-three-links.json'],
      'outputs/laptop-handoff-2026-12-21':['doctor.json','portable-video-checks.json','gemma-response.json','gemma-disposition.md','negative-initial-fixture.md'],
    }
    for folder,names in reports.items():paths += [folder+'/'+name for name in names]
    changes={p:(ROOT/p).read_bytes() for p in paths}
    note=('Последнее поручение: продолжение на ноутбуке через Git и FFmpeg без зависимости от DaVinci. '
          'Начать с README_LAPTOP.md и docs/handoff/LAPTOP_STATE_2026_12_21.md; готовый промпт — '
          'docs/handoff/NEW_CHAT_PROMPT.md. Текущая основа — согласованная Пятница+7–9, активная evgeniiz синхронизирована, '
          'прежний иллюстрированный Евгений находится в отдельном архиве. Старые ограничения и инструкции ниже исторические; '
          'не запускать одноразовые sync/release повторно.\n\n').encode('utf-8')
    for path in ['AGENTS.md','docs/handoff/START_HERE.md']:
        changes[path]=note+git('show',main+':'+path)
    commit=m.create(main,[],changes,'Package verified Git context, specifications and portable FFmpeg workflow for laptop continuation')
    actual=set(git('diff','--name-only',main,commit).decode().splitlines());assert actual<=set(changes)
    protected=['presentation-edits.json','workspaces','team','team-state.json','media','content','index.html','client.html','editor.js','manager.js','show.js','brand-system.css','outputs/eco-bunino-hugo/static']
    assert not git('diff',main,commit,'--',*protected),'Presentation or media changed in a handoff-only release'
    plan={'main':main,'commit':commit,'ref':REF,'before':before,'changedPaths':sorted(actual),
        'fileSha256':{p:hashlib.sha256(data).hexdigest() for p,data in changes.items()},
        'gitInputs':len(catalog['assets']),'uniqueMovies':len(catalog['videos']),
        'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mainAndAuthorsMustRemainUnchanged':True}
    save('plan.json',plan);print('Prepared handoff commit:',commit,'changed files:',len(actual))

def clean_check():
    p=read('plan.json');commit=p['commit']
    checkout=ROOT/'outputs/local-video'/('clean-checkout-'+uuid.uuid4().hex[:8]);checkout.mkdir(parents=True)
    example=json.loads(git('show',commit+':docs/handoff/ffmpeg/example.timeline.json'))
    files=['tools/video_ffmpeg.py','docs/handoff/ffmpeg/example.timeline.json',
        'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Regular.otf']+[c['source'] for c in example['clips']]
    for path in files:
        dest=checkout/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(git('show',commit+':'+path))
    result=subprocess.run([os.environ.get('LAPTOP_CHECK_PYTHON') or os.sys.executable,'-X','utf8','tools/video_ffmpeg.py','render',
        'docs/handoff/ffmpeg/example.timeline.json','--output','outputs/local-video/from-git.webm'],cwd=checkout,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode('utf-8','replace'))
    delivery=json.loads((checkout/'outputs/local-video/from-git-source/delivery.json').read_bytes())
    assert delivery['frames']==50 and delivery['fullDecodedFrames']==50 and delivery['width']==1920 and delivery['height']==1080
    save('clean-checkout.json',{'passed':True,'commit':commit,'filesExtractedFromCommit':files,'frames':delivery['frames'],
        'sha256':delivery['sha256'],'limits':'Isolated repository root with only Git files; Python/Pillow/FFmpeg supplied by the test environment as documented.'})
    print('Clean Git-only source checkout:50 decoded frames, no original-PC studio inputs')

def finalize():
    p=read('plan.json');assert read('clean-checkout.json')['passed']
    additions={}
    for path in ['outputs/laptop-handoff-2026-12-21/clean-checkout.json',
                 'outputs/laptop-handoff-2026-12-21/spec-validation.txt',
                 'docs/handoff/ffmpeg/ACCEPTANCE.md','openspec/changes/portable-laptop-ffmpeg/tasks.md']:
        additions[path]=(ROOT/path).read_bytes()
    new=m.create(p['commit'],[],additions,'Record isolated Git-only FFmpeg acceptance and completed handoff specifications')
    checked=read('clean-checkout.json')
    for path in checked['filesExtractedFromCommit']:
        assert git('rev-parse',p['commit']+':'+path)==git('rev-parse',new+':'+path),'Tested input changed during evidence recording'
    p['commit']=new;p['changedPaths']=sorted(set(p['changedPaths'])|set(additions))
    p['fileSha256'].update({path:hashlib.sha256(data).hexdigest() for path,data in additions.items()})
    save('plan.json',p);print('Final handoff with acceptance evidence:',new)

def publish():
    p=read('plan.json');assert refs()==p['before'],'Remote refs changed; reconcile without force'
    assert read('clean-checkout.json')['passed']
    for path,sha in p['fileSha256'].items():assert hashlib.sha256(git('show',p['commit']+':'+path)).hexdigest()==sha
    git('push','origin',p['commit']+':'+REF)
    after=refs();assert after==p['before']|{REF:p['commit']}
    git('update-ref',REF,p['commit'])
    save('publication.json',{'commit':p['commit'],'ref':REF,'before':p['before'],'after':after,
        'mainAndAllExistingRefsUnchanged':True,'force':False,'prompt':'docs/handoff/NEW_CHAT_PROMPT.md'})
    print('Published handoff branch:',p['commit'],'main/authors unchanged')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','clean_check','finalize','publish'])
    globals()[ap.parse_args().mode]()
