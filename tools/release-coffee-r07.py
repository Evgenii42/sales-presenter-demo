"""Scoped, immutable E03.1 publication using fresh author state and guarded atomic refs."""
import argparse,copy,datetime,hashlib,importlib.util,json,os,pathlib,re,shutil,subprocess,sys,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];STATIC=ROOT/'outputs/eco-bunino-hugo/static';OUT=ROOT/'outputs/coffee-for-two-r07-release';PKG=ROOT/'content/meeting-2026-12-19/coffee-for-two-r07'
SOURCE=ROOT.parent/'Самолет - видеостудия/10-emtalk-interludes/coffee-for-two-r07'
AUTHOR='refs/heads/codex/edit/evgeniiz';DOC='workspaces/evgeniiz/presentation-edits.json';PREFIX='outputs/eco-bunino-hugo/static/';SRC='media/editor/coffee-for-two-r07-8f14abed.webm';SHA='8f14abedf5b10b3efb327ff43e0b5adb0c348f411e5e4fba84b51f146f8553aa'
spec=importlib.util.spec_from_file_location('safe_publication',ROOT/'tools/publish-video-review-increment.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def read(p):return json.loads(p.read_bytes())
def write(p,d):m.write(p,d)
def sid(k):
 try:return json.loads(k)[1]
 except:return None
def clean(t):return t.replace('ё','е').replace('Ё','Е')
def prepare():
 assert not(OUT/'candidate.json').exists(),'Prepared release exists; do not replay over fresh author edits'
 refs=m.refs();assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main'],'Reconcile main first'
 assert not m.git('diff','--cached','--name-only').strip()
 video=SOURCE/'coffee-for-two.webm';assert video.stat().st_size==7505632 and hashlib.sha256(video.read_bytes()).hexdigest()==SHA
 probe=read(SOURCE/'probe.json');assert len(probe['streams'])==1 and probe['streams'][0]['codec_name']=='vp9' and int(probe['streams'][0]['nb_read_frames'])==708
 before=json.loads(m.git('show',refs[AUTHOR]+':'+DOC));doc=copy.deepcopy(before);keys=[k for k in doc['scenes']if k.startswith('[')and sid(k)=='E03.1'];assert len(keys)==1
 key=keys[0];oldsrc=doc['scenes'][key]['images']['hero']['src'];doc['scenes'][key]['images']['hero']['src']=SRC
 doc['scenes'][key]['fields'].pop('media-chapters-hero',None)
 doc['scenes'][key]['fields']['video-autostart-delay-ms']='2000';doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 chapters=[{'time':float(c['start_time']),'title':clean(c['tags']['title'])}for c in probe['chapters']];assert len(chapters)==10 and chapters[0]['time']==0
 OUT.mkdir(parents=True,exist_ok=True);PKG.mkdir(parents=True,exist_ok=True);write(OUT/'refs-before.json',refs);write(OUT/'before.json',before);write(OUT/'candidate.json',doc)
 for p in[ROOT/DOC,STATIC/DOC]:write(p,doc)
 dest=STATIC/SRC;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(video,dest)
 for n in ['curves.png','filmstrip.jpg','story.html','probe.json','resolve-receipt.json','coffee-for-two.drp','imagegen-prompt.txt','STATUS.md']:shutil.copyfile(SOURCE/n,PKG/n)
 manifest={'title':'Два кофе','version':'r07','workspace':'evgeniiz','scene':'E03.1','src':SRC,'seconds':28.32,'frames':708,'fps':25,'width':1920,'height':1080,'bytes':7505632,'sha256':SHA,'chapters':chapters,'previousSrc':oldsrc,'method':'Иллюстративная история, статичные планы и монтаж Resolve. Это не заявление о полноценной актерской анимации всех сцен.','userReview':'User requested publication of this final candidate; conversion effect not measured.'}
 write(PKG/'manifest.json',manifest);write(OUT/'plan.json',{'changedKeys':keys,'media':manifest,'refsBefore':refs})
 catalog=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));catalog['chapters'][SRC]=[[c['time'],c['title']]for c in chapters];catalog['sources'][SRC]='content/meeting-2026-12-19/coffee-for-two-r07/manifest.json'
 if SRC not in catalog['currentEvgeniiPaths']:catalog['currentEvgeniiPaths'].append(SRC)
 write(ROOT/'content/video-chapters.json',catalog);(STATIC/'video-chapters-data.js').write_text('// Compiled from content/video-chapters.json. Manager-only chapter labels.\nwindow.PresenterVideoChapterData='+json.dumps(catalog['chapters'],ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
 p=STATIC/'index.html';p.write_text(re.sub(r'video-chapters-data\.js\?v=[^"\s]+','video-chapters-data.js?v=0.36.3-coffee-r07',p.read_text(encoding='utf-8')),encoding='utf-8')
 gallery=read(STATIC/'video-review-data.json');assert not any(i['id']=='coffee-for-two-r07'for i in gallery['latest'])
 gallery['latest'].insert(0,{'id':'coffee-for-two-r07','title':'Два кофе','version':'r07','status':'review','src':SRC,'seconds':28.32,'bytes':7505632,'sha256':SHA,'chapters':chapters,'description':'Встреча с подругой, небольшая задержка и знакомые места своего двора. Финальная версия r07 для просмотра.','issues':['История иллюстративная. Художественные планы отделены от реальной фотографии квартала.'],'currentSrc':oldsrc,'scene':'E03.1','poster':'content/meeting-2026-12-19/coffee-for-two-r07/filmstrip.jpg'})
 gallery['edition']='2026-12-19-coffee-for-two-r07';write(STATIC/'video-review-data.json',gallery)
 p=STATIC/'video-review.html';html=p.read_text(encoding='utf-8');html=html.replace('Три новые объяснительные версии пока не приняты пользователем; пять остальных поставок имеют известные дефекты.','Статус и известные ограничения указаны у каждой версии.');p.write_text(html,encoding='utf-8')
 target=STATIC/PKG.relative_to(ROOT);target.mkdir(parents=True,exist_ok=True)
 for n in ['curves.png','filmstrip.jpg','story.html','manifest.json','README.md']:
  if(PKG/n).exists():shutil.copyfile(PKG/n,target/n)
 # The standalone story page uses the immutable deployed film and remains a viewing artifact.
 p=PKG/'story.html';html=clean(p.read_text(encoding='utf-8')).replace('src="coffee-for-two.webm"','src="../../../'+SRC+'"').replace('src="../../../../media/','src="../../../media/');p.write_text(html,encoding='utf-8');(target/'story.html').write_text(html,encoding='utf-8')
 print(json.dumps({'scene':'E03.1','chapterCount':len(chapters),'src':SRC,'revision':doc['revision']}))
def media_check():
 sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
 p=ROOT/SRC;ff=imageio_ffmpeg.get_ffmpeg_exe();r=subprocess.run([ff,'-v','error','-xerror','-i',str(p),'-f','null','-'],capture_output=True);(OUT/'full-decode.txt').write_bytes(r.stderr);assert r.returncode==0
 reader=imageio_ffmpeg.read_frames(str(p));meta=next(reader);reader.close();assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-28.32)<.05
 write(OUT/'media-checks.json',{'ok':True,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'completeDecode':True,'seconds':meta['duration'],'size':meta['size'],'fps':meta['fps']});print('Independent complete decode passed')
def paths():
 rows=[DOC,PREFIX+DOC,SRC,PREFIX+SRC,'content/video-chapters.json']
 for n in ['index.html','video-chapters-data.js','video-review.html','video-review-data.json']:rows.extend([n,PREFIX+n])
 for folder in[PKG,STATIC/PKG.relative_to(ROOT),ROOT/'openspec/changes/publish-coffee-for-two-r07']:
  rows.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
 rows.extend(['tools/release-coffee-r07.py','tools/check-coffee-r07.cjs'])
 for n in ['refs-before.json','plan.json','scope-checks.json','media-checks.json','local-checks.json','gemma-request.json','gemma-response.json','REPORT.md']:
  rows.append((OUT/n).relative_to(ROOT).as_posix())
 rows.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob('local-*.jpg'));return sorted(set(rows))
def verify():
 refs=read(OUT/'refs-before.json');fresh=m.refs();assert all(refs[r]==fresh[r]for r in['refs/heads/main',AUTHOR]),'Fresh author change: reconcile, do not overwrite'
 before=read(OUT/'before.json');d=read(OUT/'candidate.json');key=read(OUT/'plan.json')['changedKeys'][0]
 assert {k for k in before['scenes'].keys()|d['scenes'].keys()if before['scenes'].get(k)!=d['scenes'].get(k)}=={key};assert sid(key)=='E03.1'and before['layout']==d['layout']
 a=before['scenes'][key];b=d['scenes'][key];expected=copy.deepcopy(a);expected['images']['hero']['src']=SRC;expected['fields'].pop('media-chapters-hero',None);expected['fields']['video-autostart-delay-ms']='2000';assert expected==b
 assert read(ROOT/DOC)==d and read(STATIC/DOC)==d
 assert read(OUT/'media-checks.json')['ok']and read(OUT/'media-checks.json')['sha256']==SHA
 q=read(OUT/'local-checks.json');assert not q['errors']and all(c['ok']for c in q['checks']);assert read(OUT/'gemma-response.json')['content'].strip()
 oldcat=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'))['chapters'];newcat=read(ROOT/'content/video-chapters.json')['chapters'];assert all(newcat.get(k)==v for k,v in oldcat.items())
 owned=paths();write(OUT/'scope-checks.json',{'onlyScene':'E03.1','allOtherRecordsExact':True,'layoutExact':True,'oldChaptersExact':True,'paths':len(owned)})
 assert all((ROOT/p).is_file()for p in owned);assert max((ROOT/p).stat().st_size for p in owned)<100*1024**2
 for p in owned:
  if not p.startswith(PREFIX)and(ROOT/PREFIX/p).exists()and not p.endswith('/story.html'):assert(ROOT/p).read_bytes()==(ROOT/PREFIX/p).read_bytes(),p
 assert not m.git('diff','--cached','--name-only').strip();print('Scoped checks passed:',len(owned),'paths')
def publish():
 verify();refs=m.refs();owned=paths();main=m.create(refs['refs/heads/main'],owned,'Publish Two Coffees r07 in Evgenii E03.1');author=m.create(refs[AUTHOR],owned,'Use final Two Coffees r07 in E03.1',main)
 for old,new in[(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(owned)
  assert set(m.git('diff','--name-only',old,new,'--','workspaces').decode().splitlines())<={DOC}
  for path in ['presentation-edits.json','team','workspace-registry.json','team-state.json']:assert not m.git('diff',old,new,'--',path)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(r)for r,s in refs.items()if r not in['refs/heads/main',AUTHOR])
 write(OUT/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'onlyScene':'E03.1','otherAuthorsUnchanged':True,'refsBefore':refs,'refsAfter':after})
 branch=m.git('symbolic-ref','-q','HEAD').decode().strip();m.git('update-ref',branch,main,refs['refs/heads/main']);m.git('reset','--mixed',main);print(json.dumps({'main':main,'author':author}))
def record_public_acceptance():
 release=read(OUT/'publication.json');refs=m.refs();assert refs['refs/heads/main']==release['main']and refs[AUTHOR]==release['author'],'Fresh refs; do not overwrite'
 qa=read(OUT/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);assert read(OUT/'public-media-check.json')['sha256']==SHA
 owned=['tools/release-coffee-r07.py','tools/check-coffee-r07.cjs','openspec/changes/publish-coffee-for-two-r07/tasks.md','content/meeting-2026-12-19/coffee-for-two-r07/PUBLISHED_R07.md']+[(OUT/n).relative_to(ROOT).as_posix()for n in['REPORT.md','publication.json','public-checks.json','public-media-check.json','public-author-document-check.json','public-initial-preview-link.json','public-secondary-seek-timing.json','local-initial-unpublished-raw.json']]
 owned.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob('public-*.jpg'))
 main=m.create(refs['refs/heads/main'],owned,'Record public verification of Two Coffees r07');author=m.create(refs[AUTHOR],owned,'Record verified r07 URLs for Evgenii',main)
 for old,new in[(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(owned)
  for path in['media','workspaces','team','presentation-edits.json','index.html','video-chapters-data.js','video-review-data.json']:assert not m.git('diff',old,new,'--',path)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(r)for r,s in refs.items()if r not in['refs/heads/main',AUTHOR])
 write(OUT/'acceptance-publication.json',{'main':main,'author':author,'metadataOnly':True,'runtimeAndAuthorDocExact':True,'publicChecks':len(qa['checks']),'sha256':SHA})
 branch=m.git('symbolic-ref','-q','HEAD').decode().strip();m.git('update-ref',branch,main,refs['refs/heads/main']);m.git('reset','--mixed',main);print(json.dumps({'main':main,'author':author,'metadataOnly':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','media_check','verify','publish','record_public_acceptance']);globals()[p.parse_args().mode]()
