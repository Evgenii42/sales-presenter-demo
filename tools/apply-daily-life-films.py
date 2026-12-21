"""One-shot, guarded phase-two migration confined to Evgenii stages five/six."""
import argparse, copy, datetime, hashlib, importlib.util, json, pathlib, uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/meeting-stage-five-six-2026-12-19/phase-two'
SRC=ROOT/'content/meeting-2026-12-19/infrastructure-courtyard'
spec=importlib.util.spec_from_file_location('publication',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.OUT=OUT
FILMS={'U07R','S61.1','S62.1','S63.1','S64.1'}
SKIP={*[f'S61.{i}'for i in range(2,7)],*[f'S62.{i}'for i in range(2,5)],'S63.2','S64.2','S64.3','S65.1','S65.2'}
LINKS=['B06|S61.1|answer1','B06|S62.1|answer2','B06|S63.1|answer3','B06|S64.1|answer4',*[x+'|B06R|any'for x in ['S61.1','S62.1','S63.1','S64.1']],'B06R|B07|any']
def metadata(f,entries):
 for key in list(f):
  if key.startswith(('slide-meta-','overlay-layer-')):del f[key]
 f.update({'slide-meta-title':'','slide-meta-location':''})
 ids=[]
 for icon,text in entries:
  ident=str(uuid.uuid5(uuid.NAMESPACE_URL,'daily-life-'+icon+'-'+text));ids.append(ident)
  for suffix,value in [('icon',icon),('text',text),('detail','')]:f['slide-meta-'+ident+'-'+suffix]=value
 f['slide-meta-order']=','.join(ids)
def clear_overlays(r):
 r['objects']=[];r['captions']=[];r['positions']={}
def prepare():
 m.guard();assert not(OUT/'candidate.json').exists(),'Inspect prepared migration before retry'
 before=m.read(OUT/'before.json');d=copy.deepcopy(before);plan=m.read(SRC/'story-plan.json');media=m.read(OUT/'media.json')
 byscene={f['scene']:f for f in plan['films']};bymedia={f['id']:f for f in media};changed=[];counts={x:0 for x in FILMS|{'B06'}}
 for key,r in d['scenes'].items():
  if not key.startswith('['):continue
  sid=m.sid(key)
  if sid not in FILMS|{'B06'}:continue
  f=r.setdefault('fields',{});clear_overlays(r)
  if sid=='B06':
   metadata(f,[('family','Прогулки с близкими'),('park','Движение и отдых у дома')])
   f.update({'title':'Двор для вашего обычного дня','intro':'Игровые площадки, места для движения и спокойного отдыха. Посмотрим то, что подходит вашим привычкам.','context':'','manager-cue':'После обычного дня можно выйти с ребенком, размяться на площадке, присесть под перголой или пройтись с питомцем. Посмотрим подходящие вам варианты, затем свяжем их с выбранным корпусом.','manager-cue-action':'Покажите только выбранные истории. Если выбрано несколько, они пройдут по очереди. В конце сопоставьте место отдыха и путь к нему с выбранным подъездом.','manager-cue-action-display':'collapsed','manager-cue-proof':'Использованы переданные фотографии дворов и бульвара Эко Бунино. Зоны и путь к ним нужно сверять с конкретным корпусом на просмотре. Фотографии не подтверждают абсолютную тишину, свободное место или доступность каждого объекта в любое время. Полное исходное оформление сохранено в phase-two/before.json.'})
   r['images']={'hero':{'src':'media/brand/photo-186880ad16c9ba94884e.webp','fit':'cover'}}
  else:
   film=byscene[sid];delivery=bymedia[film['id']];metadata(f,[])
   f.update({'title':film['title'],'intro':'','context':'','manager-cue':film['cue'],'manager-cue-action':film['cueAction'],'manager-cue-action-display':'collapsed','manager-cue-proof':film['proof'],'route-review':'v1','video-autostart-delay-ms':'2000'})
   f.pop('video-autostart-once',None)
   r['images']={'hero':{'src':delivery['path'],'fit':'contain','kind':'video','muted':True,'loop':False,'autoplay':False}}
  counts[sid]+=1;changed.append(key)
 assert all(counts.values()),counts
 screen=d['scenes']['$screen:B06']['fields']
 for i,label in enumerate(['Прогулки с детьми','Спорт во дворе','Спокойные прогулки и встречи','Прогулки с собакой'],1):screen['choice-'+str(i)]=label
 screen['choice-5']='';screen['next-5']=''
 changed.append('$screen:B06')
 d['layout']['story-links-six']=LINKS
 d['layout']['skipped-slides']=sorted((set(before['layout']['skipped-slides'])|SKIP)-{'U07R'})
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 m.write(OUT/'candidate.json',d);m.write(OUT/'plan.json',dict(revision=d['revision'],changedKeys=changed,newSkipped=sorted(SKIP),unskipped=['U07R'],media=media,refsBefore=m.read(OUT/'refs-before.json'),changedFrameCounts=counts))
 for path in [ROOT/m.PATH,ROOT/m.PREFIX/m.PATH]:m.write(path,d)
 for item in media:
  data=(ROOT/item['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==item['sha256'];p=ROOT/m.PREFIX/item['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 print(json.dumps({'revision':d['revision'],'changedRecords':len(changed),'fiveNewFilms':len(media)}))
def verify():
 before,d,plan=m.read(OUT/'before.json'),m.read(OUT/'candidate.json'),m.read(OUT/'plan.json');checks=[]
 def check(name,value):checks.append({'name':name,'ok':bool(value)});assert value,name
 changed={k for k in set(before['scenes'])|set(d['scenes'])if before['scenes'].get(k)!=d['scenes'].get(k)}
 check('Changes only in shared fifth-block transition and sixth-block movie/root records',changed==set(plan['changedKeys'])and all(m.sid(k)in FILMS|{'B06'}for k in changed))
 check('All archived records remain exact and none is deleted',all(d['scenes'].get(k)==r for k,r in before['scenes'].items()if k not in changed))
 check('Only sixth graph and visibility change',all(before['layout'].get(k)==d['layout'].get(k)for k in set(before['layout'])|set(d['layout'])if k not in ['story-links-six','skipped-slides']))
 check('New graph is four selected movie lanes followed by one join',d['layout']['story-links-six']==LINKS)
 check('Only approved source photo IDs skipped and U07R restored',set(d['layout']['skipped-slides'])==(set(before['layout']['skipped-slides'])|SKIP)-{'U07R'})
 check('Skipped common B06R stays skipped','B06R'in d['layout']['skipped-slides'])
 check('Only the author fallback receives the candidate',m.read(ROOT/m.PATH)==d and m.read(ROOT/m.PREFIX/m.PATH)==d)
 ref=plan['refsBefore']['refs/heads/main']
 for path in ['presentation-edits.json',m.PREFIX+'presentation-edits.json','workspace-registry.json','team-state.json','workspaces/evgeniiz/base.json','team/accepted/evgeniiz.json','workspaces/nikitas/presentation-edits.json','workspaces/zhanna/presentation-edits.json','workspaces/marial/presentation-edits.json']:
  check('Preserved '+path,(ROOT/path).read_bytes().replace(b'\r\n',b'\n')==m.git('show',ref+':'+path).replace(b'\r\n',b'\n'))
 oldpaths={r['images']['hero']['src']for k,r in before['scenes'].items()if k.startswith('[')and r.get('images',{}).get('hero',{}).get('kind')=='video'}
 check('All previously authored films including stage four are byte-identical',all(m.git('hash-object',str(ROOT/p)).decode().strip()==m.git('rev-parse',plan['refsBefore'][m.AUTHOR]+':'+p).decode().strip()for p in oldpaths))
 for item in plan['media']:check('Reviewed delivery SHA256 '+item['id'],hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'])
 m.write(OUT/'scope-checks.json',dict(checks=checks,errors=[]));print(json.dumps({'passed':len(checks),'errors':[]}))
m.verify=verify
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','verify','publish']);args=p.parse_args()
 if args.mode=='prepare':prepare()
 elif args.mode=='verify':verify()
 else:m.publish('Rebuild infrastructure transition and four courtyard stories in Evgenii workspace')
