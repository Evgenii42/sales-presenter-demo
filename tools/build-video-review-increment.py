"""Freeze the latest playable studio deliveries for Evgenii's review, without changing authored scenes."""
import argparse, concurrent.futures, datetime, hashlib, json, os, pathlib, re, shutil, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
STUDIO=ROOT.parent/'Самолет - видеостудия'
STATIC=ROOT/'outputs/eco-bunino-hugo/static'
OUT=ROOT/'outputs/video-review-latest-2026-12-19'
PACKAGE=ROOT/'content/meeting-2026-12-19/video-review-latest'
MEDIA='media/video-review-2026-12-19'
AUTHOR='refs/heads/codex/edit/evgeniiz'
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)
def read(p): return json.loads(pathlib.Path(p).read_bytes())
def write(p,d): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(s): return s.replace('ё','е').replace('Ё','Е').replace('—','-')
def refs(): return {r:s for s,r in (x.split()for x in git('ls-remote','origin','refs/heads/main','refs/heads/codex/edit/*').decode().splitlines())}
def sid(k):
 try: return json.loads(k)[1]
 except (ValueError,IndexError,TypeError): return None
SPECS=[
 ('character','Характер дома','01-character/v2/ordinary-r03/edit/character-ordinary-r03.webm','01-character/v2/ordinary-r03/DELIVERY.json',24,'review','r03','Фасад и выбор корпуса. Реальные фото, статичные бытовые иллюстрации и монтаж.', ['Это версия для замечаний, пользовательская приемка еще не пройдена.','Бытовые иллюстрации неподвижны; полноценной актерской анимации нет.'],'B07'),
 ('warmth','Теплый вечер','02-warmth/outputs/warmth-i01.webm','02-warmth/outputs/DELIVERY.json',29,'draft','i01','Домашняя сцена и объяснение устройства стены.', ['На 4,8-5,0 с деформируются кисть и чашка.','На 25,6-25,8 с есть деформация при опускании чашки.','Непрерывность передачи чашки требует исправления. Для показа клиенту не принят.'],'B07C'),
 ('sound','У каждого свой вечер','03-sound/v2/ordinary-r02/outputs/sound-r02.webm','03-sound/v2/ordinary-r02/DELIVERY.json',29,'review','r02','Бытовой пример, пути звука и выбор расположения спальни.', ['Люди показаны статичными иллюстрациями; анимируется схема.','Детализация исходных рисунков ниже выходного 1080p.','Схема объясняет принцип, а не акустические характеристики конкретного корпуса.'],'S71.1'),
 ('choice','Выбор квартиры под свой день','04-choice/v2/ordinary-v03/edit/choice-ordinary-v03.webm','04-choice/v2/ordinary-v03/DELIVERY.json',24,'review','v03','Связывает схему и семейные ситуации с выбором квартиры.', ['Семейные сцены статичны. Полноценной актерской анимации нет.','Иллюстрация планировки условная. Интеграция в последовательность истории еще не согласована.'],'U08'),
 ('studio','Рум-тур: студия','05-studio/outputs/studio-v01.webm','05-studio/outputs/DELIVERY.json',28,'draft','v01','Вход, хранение, отдых и кухня.', ['Дефекты походки, кисти, сумки и контакта персонажа.','Есть обрезки персонажа. Геометрию нужно дополнительно сверить по официальному плану.','Только для внутреннего ревью, для клиента не принят.'],None),
 ('one','Рум-тур: однокомнатная','06-one/one-room-v01.webm','06-one/DELIVERY.json',28,'draft','v01','Кухня, спальня и рабочее место.', ['Не закончены актерские действия и видимость кистей.','Камера требует сглаживания.','Это превизуализация, не клиентский фильм.'],None),
 ('two','Рум-тур: двухкомнатная','07-two/outputs/two-room-v01.webm','07-two/DELIVERY.json',24,'draft','v01','Общая зона и отдельные комнаты.', ['Нужны исправления камеры, мебели у окна и финального света.','Актерские эпизоды еще не выполнены.','Это Blender-рендер, не нативный рендер Unreal.'],None),
 ('three','Рум-тур: трехкомнатная','08-three/three-v01.webm','08-three/DELIVERY.json',30,'draft','v01','Пространственный путь по квартире.', ['Нужны доработка камеры, изображения и бытовых сценок.','Это проверка пространственной постановки, не законченный клиентский ролик.'],None),
]
def normalize_chapters(d):
 rows=[]
 for c in d.get('chapters',[]):
  if isinstance(c,list): t,title=c[:2]
  else:
   t=next((c[k]for k in ['seconds','start','time']if k in c),c.get('frame',0)/25);title=c['title']
  rows.append({'time':float(t),'title':clean(title)})
 return rows
def prepare():
 OUT.mkdir(parents=True,exist_ok=True);PACKAGE.mkdir(parents=True,exist_ok=True)
 before=refs();assert before['refs/heads/main']==git('rev-parse','HEAD').decode().strip(),'Reconcile main before preparing'
 write(OUT/'refs-before.json',before)
 doc=json.loads(git('show',before[AUTHOR]+':workspaces/evgeniiz/presentation-edits.json'))
 write(OUT/'author-before.json',doc)
 latest=[]
 for ident,title,path,mp,seconds,state,version,desc,issues,scene in SPECS:
  source=STUDIO/path;assert source.is_file(),source
  manifest=read(STUDIO/mp) if (STUDIO/mp).exists() else {}
  digest=sha(source)
  expected=manifest.get('video',{}).get('sha256',manifest.get('sha256'))
  assert not expected or expected.lower()==digest,(ident,'manifest SHA mismatch')
  assert source.stat().st_size<20*1024*1024,ident
  dest=f'{MEDIA}/{ident}-{version}-{digest[:8]}.webm'
  p=STATIC/dest;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,p)
  item={'id':ident,'title':title,'src':dest,'version':version,'status':state,'description':desc,'issues':issues,'seconds':seconds,'sha256':digest,'bytes':source.stat().st_size,'chapters':normalize_chapters(manifest),'scene':scene,'method':'Смонтированный объяснительный ролик' if state=='review' else 'Рабочий черновик'}
  if scene:
   matches=[r.get('images',{}).get('hero',{}).get('src') for k,r in doc['scenes'].items()if k.startswith('[')and sid(k)==scene]
   item['currentSrc']=next((p for p in matches if p and p.endswith('.webm')),None)
  latest.append(item)
 # Inventory the current authored document, including explicitly labeled unused/skipped records.
 skipped=set(doc.get('layout',{}).get('skippedSlides',[]))
 records={}
 for key,record in doc['scenes'].items():
  if not key.startswith('['):continue
  scene=sid(key);fields=record.get('fields',{})
  for target,img in record.get('images',{}).items():
   src=img.get('src','')if isinstance(img,dict)else ''
   if not src.endswith('.webm'):continue
   assert (ROOT/src).is_file(),src
   if src not in records:
    titles={'B07':'Облик дома: текущая версия','B07C':'Устройство дома: текущая версия','S71.1':'Звук в доме: текущая версия'}
    records[src]={'id':'current-'+hashlib.sha256(src.encode()).hexdigest()[:8],'title':clean(fields.get('title')or titles.get(scene)or scene or 'Видео'),'src':src,'scenes':[],'chapters':[],'status':'current','issues':[],'version':'В текущей истории','description':'Файл, на который ссылается сохраненная версия Евгения. Наличие записи не означает обязательный показ на каждом выбранном пути.'}
   records[src]['scenes'].append(scene)
 catalog=read(ROOT/'content/video-chapters.json')['chapters']
 for item in records.values():
  item['scenes']=list(dict.fromkeys(item['scenes']))
  item['chapters']=[{'time':float(t),'title':clean(title)}for t,title in catalog.get(item['src'],[])]
  item['bytes']=(ROOT/item['src']).stat().st_size
  item['sha256']=sha(ROOT/item['src'])
  # Honor actual per-record overrides rather than only source defaults.
  for key,record in doc['scenes'].items():
   if record.get('images',{}).get('hero',{}).get('src')!=item['src']:continue
   override=record.get('fields',{}).get('media-chapters-hero','')
   if override:
    rows=[]
    for line in override.splitlines():
     match=re.match(r'\s*(\d+):(\d+(?:\.\d+)?)\s+(.+)',line)
     if match:rows.append({'time':int(match[1])*60+float(match[2]),'title':clean(match[3])})
    if rows:item['chapters']=rows
    break
 data={'edition':'2026-12-19-review-1','workspace':'evgeniiz','createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'authorRef':before[AUTHOR],'authorRevision':doc.get('revision'),'latest':latest,'current':list(records.values()),'paused':['AR-сценки на реальных фото','Новые экспериментальные персонажные риги'],'missing':['Блок 5: третий детский сюжет после школы и сада пока не произведен.'],'note':'Последние поставки доступны для замечаний. Авторские слайды и маршруты не заменены черновиками; текущие фильмы приведены отдельно.'}
 write(STATIC/'video-review-data.json',data);write(PACKAGE/'manifest.json',data)
 write(OUT/'source-receipt.json',{'latest':[{**i,'source':str(STUDIO/s[2])}for i,s in zip(latest,SPECS)]})
 print(json.dumps({'latest':len(latest),'currentUnique':len(records),'review':sum(i['status']=='review'for i in latest),'drafts':sum(i['status']=='draft'for i in latest),'newMiB':round(sum(i['bytes']for i in latest)/1024**2,1)}))
def qa():
 sys.path.insert(0,str(pathlib.Path(os.environ['TEMP'])/'samolet-video-audit-deps'))
 import imageio_ffmpeg
 from PIL import Image,ImageDraw,ImageFont
 ff=imageio_ffmpeg.get_ffmpeg_exe();data=read(STATIC/'video-review-data.json')
 def test(item):
  p=STATIC/item['src'];r=subprocess.run([ff,'-v','error','-xerror','-i',str(p),'-f','null','-'],capture_output=True)
  (OUT/(item['id']+'-decode.txt')).write_bytes(r.stderr)
  assert r.returncode==0,(item['id'],r.stderr[-500:])
  reader=imageio_ffmpeg.read_frames(str(p));meta=next(reader);reader.close()
  assert meta['size']==(1920,1080)and meta['fps']==25 and abs(meta['duration']-item['seconds'])<.15,(item['id'],meta)
  times=[.1,item['seconds']*.22,item['seconds']*.42,item['seconds']*.62,item['seconds']*.82,item['seconds']-.12]
  board=Image.new('RGB',(1200,735),'white');draw=ImageDraw.Draw(board)
  for n,t in enumerate(times):
   raw=subprocess.check_output([ff,'-v','error','-ss',str(t),'-i',str(p),'-frames:v','1','-vf','scale=600:338','-f','rawvideo','-pix_fmt','rgb24','-'])
   im=Image.frombytes('RGB',(600,338),raw);x=(n%2)*600;y=(n//2)*245
   if n==0:im.save(STATIC/f'{MEDIA}/{item["id"]}-poster.webp',quality=85)
   im.thumbnail((600,220));board.paste(im,(x,y));draw.text((x+8,y+222),f'{item["id"]} {item["version"]} | {t:.2f}s',fill='black')
  contact=OUT/(item['id']+'-contact.jpg');board.save(contact,quality=87)
  poster=f'{MEDIA}/{item["id"]}-poster.webp'
  item['poster']=poster;item['seconds']=meta['duration']
  assert all(0<=c['time']<meta['duration'] for c in item['chapters'])
  return {'id':item['id'],'ok':True,'sha256':sha(p),'duration':meta['duration'],'size':meta['size'],'fps':meta['fps'],'decode':'complete','contact':contact.name}
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool: checks=list(pool.map(test,data['latest']))
 write(OUT/'media-checks.json',checks);write(STATIC/'video-review-data.json',data);write(PACKAGE/'manifest.json',data)
 print('Complete decode and frame contact sheets:',len(checks))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','qa']);globals()[p.parse_args().mode]()
