"""Guarded publication of six supplied block-4 films, preserving authored graphs and other scenes."""
import argparse,copy,datetime,hashlib,importlib.util,json,os,pathlib,re,shutil,subprocess,sys,uuid,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1];STATIC=ROOT/'outputs/eco-bunino-hugo/static';OUT=ROOT/'outputs/block4-routes-r02-release';SOURCE=ROOT.parent/'Самолет - видеостудия/10-emtalk-interludes/block4-routes-stories-r02';PKG=ROOT/'content/meeting-2026-12-20/block4-routes-r02';CHANGE=ROOT/'openspec/changes/publish-block4-routes-r02';AUTHOR='refs/heads/codex/edit/evgeniiz';DOC='workspaces/evgeniiz/presentation-edits.json';PREFIX='outputs/eco-bunino-hugo/static/';BASE='https://evgenii42.github.io/sales-presenter-demo/'
spec=importlib.util.spec_from_file_location('safe',ROOT/'tools/publish-video-review-increment.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
IDS=['U05','T01.1','T01.2','T01.3','T02.1','T02.6']
def read(p):return json.loads(p.read_bytes())
def write(p,d):m.write(p,d)
def clean(t):return t.replace('ё','е').replace('Ё','Е').replace('—','-')
def sid(k):
 try:return json.loads(k)[1]
 except:return None
def films():
 data=read(SOURCE/'chapters.json');assert list(data)==IDS
 result=[]
 for id in IDS:
  item=data[id];file=SOURCE/(id+'.webm');sha=hashlib.sha256(file.read_bytes()).hexdigest();assert sha==item['sha256'];shots=item['shots'];assert shots[0]['frame']==0 and all(a['frame']+a['count']==b['frame']for a,b in zip(shots,shots[1:])) and shots[-1]['frame']+shots[-1]['count']==item['frames']
  result.append({'id':'route-r02-'+id.lower().replace('.','-'),'scene':id,'title':clean(item['title']),'src':'media/editor/route-'+id.lower().replace('.','-')+'-r02-'+sha[:8]+'.webm','sha256':sha,'bytes':file.stat().st_size,'frames':item['frames'],'seconds':item['frames']/25,'fps':25,'width':1920,'height':1080,'chapters':[{'time':s['frame']/25,'title':clean(s['chapter'])}for s in shots]})
 assert sum(f['frames']for f in result)==5297 and sum(len(f['chapters'])for f in result)==50;return result
def proof(old,f):
 text=old['fields'].get('manager-cue-proof','')
 if f['scene']in['T01.2','T02.6']:
  assert text.startswith('Ролик:') and ' Все минуты' in text
  chosen=[0,2,4,5,8,9,13]if f['scene']=='T01.2'else[0,1,3,4,7,8,10]
  def stamp(t):return f'{int(t//60)}:{t%60:05.2f}'.rstrip('0').rstrip('.')
  lead='Главы: '+'; '.join(stamp(f['chapters'][i]['time'])+' - '+f['chapters'][i]['title']for i in chosen)+'.'
  text=lead+' Все минуты'+text.split(' Все минуты',1)[1]
  text=text.replace('Если общий ролик уже показывали в другой ветке, повтор не запускается автоматически; при необходимости нажмите «Воспроизвести».','Повторный показ этого ролика запускается кнопкой «Воспроизвести».')
 if f['scene']=='T01.3':
  text=text.replace('Ролик сначала показывает станцию','Карта в ролике показывает станцию')
  text=text.replace('Финал: больше вариантов для привычных маршрутов, без вопроса. Доставка 1920×932, текстовые слои2x.','В финале Илья приглашает Веру к себе. Расчетные минуты относятся к действующей станции, не к будущим Сосенкам.')
 return text
def expected(old,f):
 r=copy.deepcopy(old);r['images']['hero']['src']=f['src'];r['fields'].pop('media-chapters-hero',None);r['fields']['video-autostart-delay-ms']='2000'
 if f['scene']in['T01.2','T02.6','T01.3']:r['fields']['manager-cue-proof']=proof(old,f)
 return r
def prepare():
 assert not(OUT/'candidate.json').exists(),'Prepared snapshot exists; do not overwrite new user work';refs=m.refs();assert m.git('rev-parse','HEAD').decode().strip()==refs['refs/heads/main'];assert not m.git('diff','--cached','--name-only').strip()
 fs=films();before=json.loads(m.git('show',refs[AUTHOR]+':'+DOC));d=copy.deepcopy(before);keys=[]
 PKG.mkdir(parents=True,exist_ok=True)
 for name in ['chapters.json','production.md','route-facts.json','photo-credits.html','photo-manifest.json','storyboard.json','resolve-receipt.json','routes.drp']:shutil.copyfile(SOURCE/name,PKG/name)
 (PKG/'city-r02').mkdir(exist_ok=True)
 for name in ['all-places.png','places.json','context-audit.md','source-coverage.json']:shutil.copyfile(SOURCE/'city-r02'/name,PKG/'city-r02'/name)
 cat=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));gallery=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'))
 for f in fs:
  found=[k for k in d['scenes']if sid(k)==f['scene']];assert found;f['keys']=found;f['previousSrc']=before['scenes'][found[0]]['images']['hero']['src']
  for key in found:keys.append(key);d['scenes'][key]=expected(before['scenes'][key],f)
  dest=STATIC/f['src'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(SOURCE/(f['scene']+'.webm'),dest);shutil.copyfile(SOURCE/(f['scene']+'.jpg'),PKG/(f['scene']+'.jpg'))
  cat['chapters'][f['src']]=[[c['time'],c['title']]for c in f['chapters']];cat['sources'][f['src']]=(PKG/'manifest.json').relative_to(ROOT).as_posix()
  if f['src']not in cat['currentEvgeniiPaths']:cat['currentEvgeniiPaths'].append(f['src'])
  assert not any(i['id']==f['id']for i in gallery['latest'])
  gallery['latest'].append({k:f[k]for k in ['id','title','src','seconds','bytes','sha256','chapters','scene']})
  gallery['latest'][-1].update({'version':'r02','status':'working','hideStatus':True,'currentSrc':f['previousSrc'],'description':('Общественный транспорт: встреча Ильи и Веры.'if f['scene'].startswith('T01')else'Автомобиль и альтернативный маршрут: поездка папы и дочки.'if f['scene'].startswith('T02')else'Две жизненные истории и выбор способа поездки.'),'poster':(PKG/(f['scene']+'.jpg')).relative_to(ROOT).as_posix()})
 gallery['latest']=gallery['latest'][-6:]+gallery['latest'][:-6];gallery['edition']='2026-12-20-block4-routes-r02';write(STATIC/'video-review-data.json',gallery)
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();write(OUT/'refs-before.json',refs);write(OUT/'before.json',before);write(OUT/'candidate.json',d);write(OUT/'plan.json',{'films':fs,'changedKeys':keys,'scenes':IDS,'frames':5297,'chapters':50,'oldLatestCount':len(gallery['latest'])-6,'originalCurrentCount':len(gallery['current'])})
 for p in [ROOT/DOC,STATIC/DOC]:write(p,d)
 write(PKG/'manifest.json',{'edition':'r02','workspace':'evgeniiz','films':fs,'totalFrames':5297,'totalChapters':50,'sourceMastersUnchanged':True});write(ROOT/'content/video-chapters.json',cat)
 (STATIC/'video-chapters-data.js').write_text('// Compiled from content/video-chapters.json. Manager-only chapter labels.\nwindow.PresenterVideoChapterData='+json.dumps(cat['chapters'],ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
 p=STATIC/'index.html';p.write_text(re.sub(r'video-chapters-data\.js\?v=[^"\s]+','video-chapters-data.js?v=0.36.5-routes-r02',p.read_text('utf-8')),'utf-8')
 # Adapt preview references without duplicating the old seventh reference film.
 html=clean((SOURCE/'index.html').read_text('utf-8'))
 for f in fs:html=re.sub(r'src="(?:geo-r02/|city-r02/)?'+re.escape(f['scene'])+r'\.webm"','src="../../../'+f['src']+'"',html)
 reference=next(f for f in fs if f['scene']=='T01.2')['previousSrc'];assert hashlib.sha256((ROOT/reference).read_bytes()).hexdigest()==hashlib.sha256((SOURCE/'city-reference.webm').read_bytes()).hexdigest();html=html.replace('src="city-reference.webm"','src="../../../'+reference+'"')
 # The source preview repeats author references; update only stale chapter lists/technical ending.
 for f in fs:
  key=f['keys'][0];a=before['scenes'][key]['fields'].get('manager-cue-proof','');b=d['scenes'][key]['fields'].get('manager-cue-proof','')
  if a!=b:html=html.replace(clean(a).replace('\n','<br>'),clean(b).replace('\n','<br>'))
 (PKG/'index.html').write_text(html,'utf-8');(PKG/'README.md').write_text('# Маршруты r02\n\nШесть исходных WebM перенесены без перекодирования. 5297 кадров, 50 точных глав. Пять экранов веток и все сохраненные варианты U05 обновлены в evgeniiz. Остальные записи, графы и потребности сохранены. Дополнительные статусные метки не добавляются. Справки сохраняют различие полного пути и участка в метро, текущих и будущих дорог.\n','utf-8')
 target=STATIC/PKG.relative_to(ROOT)
 for p in PKG.rglob('*'):
  if p.is_file():dest=target/p.relative_to(PKG);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 print(json.dumps({'scenes':IDS,'records':len(keys),'frames':5297,'chapters':50}))
def media_check():
 sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'));import imageio_ffmpeg
 ff=imageio_ffmpeg.get_ffmpeg_exe();checks=[]
 for f in read(OUT/'plan.json')['films']:
  p=ROOT/f['src'];run=subprocess.run([ff,'-v','error','-xerror','-i',str(p),'-progress','pipe:1','-nostats','-f','null','-'],capture_output=True);(OUT/(f['scene']+'-decode.txt')).write_bytes(run.stderr);assert run.returncode==0
  frames=int(re.findall(rb'frame=(\d+)',run.stdout)[-1]);assert frames==f['frames'];rd=imageio_ffmpeg.read_frames(str(p));meta=next(rd);rd.close();assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-f['seconds'])<.06
  sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==f['sha256']and p.stat().st_size==f['bytes'];checks.append({'scene':f['scene'],'ok':True,'fullDecode':True,'frames':frames,'seconds':meta['duration'],'fps':meta['fps'],'size':meta['size'],'sha256':sha,'bytes':f['bytes']})
 write(OUT/'media-checks.json',checks);print('Complete decode and exact frame/hash check passed for six films')
def paths():
 rows=[DOC,PREFIX+DOC,'content/video-chapters.json','tools/release-block4-routes-r02.py','tools/check-block4-routes-r02.cjs']
 for f in read(OUT/'plan.json')['films']:rows.extend([f['src'],PREFIX+f['src']])
 for n in ['index.html','video-chapters-data.js','video-review-data.json']:rows.extend([n,PREFIX+n])
 for folder in [PKG,STATIC/PKG.relative_to(ROOT),CHANGE]:rows.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
 for n in ['refs-before.json','plan.json','scope-checks.json','media-checks.json','local-checks.json','gemma-request.json','gemma-response.json','gemma-adjudication.md','REPORT.md']:rows.append((OUT/n).relative_to(ROOT).as_posix())
 rows.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob('local-*.jpg'));return sorted(set(rows))
def verify():
 refs=read(OUT/'refs-before.json');assert m.refs()==refs,'Fresh edits: reconcile without force';before=read(OUT/'before.json');d=read(OUT/'candidate.json');plan=read(OUT/'plan.json');keys=plan['changedKeys'];assert {sid(k)for k in keys}==set(IDS)
 assert {k for k in before['scenes'].keys()|d['scenes'].keys()if before['scenes'].get(k)!=d['scenes'].get(k)}==set(keys)
 for f in plan['films']:
  assert f['keys']==[k for k in before['scenes']if sid(k)==f['scene']]
  for key in f['keys']:assert d['scenes'][key]==expected(before['scenes'][key],f)
 stripped=copy.deepcopy(d);stripped['scenes']=before['scenes'];stripped['revision']=before['revision'];stripped['updatedAt']=before['updatedAt'];assert stripped==before
 assert read(ROOT/DOC)==d and read(STATIC/DOC)==d
 qa=read(OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);assert all(c['ok']for c in read(OUT/'media-checks.json'));assert read(OUT/'gemma-response.json')['content'].strip()
 old=json.loads(m.git('show',refs['refs/heads/main']+':content/video-chapters.json'));cat=read(ROOT/'content/video-chapters.json');assert all(cat['chapters'].get(k)==v for k,v in old['chapters'].items())
 oldg=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'));g=read(ROOT/'video-review-data.json');assert g['current']==oldg['current']and g['latest'][6:]==oldg['latest']
 owned=paths();write(OUT/'scope-checks.json',{'scenes':IDS,'records':len(keys),'allOtherRecordsExact':True,'allTopLevelExceptRevisionAndTimeExact':True,'allSavedU05VariantsCovered':True,'oldChaptersAndGalleryExact':True,'graphsAndNeedsExact':True,'paths':len(owned)})
 assert all((ROOT/p).is_file()for p in owned)
 for p in owned:
  assert(ROOT/p).stat().st_size<100*1024**2
  if not p.startswith(PREFIX)and(ROOT/PREFIX/p).exists():assert(ROOT/p).read_bytes()==(ROOT/PREFIX/p).read_bytes(),p
 assert not m.git('diff','--cached','--name-only').strip();print('Exact six-scene scope passed:',len(keys),'records,',len(owned),'paths')
def advance(main,old):
 branch=m.git('symbolic-ref','-q','HEAD').decode().strip();assert branch.startswith('refs/heads/codex/');m.git('update-ref',branch,main,old);m.git('reset','--mixed',main)
def push(refs,owned,message):
 main=m.create(refs['refs/heads/main'],owned,message);author=m.create(refs[AUTHOR],owned,message+' in Evgenii',main)
 for old,new in[(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(owned)
  assert set(m.git('diff','--name-only',old,new,'--','workspaces').decode().splitlines())<={DOC}
  for p in ['presentation-edits.json','team','workspace-registry.json','team-state.json']:assert not m.git('diff',old,new,'--',p)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(ref)for ref,s in refs.items()if ref not in['refs/heads/main',AUTHOR]);advance(main,refs['refs/heads/main']);return main,author,after
def publish():
 verify();refs=m.refs();main,author,after=push(refs,paths(),'Publish six route story films r02');write(OUT/'publication.json',{'main':main,'author':author,'atomic':True,'force':False,'otherAuthorsUnchanged':True,'refsBefore':refs,'refsAfter':after,'scenes':IDS});print(json.dumps({'main':main,'author':author}))
def public_media():
 checks=[]
 for f in read(OUT/'plan.json')['films']:
  url=BASE+f['src'];data=urllib.request.urlopen(url+'?verify='+f['sha256'][:8],timeout=60).read();sha=hashlib.sha256(data).hexdigest();assert sha==f['sha256']and len(data)==f['bytes'];checks.append({'scene':f['scene'],'url':url,'sha256':sha,'bytes':len(data),'ok':True})
 write(OUT/'public-media-checks.json',checks);raw='https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/codex/edit/evgeniiz/'+DOC;d=json.load(urllib.request.urlopen(raw+'?verify='+str(uuid.uuid4()),timeout=60));assert d==read(OUT/'candidate.json');write(OUT/'public-author-document-check.json',{'ok':True,'exactCandidate':True,'revision':d['revision']});print('All six public files and author document exact')
def record_public_acceptance():
 release=read(OUT/'publication.json');refs=m.refs();assert refs['refs/heads/main']==release['main']and refs[AUTHOR]==release['author'];qa=read(OUT/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);assert all(c['ok']for c in read(OUT/'public-media-checks.json'))
 owned=['tools/release-block4-routes-r02.py','tools/check-block4-routes-r02.cjs',(PKG/'PUBLISHED_BLOCK4_R02.md').relative_to(ROOT).as_posix()]+[(OUT/n).relative_to(ROOT).as_posix()for n in ['REPORT.md','publication.json','public-checks.json','public-media-checks.json','public-author-document-check.json']];owned.extend(p.relative_to(ROOT).as_posix()for p in CHANGE.rglob('*')if p.is_file());owned.extend(p.relative_to(ROOT).as_posix()for p in OUT.glob('public-*.jpg'))
 main=m.create(refs['refs/heads/main'],owned,'Record verified public route r02 release');author=m.create(refs[AUTHOR],owned,'Record route r02 URLs for Evgenii',main)
 for old,new in[(refs['refs/heads/main'],main),(refs[AUTHOR],author)]:
  assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',old,new).decode().splitlines())<=set(owned)
  for p in ['media','workspaces','team','presentation-edits.json','index.html','video-chapters-data.js','video-review-data.json']:assert not m.git('diff',old,new,'--',p)
 assert m.refs()==refs;m.git('push','--atomic','origin',main+':refs/heads/main',author+':'+AUTHOR);after=m.refs();assert after['refs/heads/main']==main and after[AUTHOR]==author and all(s==after.get(ref)for ref,s in refs.items()if ref not in['refs/heads/main',AUTHOR]);advance(main,refs['refs/heads/main']);write(OUT/'acceptance-publication.json',{'main':main,'author':author,'metadataOnly':True,'runtimeAndAuthorDocExact':True,'publicChecks':len(qa['checks'])});print(json.dumps({'main':main,'author':author,'metadataOnly':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','media_check','verify','publish','public_media','record_public_acceptance']);globals()[p.parse_args().mode]()
