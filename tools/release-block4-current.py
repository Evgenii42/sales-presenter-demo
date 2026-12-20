"""Publish the current ten-film route package with eight media updates only."""
import argparse,copy,datetime,hashlib,importlib.util,json,os,pathlib,re,shutil,subprocess,sys,uuid,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1];STATIC=ROOT/'outputs/eco-bunino-hugo/static';OUT=ROOT/'outputs/block4-current-release';SOURCE=pathlib.Path('C:/Users/ZEA/Documents/Codex/2026-12-19/samolet-video-10-emtalk-interludes/outputs/block4');PKG=ROOT/'content/meeting-2026-12-20/block4-current';CHANGE=ROOT/'openspec/changes/publish-current-route-films';AUTHOR='refs/heads/codex/edit/evgeniiz';DOC='workspaces/evgeniiz/presentation-edits.json';PREFIX='outputs/eco-bunino-hugo/static/';BASE='https://evgenii42.github.io/sales-presenter-demo/'
spec=importlib.util.spec_from_file_location('previous_release',ROOT/'tools/release-block4-routes-r02.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old);m=old.m
read=old.read;write=old.write;clean=old.clean;sid=old.sid
ALL=['U05','T01.1','T01.2','T01.3','T02.1','T02.2','T02.3','T02.4','T02.5','T02.6'];CHANGED=['U05','T01.2','T01.3','T02.2','T02.3','T02.4','T02.5','T02.6'];NEW_STATIC=['T02.2','T02.3','T02.5'];PARK_SOURCE='https://um.mos.ru/places/park-na-pravom-beregu-reki-desny/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def expected(record,f):
 d=copy.deepcopy(record);hero=d.setdefault('images',{}).setdefault('hero',{});hero.update({'src':f['src'],'kind':'video','fit':'contain','muted':True,'loop':False});d['fields'].pop('media-chapters-hero',None);d['fields']['video-autostart-delay-ms']='2000';d['fields']['route-review']='v1'
 if f['scene']in['T02.3','T02.4','T02.5']and d.get('captions'):d['fields']['video-caption-placement']='below'
 return d
def ffmpeg():
 sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
 return imageio_ffmpeg,imageio_ffmpeg.get_ffmpeg_exe()
def prepare():
 assert not(OUT/'candidate.json').exists(),'Prepared revision exists: never replay over new edits';refs=m.refs();assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main'];assert not m.git('diff','--cached','--name-only').strip();before=json.loads(m.git('show',refs[AUTHOR]+':'+DOC));d=copy.deepcopy(before);source=read(SOURCE/'chapters.json');assert list(source)==ALL
 gallery=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'));cat=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));old_latest=len(gallery['latest']);films=[];keys=[];new_cards=[];PKG.mkdir(parents=True,exist_ok=True);_,ff=ffmpeg()
 for id in ALL:
  s=source[id];video=SOURCE/(id+'.webm');digest=sha(video);assert digest==s['sha256'];shots=s['shots'];assert shots[0]['frame']==0 and all(a['frame']+a['count']==b['frame']for a,b in zip(shots,shots[1:]))and shots[-1]['frame']+shots[-1]['count']==s['frames']
  found=[k for k in before['scenes']if sid(k)==id];assert found;primary=next(k for k in found if json.loads(k)[4]==0);previous=before['scenes'][primary].get('images',{}).get('hero',{}).get('src');changed=id in CHANGED
  if changed:src='media/editor/route-'+id.lower().replace('.','-')+'-current-'+digest[:8]+'.webm'
  else:assert previous and sha(ROOT/previous)==digest;src=previous
  f={'scene':id,'id':'route-current-'+id.lower().replace('.','-'),'title':clean(s['title']),'src':src,'changed':changed,'sha256':digest,'bytes':video.stat().st_size,'frames':s['frames'],'seconds':s['frames']/25,'fps':25,'width':1920,'height':1080,'previousSrc':previous,'chapters':[{'time':shot['frame']/25,'title':clean(shot['chapter'])}for shot in shots]}
  if changed:
   # Update saved aliases of the same original visual; retain independently authored answer visuals.
   affected=[k for k in found if k==primary or before['scenes'][k].get('images',{}).get('hero',{}).get('src')==previous];f['keys']=affected
   for k in affected:d['scenes'][k]=expected(before['scenes'][k],f);keys.append(k)
   target=STATIC/src;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(video,target)
   cat['chapters'][src]=[[c['time'],c['title']]for c in f['chapters']];cat['sources'][src]=(PKG/'manifest.json').relative_to(ROOT).as_posix()
   if src not in cat['currentEvgeniiPaths']:cat['currentEvgeniiPaths'].append(src)
   new_cards.append({k:f[k]for k in ['id','title','scene','src','seconds','bytes','sha256','chapters']});new_cards[-1].update({'version':'Парк · r05'if id not in NEW_STATIC else'Семейный альбом · r01','status':'working','hideStatus':True,'description':'Две истории поездок из квартала. Действующие маршруты и будущие возможности показаны отдельно.','currentSrc':previous})
  else:
   assert cat['chapters'][src]==[[c['time'],c['title']]for c in f['chapters']];f['keys']=[];f['id']=next(item['id']for item in gallery['latest']if item['src']==src)
  # Capture a frame from the actual current master; old source contact sheets are stale for park edits.
  park=next((c for c in f['chapters']if re.search('набережн|спустим|берег|горк',c['title'],re.I)),f['chapters'][0]);at=min(park['time']+.5,f['seconds']-.1);poster=PKG/(id+'.jpg');r=subprocess.run([ff,'-v','error','-ss',str(at),'-i',str(video),'-frames:v','1','-vf','scale=960:-2','-q:v','3','-y',str(poster)],capture_output=True);assert r.returncode==0
  if changed:new_cards[-1]['poster']=poster.relative_to(ROOT).as_posix()
  films.append(f)
 assert sum(f['frames']for f in films)==9765 and sum(len(f['chapters'])for f in films)==86;assert len(new_cards)==8 and len(keys)==13
 for name in ['chapters.json','production.md','route-facts.json','photo-manifest.json','storyboard.json','resolve-receipt.json','routes.drp']:shutil.copyfile(SOURCE/name,PKG/name)
 for name in ['park/photos.md','troitsk/sources.md','extra/author-context.json','extra/notes.md','extra/extra.drp','extra/resolve-receipt.json','city-r02/all-places.png']:
  target=PKG/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(SOURCE/name,target)
 credit=clean((SOURCE/'photo-credits.html').read_text('utf-8'));credit+='<section id="park-credits"><h2>Парк «Правый берег Десны»</h2><p>Фотографии: программа «Мой район». Для роликов снимки кадрированы и масштабированы.</p><p><a href="'+PARK_SOURCE+'">Первоисточник фотографий и подписи</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p></section>';(PKG/'photo-credits.html').write_text(credit,'utf-8')
 html=clean((SOURCE/'index.html').read_text('utf-8'))
 for f in films:html=re.sub(r'src="(?:[A-Za-z0-9-]+/)?'+re.escape(f['scene'])+r'\.webm"','src="../../../'+f['src']+'"',html)
 reference='media/editor/75c0742d-0085-56dd-b191-498f45657153.webm';assert sha(ROOT/reference)==sha(SOURCE/'city-reference.webm');html=html.replace('src="city-reference.webm"','src="../../../'+reference+'"')
 # Display the actual preserved author references, not the older copies embedded in the source preview.
 for f in films:
  primary=next(k for k in before['scenes']if sid(k)==f['scene']and json.loads(k)[4]==0);fields=before['scenes'][primary]['fields'];cue=clean(fields.get('manager-cue','')).replace('\n','<br>');proof=clean(fields.get('manager-cue-proof','')).replace('\n','<br>');pattern=r'(<article id="'+re.escape(f['scene'])+r'">.*?<details><summary>Справка из авторской версии</summary>).*?(</details>)';html,n=re.subn(pattern,lambda match:match[1]+'<p>'+cue+'</p><p>'+proof+'</p>'+match[2],html,flags=re.S);assert n==1,f['scene']
 assert PARK_SOURCE in html;(PKG/'index.html').write_text(html,'utf-8');write(PKG/'manifest.json',{'workspace':'evgeniiz','frames':9765,'chapters':86,'changedScenes':CHANGED,'films':films,'sourceMastersExact':True,'parkSource':PARK_SOURCE});(PKG/'README.md').write_text('# Маршруты: актуальный комплект\n\nДесять фильмов, восемь замен. Два прежних WebM переиспользуются по прежним адресам. Новые WebM перенесены без перекодирования. Менеджерские справки, заголовки, верхние иконки, варианты, плашки, координаты, графы и интерактивные экраны сохранены. Управление и главы доступны только менеджеру.\n\n[Фотографии парка, программа «Мой район»]('+PARK_SOURCE+') · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Будущая поездка до Троицка отделена от сегодняшних маршрутов и от подхода до парка.\n','utf-8')
 gallery['latest']=new_cards+gallery['latest'];gallery['edition']='2026-12-20-block4-current';write(STATIC/'video-review-data.json',gallery);d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();write(OUT/'refs-before.json',refs);write(OUT/'before.json',before);write(OUT/'candidate.json',d);write(OUT/'plan.json',{'films':films,'changedKeys':keys,'changedScenes':CHANGED,'oldLatestCount':old_latest,'originalCurrentCount':len(gallery['current']),'frames':9765,'chapters':86})
 for p in [ROOT/DOC,STATIC/DOC]:write(p,d)
 write(ROOT/'content/video-chapters.json',cat);(STATIC/'video-chapters-data.js').write_text('// Compiled from content/video-chapters.json. Manager-only chapter labels.\nwindow.PresenterVideoChapterData='+json.dumps(cat['chapters'],ensure_ascii=False,indent=2)+';\n','utf-8');p=STATIC/'index.html';index=re.sub(r'video-chapters-data\.js\?v=[^"\s]+','video-chapters-data.js?v=0.37-block4-current',p.read_text('utf-8'));index=re.sub(r'(?<![\w-])editor\.(js|css)\?v=[^"\s]+',lambda match:'editor.'+match[1]+'?v=0.37-video-notes-below1',index);index=re.sub(r'slide-meta\.js\?v=[^"\s]+','slide-meta.js?v=0.37-video-notes-below1',index);p.write_text(index,'utf-8')
 target=STATIC/PKG.relative_to(ROOT)
 for p in PKG.rglob('*'):
  if p.is_file():dest=target/p.relative_to(PKG);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 print(json.dumps({'films':10,'changedMovies':8,'records':len(keys),'frames':9765,'chapters':86}))
def media_check():
 imageio_ffmpeg,ff=ffmpeg();checks=[]
 for f in read(OUT/'plan.json')['films']:
  p=ROOT/f['src'];r=subprocess.run([ff,'-v','error','-xerror','-i',str(p),'-progress','pipe:1','-nostats','-f','null','-'],capture_output=True);(OUT/(f['scene']+'-decode.txt')).write_bytes(r.stderr);assert r.returncode==0;frames=int(re.findall(rb'frame=(\d+)',r.stdout)[-1]);assert frames==f['frames'];rd=imageio_ffmpeg.read_frames(str(p));meta=next(rd);rd.close();assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-f['seconds'])<.06;assert sha(p)==f['sha256']and p.stat().st_size==f['bytes'];checks.append({'scene':f['scene'],'ok':True,'fullDecode':True,'frames':frames,'sha256':f['sha256'],'bytes':f['bytes'],'seconds':meta['duration']})
 write(OUT/'media-checks.json',checks);print('All 10 films completely decoded; 9765 frames and hashes exact')
def paths():
 p=[DOC,PREFIX+DOC,'content/video-chapters.json','tools/release-block4-current.py','tools/check-block4-current.cjs','tools/check-video-note-layout.cjs','tools/sync-video-note-runtime.py']
 for f in read(OUT/'plan.json')['films']:
  if f['changed']:p.extend([f['src'],PREFIX+f['src']])
 for n in ['index.html','video-chapters-data.js','video-review-data.json','editor.js','editor.css','slide-meta.js']:p.extend([n,PREFIX+n])
 for folder in [PKG,STATIC/PKG.relative_to(ROOT),CHANGE]:p.extend(x.relative_to(ROOT).as_posix()for x in folder.rglob('*')if x.is_file())
 for n in ['refs-before.json','plan.json','scope-checks.json','media-checks.json','local-checks.json','local-layout-checks.json','gemma-request.json','gemma-response.json','gemma-followup-request.json','gemma-followup-response.json','source-access-check.json','gemma-adjudication.md','REPORT.md']:p.append((OUT/n).relative_to(ROOT).as_posix())
 p.extend(x.relative_to(ROOT).as_posix()for x in OUT.glob('local-*.jpg'));return sorted(set(p))
def verify():
 refs=read(OUT/'refs-before.json');assert m.refs()==refs,'Fresh edits: reconcile without force';before=read(OUT/'before.json');d=read(OUT/'candidate.json');plan=read(OUT/'plan.json');assert {k for k in before['scenes'].keys()|d['scenes'].keys()if before['scenes'].get(k)!=d['scenes'].get(k)}==set(plan['changedKeys']);assert len(plan['changedKeys'])==13
 for f in plan['films']:
  for k in f['keys']:
   a=before['scenes'][k];b=d['scenes'][k];assert b==expected(a,f)
   assert all(b['fields'].get(field)==value for field,value in a['fields'].items()if field not in ['media-chapters-hero','video-autostart-delay-ms','route-review'])
   for prop in ['objects','captions','positions']:assert b.get(prop)==a.get(prop)
 stripped=copy.deepcopy(d);stripped['scenes']=before['scenes'];stripped['revision']=before['revision'];stripped['updatedAt']=before['updatedAt'];assert stripped==before;assert read(ROOT/DOC)==d and read(STATIC/DOC)==d
 qa=read(OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);layout=read(OUT/'local-layout-checks.json');assert not layout['errors']and all(c['ok']for c in layout['checks']);assert all(c['ok']for c in read(OUT/'media-checks.json'));assert read(OUT/'gemma-response.json')['content'].strip()
 cat=read(ROOT/'content/video-chapters.json');prior=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));assert all(cat['chapters'].get(k)==v for k,v in prior['chapters'].items());gallery=read(ROOT/'video-review-data.json');prior=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'));assert gallery['latest'][8:]==prior['latest']and gallery['current']==prior['current']
 # The freshly published common need-selection fix is not touched by a content release.
 for name in ['manager.js','route-graph.js',PREFIX+'manager.js',PREFIX+'route-graph.js']:assert m.git('hash-object',str(ROOT/name))==m.git('rev-parse',refs['refs/heads/main']+':'+name)
 owned=paths();write(OUT/'scope-checks.json',{'changedScenes':CHANGED,'records':13,'allManagerFieldsExact':True,'objectsCaptionsPositionsExact':True,'interactiveDefinitionsExact':True,'graphsNeedsAndLayoutExact':True,'unrelatedRecordsExact':True,'twoUnchangedFilmsExact':True,'oldGalleryAndChapterDefaultsExact':True,'commonNeedsFixExact':True,'paths':len(owned)})
 for p in owned:
  assert(ROOT/p).is_file()and(ROOT/p).stat().st_size<100*1024**2
  if not p.startswith(PREFIX)and(ROOT/PREFIX/p).exists():assert(ROOT/p).read_bytes()==(ROOT/PREFIX/p).read_bytes(),p
 assert not m.git('diff','--cached','--name-only').strip();print('Eight-film replacement scope and all protected data exact')
def publish():
 verify();refs=m.refs();main,author,after=old.push(refs,paths(),'Publish current ten-film route set with eight updates');write(OUT/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'otherAuthorsUnchanged':True,'refsBefore':refs,'refsAfter':after});print(json.dumps({'main':main,'author':author}))
def public_media():
 checks=[]
 for f in read(OUT/'plan.json')['films']:
  url=BASE+f['src'];data=urllib.request.urlopen(url+'?verify='+f['sha256'][:8],timeout=60).read();digest=hashlib.sha256(data).hexdigest();assert digest==f['sha256']and len(data)==f['bytes'];checks.append({'scene':f['scene'],'url':url,'sha256':digest,'bytes':len(data),'ok':True})
 write(OUT/'public-media-checks.json',checks);url='https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/codex/edit/evgeniiz/'+DOC;d=json.load(urllib.request.urlopen(url+'?verify='+str(uuid.uuid4()),timeout=60));assert d==read(OUT/'candidate.json');write(OUT/'public-author-document-check.json',{'ok':True,'exactCandidate':True,'revision':d['revision']});print('All ten public files and author JSON exact')
def record():
 release=read(OUT/'publication.json');refs=m.refs();assert refs==release['refsAfter'];qa=read(OUT/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);shared=read(OUT/'public-shared-needs.json');assert not shared['errors']and all(c['ok']for c in shared['checks']);assert all(c['ok']for c in read(OUT/'public-media-checks.json'))
 owned=['tools/release-block4-current.py','tools/check-block4-current.cjs',(PKG/'PUBLISHED_BLOCK4_CURRENT.md').relative_to(ROOT).as_posix()]+[(OUT/n).relative_to(ROOT).as_posix()for n in ['REPORT.md','publication.json','runtime-sync.json','public-shared-needs.json','public-checks.json','public-media-checks.json','public-author-document-check.json']];owned.extend(x.relative_to(ROOT).as_posix()for x in CHANGE.rglob('*')if x.is_file());owned.extend(x.relative_to(ROOT).as_posix()for x in OUT.glob('public-*.jpg'));main=m.create(refs['refs/heads/main'],owned,'Record public checks of current route films');author=m.create(refs[AUTHOR],owned,'Record current route film URLs for Evgenii',main)
 for parent,commit in [(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',parent,commit).decode().splitlines())<=set(owned)
  for name in ['media','workspaces','team','presentation-edits.json','index.html','manager.js','route-graph.js','video-chapters-data.js','video-review-data.json']:assert not m.git('diff',parent,commit,'--',name)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(ref)for ref,s in refs.items()if ref not in ['refs/heads/main',AUTHOR]);old.advance(main,refs['refs/heads/main']);write(OUT/'acceptance-publication.json',{'main':main,'author':author,'metadataOnly':True,'runtimeAndAuthorDocExact':True,'publicChecks':len(qa['checks'])});print(json.dumps({'main':main,'author':author,'metadataOnly':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','media_check','verify','publish','public_media','record']);globals()[p.parse_args().mode]()
