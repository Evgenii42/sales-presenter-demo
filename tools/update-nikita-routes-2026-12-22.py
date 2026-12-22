"""Owner-supplied route movies/copy, Nikita only. Immutable-parent, allowlisted release."""
import argparse,copy,datetime,hashlib,importlib.util,json,pathlib,re,uuid
R=pathlib.Path(__file__).resolve().parents[1];O=R/'outputs/routes-owner-update-2026-12-22';P='outputs/eco-bunino-hugo/static/';A='refs/heads/codex/edit/nikitas';PACK='content/meeting-2026-12-22/nikita-routes-owner/'
s=importlib.util.spec_from_file_location('release',R/'tools/release-apartment-r03.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(enc(v))
def enc(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*a,**kw):return m.m.git(*a,**kw)
def refs():return {r:s for s,r in (x.split() for x in git('ls-remote','origin','refs/heads/main','refs/heads/codex/edit/*').decode().splitlines())}
def mirror(path,data):
 for pre in ['',P]:q=R/(pre+path);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
def field(section,label):
 match=re.search(r'(?m)^'+re.escape(label)+r'\s*\n(.*?)(?=\n\s*\n|\Z)',section,re.S)
 assert match,label
 return match[1].strip().replace('ё','е').replace('Ё','Е')
def prepare():
 assert not (O/'plan.json').exists(),'Preserve existing one-shot plan'
 before=refs()
 for ref in ['refs/heads/main',A]:
  if __import__('subprocess').run(['git','cat-file','-e',before[ref]+'^{commit}'],cwd=R,capture_output=True).returncode:git('fetch','--no-tags','origin',ref)
 main=before['refs/heads/main'];old=json.loads(git('show',before[A]+':workspaces/nikitas/presentation-edits.json'));d=copy.deepcopy(old)
 text=(O/'inputs/manager-source.txt').read_text('utf-8-sig').replace('\r\n','\n');sections=re.split(r'(?m)^4\.(\d)\s+[^\n]+\n',text);parts={int(sections[i]):sections[i+1] for i in range(1,len(sections),2)}
 source_names=read(O/'source-names.json');movies=[]
 for scene,name,prefix,times,titles in [
  ('T02.2','auto-v2.webm','auto',[0,5.52,9.92,13.92,18.96,23.68],['В Москву и во Внуково','Велосипеды и пруды','Парковка у дома','В центр на метро','Школа и сад пешком','По пути к подъезду']),
  ('T01.2','metro-mgu-vokzaly.webm','metro',[0,3.8,7.44,11.28,15.88,20.2,23.32,29.88,35.08,39.04],['Путь до метро','Две линии','МГУ','Центр Москвы','Три вокзала','Строящиеся Сосенки','Схема Троицкой линии','После открытия участка','Школа и сад пешком','По пути домой'])]:
  data=(O/'inputs'/name).read_bytes();h=sha(data);alias='media/editor/nikita-routes-owner-'+prefix+'-'+h[:12]+'.webm';probe=read(O/(name+'.probe.json'));stream=next(x for x in probe['streams'] if x['codec_type']=='video');frames=int(stream['nb_read_frames']);assert stream['r_frame_rate']=='25/1' and not any(x['codec_type']=='audio' for x in probe['streams'])
  chapters=list(zip(times,titles));assert all(round(t*25)<frames for t in times)
  movies.append({'scene':scene,'src':alias,'sha256':h,'bytes':len(data),'frames':frames,'fps':25,'width':stream['width'],'height':stream['height'],'hasAudio':False,'originalName':source_names[name],'chapters':chapters});mirror(alias,data)
 targets={'U05':0,'T02.1':1,'T02.2':2,'T01.1':3,'T01.2':4};record_keys={}
 for scene,num in targets.items():
  keys=[k for k in d['scenes'] if k.startswith('[') and json.loads(k)[1]==scene and json.loads(k)[4]==0];assert len(keys)==1,(scene,keys);key=keys[0];record_keys[scene]=key;record=d['scenes'][key];f=record.setdefault('fields',{});section=parts[num]
  f['title']=field(section,'Заголовок слайда');f['intro']=field(section,'Текст для клиента');f['context']=''
  f['manager-cue']=field(section,'Реплика менеджера во время видео' if num in [2,4] else 'Реплика менеджера')
  proof=section.split('Справка из базы знаний\n',1)[1];proof=re.split(r'\n(?:Переход к|Порядок показа)',proof,1)[0].strip();f['manager-cue-proof']=proof.replace('ё','е')
  action=[]
  for tag in ['Если клиент пользуется обоими вариантами','Как выбрать ветку','Если время выезда еще неизвестно','Если направление еще неизвестно','Переход к видео','Переход к инфраструктуре']:
   if re.search(r'(?m)^'+re.escape(tag)+r'\s*$',section):action.append(field(section,tag))
  f['manager-cue-action']='\n\n'.join(action);f['manager-cue-action-display']='collapsed'
  if scene in ['T02.2','T01.2']:
   movie=next(x for x in movies if x['scene']==scene)
   for name in list(f):
    if name.startswith(('slide-meta-','overlay-layer-')):del f[name]
   record['images']={'hero':{'src':movie['src'],'kind':'video','fit':'contain','muted':True,'loop':False}};record['captions']=[];record['objects']=[]
   f.update({'route-review':'v1','video-autostart-delay-ms':'2000','video-autostart-once':'meeting'});f.pop('media-chapters-hero',None)
 # Preserve the question slots/transport semantics. Changing needs never changes this common frame.
 d['scenes']['$screen:U05']['fields']['question']='Какими способами будете добираться? Можно выбрать несколько.'
 g=d['scenes'].setdefault('$global',{}).setdefault('fields',{})
 for scene,title in {'U05':'Маршруты','T01.1':'До метро','T01.2':'На метро','T02.1':'Выезд','T02.2':'На машине'}.items():g['nav-title-'+scene]=title
 removed=['T01.3','T02.3','T02.4','T02.5','T02.6','U06','C-22011da3-ab2e-403f-b854-d548a013ab38','C-183f44b0-a1ad-4bcd-b049-608e721403da']
 d['layout']['route-links']=['U05|T01.1|answer1','U05|T02.1|answer2','T01.1|T01.2|any','T01.2|U07|any','T02.1|T02.2|any','T02.2|U07|any']
 d['layout']['skipped-slides']=list(dict.fromkeys([x for x in d['layout'].get('skipped-slides',[]) if x not in targets]+removed))
 # No hidden/deleted content is destroyed. Only five route frames and scoped nav labels change.
 assert set(d['scenes'])==set(old['scenes'])
 allowed=set(record_keys.values())|{'$global','$screen:U05'}
 assert all(d['scenes'][k]==v for k,v in old['scenes'].items() if k not in allowed)
 for scene in ['U05','T01.1','T02.1']:
  for prop in ['images','objects','captions']:assert d['scenes'][record_keys[scene]].get(prop)==old['scenes'][record_keys[scene]].get(prop)
 d.update(revision=str(uuid.uuid4()),updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat());save(O/'candidate.private.json',d);save(O/'before.private.json',old)
 data=enc(d);paths=[]
 cache='workspaces/nikitas/presentation-edits.json';mirror(cache,data);paths += [cache,P+cache]
 for movie in movies:paths += [movie['src'],P+movie['src']]
 chap=json.loads(git('show',main+':content/video-chapters.json'))
 for movie in movies:chap['chapters'][movie['src']]=movie['chapters']
 for name,value in [('content/video-chapters.json',enc(chap)),('video-chapters-data.js',('window.PresenterVideoChapterData='+json.dumps(chap['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode())]:mirror(name,value);paths += [name,P+name]
 original_text=(O/'inputs/manager-source.txt').read_bytes();mirror(PACK+'manager-source.txt',original_text);paths += [PACK+'manager-source.txt',P+PACK+'manager-source.txt']
 manifest={'schemaVersion':1,'workspace':'nikitas','sourceArchiveSha256':'63117f7feb7bf6b3ca724b5475c93d8eb87ca93a030b53ae0b88ed1f33d5ab8c','movies':movies,'screens':record_keys,'retainedMaps':['T01.1','T02.1'],'skippedOldScreens':removed,'routeLinks':d['layout']['route-links']};mirror(PACK+'manifest.json',enc(manifest));paths += [PACK+'manifest.json',P+PACK+'manifest.json']
 save(O/'plan.json',{'before':before,'main':main,'author':before[A],'revision':d['revision'],'recordKeys':record_keys,'movies':movies,'owned':paths,'sourcePackage':PACK,'hiddenOldScreens':removed,'mainDocumentSha256':sha(git('show',main+':presentation-edits.json'))})
 print('Prepared five route screens, two supplied immutable movies; other Nikita records exact')

def publish():
 p=read(O/'plan.json');assert refs()==p['before'],'Concurrent main/author update: rebase metadata safely, never force'
 assert read(O/'local-checks.json')['passed']
 paths=p['owned']+p.get('mainOnly',[])+['tools/update-nikita-routes-2026-12-22.py','tools/check-nikita-routes-2026-12-22.cjs','docs/handoff/NIKITA_ROUTES_OWNER_2026_12_22.md']+[x.relative_to(R).as_posix() for x in (R/'openspec/changes/nikita-owner-routes').rglob('*') if x.is_file()]
 paths += ['outputs/routes-owner-update-2026-12-22/'+x for x in ['plan.json','local-checks.json','REPORT.md']]
 main=m.create(p['main'],paths,{},'Host owner route movies and updated Nikita workspace without changing final story')
 author=m.create(p['author'],p['owned'],{},'Update Nikita routes with owner copy and car/metro films; retain maps and other blocks')
 assert sha(git('show',main+':presentation-edits.json'))==p['mainDocumentSha256']
 for protected in ['manager.js','show.js','workspaces/nikitas/base.json','team','team-state.json','workspaces/evgeniiz','workspaces/evgeniiz-archive-2026-12-21']:
  assert not git('diff',p['main'],main,'--',protected,P+protected),protected
 for pre in ['',P]:
  old=git('show',p['main']+':'+pre+'editor.js');new=git('show',main+':'+pre+'editor.js')
  assert new.replace(b'publicationReady=true;PresenterPublication.finish(false);',b'publicationReady=true;')==old or new==old
  for name in ['index.html','client.html']:
   old=git('show',p['main']+':'+pre+name).decode();new=git('show',main+':'+pre+name).decode()
   norm=lambda t:re.sub(r'(?:video-chapters-data|editor)\.js\?v=[^"\s]+','SCRIPT-CACHE',t)
   assert norm(old)==norm(new),'Unexpected HTML edit'
 assert refs()==p['before'];git('push','--atomic','origin',main+':refs/heads/main',author+':'+A)
 after=refs();assert after==p['before']|{'refs/heads/main':main,A:author}
 save(O/'publication.json',{'main':main,'author':author,'before':p['before'],'after':after,'atomic':True,'mainStoryUnchanged':True,'otherAuthorsUnchanged':True});print(main,author)

def refresh():
 p=read(O/'plan.json');now=refs();assert all(now.get(k)==v for k,v in p['before'].items() if k!='refs/heads/main'),'An author changed; reconcile their document first'
 if now!=p['before']:git('fetch','--no-tags','origin','main')
 main=now['refs/heads/main'];chap=json.loads(git('show',main+':content/video-chapters.json'))
 for movie in p['movies']:
  assert movie['src'] not in chap['chapters'] or chap['chapters'][movie['src']]==movie['chapters'];chap['chapters'][movie['src']]=movie['chapters']
 mirror('content/video-chapters.json',enc(chap));mirror('video-chapters-data.js',('window.PresenterVideoChapterData='+json.dumps(chap['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode())
 index=git('show',main+':index.html').decode('utf-8');index,n=re.subn(r'video-chapters-data.js\?v=[^"\s]+','video-chapters-data.js?v=0.48-nikita-routes-owner1',index);assert n==1;mirror('index.html',index.encode('utf-8'))
 p.update(before=now,main=main,mainOnly=['index.html',P+'index.html'],mainDocumentSha256=sha(git('show',main+':presentation-edits.json')));save(O/'plan.json',p);print('Refreshed hosting base; author content candidate unchanged:',main)

def locks():
 p=read(O/'plan.json');old=git('show',p['main']+':editor.js');new=git('show','dcf1c16:editor.js');assert new.replace(b'publicationReady=true;PresenterPublication.finish(false);',b'publicationReady=true;')==old
 mirror('editor.js',new)
 for name in ['index.html','client.html']:
  text=(R/name).read_text('utf-8') if name=='index.html' else git('show',p['main']+':'+name).decode('utf-8')
  text,n=re.subn(r'editor.js\?v=[^"\s]+','editor.js?v=0.44-bootstrap2',text);assert n==1;mirror(name,text.encode('utf-8'))
 p['mainOnly']=list(dict.fromkeys(p.get('mainOnly',[])+['editor.js',P+'editor.js','client.html',P+'client.html']))
 p['bootstrapErrorFix']='dcf1c16';save(O/'plan.json',p);save(O/'bootstrap-error-check.json',json.loads(git('show','dcf1c16:outputs/bootstrap-loading-2026-12-22/error.json')));print('Included reviewed one-line bootstrap error recovery, no other runtime changes')

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['prepare','refresh','locks','publish']);globals()[a.parse_args().mode]()
