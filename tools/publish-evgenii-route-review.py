"""One-shot scoped content update and atomic main/author publication, no force."""
import argparse,copy,datetime,hashlib,json,os,pathlib,subprocess,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/evgenii-route-review-2026-12-19';PREFIX='outputs/eco-bunino-hugo/static/'
AUTHOR='refs/heads/codex/edit/evgeniiz';PATH='workspaces/evgeniiz/presentation-edits.json'
SCOPE={'U05','T01.1','T01.2','T01.3','T02.1','T02.2','T02.3','T02.4','T02.5','T02.6','U06','C-22011da3-ab2e-403f-b854-d548a013ab38','C-183f44b0-a1ad-4bcd-b049-608e721403da'}
def git(*args,data=None,env=None):
 r=subprocess.run(['git',*args],cwd=ROOT,input=data,capture_output=True,env=env)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf-8','replace'))
 return r.stdout
def read(path):return json.loads(path.read_bytes())
def write(path,d):path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
def refs():return {ref:sha for sha,ref in (line.split() for line in git('ls-remote','origin','refs/heads/main','refs/heads/codex/edit/*').decode().splitlines())}
def sid(k):
 try:return json.loads(k)[1]
 except (ValueError,TypeError,IndexError):return k.split(':',1)[1] if k.startswith(('$screen:','$slide:','$node:','$label:')) else None
def guard():
 before=read(OUT/'refs-before.json');current=refs()
 for ref in ['refs/heads/main',AUTHOR]:
  if before[ref]!=current[ref]:raise RuntimeError('Fresh changes detected; reconcile before publishing: '+ref)
 return before
def prepare():
 guard();assert not (OUT/'candidate.json').exists(),'Do not repeat a prepared content migration'
 before=read(OUT/'before.json');d=copy.deepcopy(read(OUT/'runtime-candidate.json'))
 city,future=read(OUT/'city-media.json'),read(OUT/'future-media.json')
 changed=[]
 for k,r in d['scenes'].items():
  ident=sid(k)
  if not k.startswith('['):continue
  f=r.get('fields',{})
  if ident in ['T01.2','T02.6']:
   r['images']['hero']['src']=city['path'];f['video-autostart-once']='meeting'
   f['manager-cue-action']='';f['manager-cue-proof']='Ролик: 0:00 - учеба, работа и встречи; 0:04 - стадионы; 0:09 - аэропорты; 0:15 и 0:19 - вокзалы; 0:23 - шесть популярных направлений и вопрос о поездках клиента. Все минуты относятся только к метро от Новомосковской, не к дороге от квартиры. Для аэропортов, кроме Внуково, показан участок до станции пересадки, дальнейший транспорт считается отдельно. Расчет исходных маршрутов: nametro.info, 18.12.2026. Личный адрес и время выезда проверяем на карте. Если общий ролик уже показывали в другой ветке, повтор не запускается автоматически; при необходимости нажмите «Воспроизвести». Фото и лицензии: content/meeting-2026-12-16/route-film-v3/photo-credits.html.'
   if ident=='T01.2':f['manager-cue']='На метро можно добраться до университета, центра или вокзалов. Посмотрим несколько примеров поездок: на учебу, на матч, к рейсу или к близким. А куда вы ездите чаще всего? Ваш маршрут сравним от конкретного корпуса.'
  if ident=='T01.3':
   r['images']['hero']['src']=future['path'];f['manager-cue-action']=''
   f['intro']='Строящаяся станция Сосенки продолжит Троицкую линию и даст еще один вариант поездок по городу.'
   f['manager-cue']='В районе строят Сосенки. Будущая станция продолжит Троицкую линию: можно будет доехать до Новаторской с пересадкой на БКЛ или до ЗИЛа и пересесть на МЦК. Пока Сосенки строятся, сравним ваш обычный путь через действующую Новомосковскую.'
   f['manager-cue-proof']='Сосенки строятся у пересечения Калужского шоссе и проектируемого проезда 7032. Действующая Троицкая линия связывает Новомосковскую с ЗИЛом; на Новаторской есть пересадка на БКЛ. Ролик сначала показывает станцию относительно одного из корпусов Эко Бунино, затем отдаляет географическую схему до метро и МЦК Москвы. Соединения станций схематичны: это не план тоннелей, будущих выходов или пешего маршрута. Минуты подхода и срок открытия не обещаем. Статус: transport.mos.ru/mostrans/all_news/132122 и /129069. Координаты: открытые данные HH, ориентир корпуса на Куприна; подложка OpenStreetMap.'
  if r!=before['scenes'].get(k):changed.append(k)
 for k,r in d['scenes'].items():
  if r!=before['scenes'].get(k) and k not in changed:changed.append(k)
 assert all(sid(k) in SCOPE for k in changed) and d['layout']==before['layout']
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 write(OUT/'candidate.json',d);write(OUT/'plan.json',{'scope':sorted(SCOPE),'changedKeys':changed,'revision':d['revision'],'media':[city,future],'refsBefore':read(OUT/'refs-before.json'),'authorPath':PATH,'preserved':['all other stage records','all layout graphs','main final content','all other author refs','all base and accepted snapshots']})
 write(ROOT/PATH,d);write(ROOT/PREFIX/PATH,d)
 for m in [city,future]:
  data=(ROOT/m['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==m['sha256'];p=ROOT/PREFIX/m['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 print(json.dumps({'revision':d['revision'],'changedRecords':len(changed),'newVideos':2}))
def verify():
 plan,before,d=read(OUT/'plan.json'),read(OUT/'before.json'),read(OUT/'candidate.json');checks=[]
 def check(name,value):
  checks.append({'name':name,'ok':value});assert value,name
 check('Every change is in stage four',all(sid(k) in SCOPE for k in plan['changedKeys']))
 check('Other scene records are exact',all(before['scenes'].get(k)==d['scenes'].get(k) for k in set(before['scenes'])|set(d['scenes']) if k not in plan['changedKeys']))
 check('All graph and visibility layout is unchanged',d['layout']==before['layout'])
 check('Only the author fallback receives the candidate',read(ROOT/PATH)==d and read(ROOT/PREFIX/PATH)==d)
 main=plan['refsBefore']['refs/heads/main']
 for path in ['presentation-edits.json',PREFIX+'presentation-edits.json','workspace-registry.json','team-state.json','workspaces/evgeniiz/base.json','team/accepted/evgeniiz.json','workspaces/nikitas/presentation-edits.json','workspaces/zhanna/presentation-edits.json','workspaces/marial/presentation-edits.json']:
  check('Preserved '+path,(ROOT/path).read_bytes().replace(b'\r\n',b'\n')==git('show',main+':'+path).replace(b'\r\n',b'\n'))
 for m in plan['media']:check('New media matches reviewed delivery '+m['path'],hashlib.sha256((ROOT/m['path']).read_bytes()).hexdigest()==m['sha256'])
 # Existing referenced media is never replaced, including the three author-supplied route films.
 paths={i['src'] for r in before['scenes'].values() for i in r.get('images',{}).values()}
 check('All existing media remains byte-identical',all(git('hash-object',str(ROOT/p)).decode().strip()==git('rev-parse',plan['refsBefore'][AUTHOR]+':'+p).decode().strip() for p in paths))
 write(OUT/'scope-checks.json',{'checks':checks,'errors':[]});print(json.dumps({'passed':len(checks),'errors':[]}))
def publish(message='Review stage-four routes from meeting feedback in Evgenii workspace'):
 before=guard();verify();head=git('rev-parse','HEAD').decode().strip();assert git('show','-s','--format=%P',head).decode().split()==[before['refs/heads/main']]
 assert json.loads(git('show',head+':'+PATH))==read(OUT/'candidate.json')
 assert git('rev-parse',head+':presentation-edits.json')==git('rev-parse',before['refs/heads/main']+':presentation-edits.json')
 # Same released tree carries the author fallback, new media and compatible runtime.
 tree=git('rev-parse',head+'^{tree}').decode().strip()
 env=dict(os.environ,GIT_AUTHOR_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_NAME='Codex',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
 author=git('commit-tree',tree,'-p',before[AUTHOR],'-p',head,'-m',message,env=env).decode().strip()
 write(OUT/'prepared-author.json',{'before':before[AUTHOR],'after':author,'main':head,'tree':tree})
 git('push','--atomic','origin','HEAD:refs/heads/main',author+':'+AUTHOR)
 after=refs();assert after['refs/heads/main']==head and after[AUTHOR]==author
 write(OUT/'publication.json',{'main':head,'author':author,'refsAfter':after,'atomic':True,'force':False,'otherAuthorsUnchanged':all(sha==after.get(ref) for ref,sha in before.items() if ref not in ['refs/heads/main',AUTHOR])})
 print(json.dumps({'main':head,'author':author,'atomic':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','verify','publish']);globals()[p.parse_args().mode]()
