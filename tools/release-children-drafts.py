"""Publish exactly garden-v4 and school-v5 in Evgenii; guard fresh refs and untouched scenes."""
import argparse,copy,datetime,hashlib,importlib.util,json,os,pathlib,re,shutil,subprocess,sys,uuid,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1];STATIC=ROOT/'outputs/eco-bunino-hugo/static';OUT=ROOT/'outputs/children-drafts-release';STUDIO=ROOT.parent/'Самолет - видеостудия/10-emtalk-interludes'
AUTHOR='refs/heads/codex/edit/evgeniiz';DOC='workspaces/evgeniiz/presentation-edits.json';PREFIX='outputs/eco-bunino-hugo/static/';CHANGE=ROOT/'openspec/changes/publish-children-drafts'
FILMS=[
 {'id':'garden-v4-draft','scene':'E01.3','version':'v4','title':'Детский сад','source':'children-review-v4/garden-v4','file':'garden.webm','src':'media/editor/garden-v4-draft-abc9a74c.webm','sha256':'abc9a74c1fc5eb75738b90f1637731fd43e86e180b40e5b223012a1996a308ec','bytes':6500507,'seconds':27.96,'frames':699,'count':10,'poster':'frames.jpg','files':['frames.jpg','probe.json','garden.drp','resolve-receipt.json'],'description':'Маша представляет игру на площадке. Затем показаны исходные материалы детского сада и карта.','note':'Черновик v4 для обсуждения. Время 5 минут нужно проверить от выбранного корпуса. Статусы садов, количество мест и срок 2029 переданы по исходным материалам; их актуальность нужно подтвердить. Сдача здания не равна началу занятий. Анимационная история иллюстрирует возможный опыт ребенка.'},
 {'id':'school-v5-draft','scene':'E01.1','version':'v5','title':'Школа','source':'children-review-v5/school-v5','file':'school.webm','src':'media/editor/school-v5-draft-fac02796.webm','sha256':'fac027961cdffbc7f74b884e4e8454a78e2e5ef67356c1db1c300b2c518f7cdf','bytes':11788067,'seconds':34.12,'frames':853,'count':14,'poster':'review.jpg','files':['review.jpg','probe.json','school.drp','resolve-receipt.json','NOTES.md','notebook-art.png'],'description':'Тим представляет занятия и выступление, рисует робота и возвращается к разговору с мамой. Показана исходная карта школ.','note':'Черновик v5 для обсуждения. Статусы школ, вместимость и сроки 2027/2029 переданы по исходным материалам и требуют актуального подтверждения. Наличие оборудования не гарантирует запись в робокласс. Уточните возраст, условия зачисления и доступность занятий. Анимационная история иллюстрирует возможный опыт ребенка.'}
]
spec=importlib.util.spec_from_file_location('safe_pub',ROOT/'tools/publish-video-review-increment.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def read(p):return json.loads(p.read_bytes())
def write(p,d):m.write(p,d)
def clean(t):return t.replace('ё','е').replace('Ё','Е').replace('—','-')
def pkg(f):return ROOT/'content/meeting-2026-12-19'/f['id']
def sid(k):
 try:return json.loads(k)[1]
 except:return None
def expected_record(old,f):
 r=copy.deepcopy(old);r['images']['hero']['src']=f['src'];r['fields'].pop('media-chapters-hero',None);r['fields']['video-autostart-delay-ms']='2000';r['fields']['title']='Черновик · '+clean(old['fields'].get('title')or f['title']);r['fields']['manager-cue-proof']=old['fields'].get('manager-cue-proof','')+'\n\n'+f['note'];return r
def prepare():
 assert not(OUT/'candidate.json').exists(),'Prepared revision exists; do not replay over author edits'
 refs=m.refs();assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main'];assert not m.git('diff','--cached','--name-only').strip()
 before=json.loads(m.git('show',refs[AUTHOR]+':'+DOC));d=copy.deepcopy(before);keys=[];manifests=[]
 cat=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));gallery=read(STATIC/'video-review-data.json')
 for f in FILMS:
  source=STUDIO/f['source'];video=source/f['file'];assert video.stat().st_size==f['bytes'] and hashlib.sha256(video.read_bytes()).hexdigest()==f['sha256']
  probe=read(source/'probe.json');assert len(probe['streams'])==1 and probe['streams'][0]['codec_name']=='vp9' and int(probe['streams'][0]['nb_read_frames'])==f['frames']
  chapters=[{'time':float(c['start_time']),'title':clean(c['tags']['title'])}for c in probe['chapters']]
  for c in chapters:
   if c['time']==19.6 and f['scene']=='E01.3':c['title']='Карта садов: статусы и сроки'
   if c['time']==25.16 and f['scene']=='E01.1':c['title']='Карта школ: статусы и сроки'
  assert len(chapters)==f['count'] and chapters[0]['time']==0 and all(0<=c['time']<f['seconds'] for c in chapters)
  found=[k for k in d['scenes']if sid(k)==f['scene']];assert len(found)==1;key=found[0];keys.append(key);oldsrc=d['scenes'][key]['images']['hero']['src'];d['scenes'][key]=expected_record(d['scenes'][key],f)
  dest=STATIC/f['src'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(video,dest)
  package=pkg(f);package.mkdir(parents=True,exist_ok=True)
  for name in f['files']:shutil.copyfile(source/name,package/name)
  issues=['Черновик для обсуждения, не готовый материал для продажи.','Актуальность чисел, статусов и сроков отдельно не подтверждена.','Исходные титры сохранены без изменения бинарного мастера; нормализация е остается на следующую итерацию.']
  manifest={**{k:f[k]for k in ['id','title','version','scene','src','bytes','sha256','seconds','frames']},'status':'draft','clientReady':False,'workspace':'evgeniiz','fps':25,'width':1920,'height':1080,'chapters':chapters,'previousSrc':oldsrc,'managerNote':f['note'],'issues':issues,'excluded':['school-v4']};manifests.append(manifest);write(package/'manifest.json',manifest)
  (package/'README.md').write_text('# '+f['title']+' · черновик '+f['version']+'\n\n'+f['description']+'\n\n'+f['note']+'\n\nИсходный WebM перенесен без перекодирования. SHA-256: '+f['sha256']+'.\n\nSchool-v4 не входит в поставку. Остальные сцены и графы не меняются. Исходники монтажа сохранены.\n',encoding='utf-8')
  cat['chapters'][f['src']]=[[c['time'],c['title']]for c in chapters];cat['sources'][f['src']]=(package/'manifest.json').relative_to(ROOT).as_posix()
  if f['src']not in cat['currentEvgeniiPaths']:cat['currentEvgeniiPaths'].append(f['src'])
  assert not any(i['id']==f['id']for i in gallery['latest']);gallery['latest'].insert(0,{'id':f['id'],'title':f['title']+' · черновик','version':f['version']+' · черновик','status':'draft','src':f['src'],'seconds':f['seconds'],'bytes':f['bytes'],'sha256':f['sha256'],'chapters':chapters,'description':f['description']+' Только для совместного обсуждения.','issues':issues,'currentSrc':oldsrc,'scene':f['scene'],'poster':(package/f['poster']).relative_to(ROOT).as_posix()})
  target=STATIC/package.relative_to(ROOT);target.mkdir(parents=True,exist_ok=True)
  for name in [f['poster'],'manifest.json','README.md']:shutil.copyfile(package/name,target/name)
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();write(OUT/'refs-before.json',refs);write(OUT/'before.json',before);write(OUT/'candidate.json',d);write(OUT/'plan.json',{'changedKeys':keys,'films':manifests,'excluded':['school-v4'],'refsBefore':refs})
 for p in[ROOT/DOC,STATIC/DOC]:write(p,d)
 write(ROOT/'content/video-chapters.json',cat);(STATIC/'video-chapters-data.js').write_text('// Compiled from content/video-chapters.json. Manager-only chapter labels.\nwindow.PresenterVideoChapterData='+json.dumps(cat['chapters'],ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
 p=STATIC/'index.html';p.write_text(re.sub(r'video-chapters-data\.js\?v=[^"\s]+','video-chapters-data.js?v=0.36.4-children-drafts',p.read_text(encoding='utf-8')),encoding='utf-8');gallery['edition']='2026-12-20-children-drafts';write(STATIC/'video-review-data.json',gallery);print('Prepared exactly E01.1 v5 and E01.3 v4 as drafts')
def media_check():
 sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
 ff=imageio_ffmpeg.get_ffmpeg_exe();checks=[]
 for f in FILMS:
  p=ROOT/f['src'];r=subprocess.run([ff,'-v','error','-xerror','-i',str(p),'-f','null','-'],capture_output=True);(OUT/(f['id']+'-decode.txt')).write_bytes(r.stderr);assert r.returncode==0
  rd=imageio_ffmpeg.read_frames(str(p));meta=next(rd);rd.close();assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-f['seconds'])<.05
  sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==f['sha256']and p.stat().st_size==f['bytes'];checks.append({'id':f['id'],'ok':True,'completeDecode':True,'sha256':sha,'bytes':p.stat().st_size,'seconds':meta['duration'],'size':meta['size'],'fps':meta['fps']})
 write(OUT/'media-checks.json',checks);print('Both complete decodes and exact hashes passed')
def paths():
 rows=[DOC,PREFIX+DOC,'content/video-chapters.json','tools/release-children-drafts.py','tools/check-children-drafts.cjs']
 for f in FILMS:
  rows.extend([f['src'],PREFIX+f['src']])
  for folder in[pkg(f),STATIC/pkg(f).relative_to(ROOT)]:rows.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
 for name in ['index.html','video-chapters-data.js','video-review-data.json']:rows.extend([name,PREFIX+name])
 rows.extend(p.relative_to(ROOT).as_posix()for p in CHANGE.rglob('*')if p.is_file())
 for name in ['refs-before.json','plan.json','scope-checks.json','media-checks.json','local-checks.json','gemma-request.json','gemma-response.json','gemma-adjudication.md','REPORT.md']:rows.append((OUT/name).relative_to(ROOT).as_posix())
 rows.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob('local-*.jpg'));return sorted(set(rows))
def verify():
 refs=read(OUT/'refs-before.json');fresh=m.refs();assert all(fresh[r]==refs[r]for r in['refs/heads/main',AUTHOR]),'Fresh edits; reconcile without force'
 before=read(OUT/'before.json');d=read(OUT/'candidate.json');keys=read(OUT/'plan.json')['changedKeys'];assert len(keys)==2
 assert {k for k in before['scenes'].keys()|d['scenes'].keys()if before['scenes'].get(k)!=d['scenes'].get(k)}==set(keys)
 for f in FILMS:
  key=next(k for k in keys if sid(k)==f['scene']);assert d['scenes'][key]==expected_record(before['scenes'][key],f);assert hashlib.sha256((ROOT/f['src']).read_bytes()).hexdigest()==f['sha256']
 stripped=copy.deepcopy(d);stripped['scenes']=before['scenes'];stripped['revision']=before['revision'];stripped['updatedAt']=before['updatedAt'];assert stripped==before
 assert read(ROOT/DOC)==d and read(STATIC/DOC)==d
 qa=read(OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);assert all(c['ok']for c in read(OUT/'media-checks.json'));assert read(OUT/'gemma-response.json')['content'].strip()
 oldcat=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));cat=read(ROOT/'content/video-chapters.json');assert all(cat['chapters'].get(k)==v for k,v in oldcat['chapters'].items())
 oldgallery=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'));gallery=read(ROOT/'video-review-data.json');assert gallery['current']==oldgallery['current'];assert gallery['latest'][2:]==oldgallery['latest'];assert len(gallery['latest'])==12
 owned=paths();write(OUT/'scope-checks.json',{'onlyScenes':['E01.1','E01.3'],'allOtherRecordsExact':True,'topLevelMetadataOnlyRevisionAndTime':True,'oldChaptersExact':True,'oldGalleryExact':True,'schoolV4Excluded':True,'paths':len(owned)})
 assert all((ROOT/p).is_file()for p in owned);assert max((ROOT/p).stat().st_size for p in owned)<100*1024**2
 for p in owned:
  if not p.startswith(PREFIX)and(ROOT/PREFIX/p).exists():assert(ROOT/p).read_bytes()==(ROOT/PREFIX/p).read_bytes(),p
 assert not m.git('diff','--cached','--name-only').strip();print('Scoped checks passed:',len(owned),'paths')
def advance(main,old):
 branch=m.git('symbolic-ref','-q','HEAD').decode().strip();assert branch.startswith('refs/heads/codex/');m.git('update-ref',branch,main,old);m.git('reset','--mixed',main)
def guarded_push(refs,owned,message):
 main=m.create(refs['refs/heads/main'],owned,message);author=m.create(refs[AUTHOR],owned,message+' for Evgenii',main)
 for old,new in [(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(owned)
  assert set(m.git('diff','--name-only',old,new,'--','workspaces').decode().splitlines())<={DOC}
  for path in ['presentation-edits.json','team','workspace-registry.json','team-state.json']:assert not m.git('diff',old,new,'--',path)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(r)for r,s in refs.items()if r not in ['refs/heads/main',AUTHOR]);advance(main,refs['refs/heads/main']);return main,author,after
def publish():
 verify();refs=m.refs();main,author,after=guarded_push(refs,paths(),'Publish school v5 and garden v4 as Evgenii review drafts');write(OUT/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'draft':True,'onlyScenes':['E01.1','E01.3'],'otherAuthorsUnchanged':True,'refsBefore':refs,'refsAfter':after});print(json.dumps({'main':main,'author':author}))
def public_media():
 checks=[];base='https://evgenii42.github.io/sales-presenter-demo/'
 for f in FILMS:
  url=base+f['src'];data=urllib.request.urlopen(url+'?verify='+f['sha256'][:8],timeout=60).read();sha=hashlib.sha256(data).hexdigest();assert sha==f['sha256'] and len(data)==f['bytes'];checks.append({'id':f['id'],'url':url,'bytes':len(data),'sha256':sha,'ok':True})
 write(OUT/'public-media-checks.json',checks);raw='https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/codex/edit/evgeniiz/'+DOC;d=json.load(urllib.request.urlopen(raw+'?verify='+str(uuid.uuid4()),timeout=60));assert d==read(OUT/'candidate.json');write(OUT/'public-author-document-check.json',{'ok':True,'exactCandidate':True,'revision':d['revision']});print('Public bytes and raw author document exact')
def record_public_acceptance():
 release=read(OUT/'publication.json');refs=m.refs();assert refs['refs/heads/main']==release['main']and refs[AUTHOR]==release['author'];qa=read(OUT/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);assert all(c['ok']for c in read(OUT/'public-media-checks.json'))
 owned=['tools/release-children-drafts.py','tools/check-children-drafts.cjs','openspec/changes/publish-children-drafts/tasks.md','content/meeting-2026-12-19/children-drafts/PUBLISHED_CHILDREN_DRAFTS.md']+[(OUT/n).relative_to(ROOT).as_posix()for n in ['REPORT.md','publication.json','public-checks.json','public-media-checks.json','public-author-document-check.json']];owned.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob('public-*.jpg'))
 main=m.create(refs['refs/heads/main'],owned,'Record public verification of two children drafts');author=m.create(refs[AUTHOR],owned,'Record verified children draft URLs',main)
 for old,new in [(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(owned)
  for path in ['media','workspaces','team','presentation-edits.json','index.html','video-chapters-data.js','video-review-data.json']:assert not m.git('diff',old,new,'--',path)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(r)for r,s in refs.items()if r not in ['refs/heads/main',AUTHOR]);advance(main,refs['refs/heads/main']);write(OUT/'acceptance-publication.json',{'main':main,'author':author,'metadataOnly':True,'runtimeAndAuthorDocExact':True,'publicChecks':len(qa['checks'])});print(json.dumps({'main':main,'author':author,'metadataOnly':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','media_check','verify','publish','public_media','record_public_acceptance']);globals()[p.parse_args().mode]()
