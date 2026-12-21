"""Integrate reviewed immutable movies into fresh main; preserve other author refs."""
import argparse,copy,datetime,hashlib,html,importlib.util,json,pathlib,re,subprocess,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-apartment-r03.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
P=m.P;OUT=ROOT/'outputs/review-increment-2026-12-21';VERSION='0.42-review-increment1'
SUMMARY='C-1457d240-17db-4c24-9f62-4adbb125f71e';CLOSING='C-739c4453-fb56-4517-9e55-b37bc71ec3b9'
def read(p):return json.loads(p.read_bytes())
def save(p,d):m.m.write(p,d)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mirror(name,data):m.mirror(name,data)
def prepare():
 OUT.mkdir(parents=True,exist_ok=True)
 if (ROOT/'presentation-edits.json').exists()and not(OUT/'worktree-before.private.json').exists():save(OUT/'worktree-before.private.json',read(ROOT/'presentation-edits.json'))
 refs=m.fresh();before=json.loads(m.blob(refs['refs/heads/main'],'presentation-edits.json'));d=copy.deepcopy(before)
 baseline={f['scene']:f for f in read(ROOT/'outputs/main-photo-closing-release-2026-12-21/plan.json')['newFilms']}
 groups=[('main-ordinary-brand-r03-2026-12-21','release.json'),('main-architecture-brand-r03-2026-12-21','release.json')]
 proposed=[]
 for folder,file in groups:
  directory=ROOT/'outputs'/folder;data=read(directory/file)
  for f in data['films']:proposed.append((directory,f))
 petdir=ROOT/'outputs/main-pet-brand-r03-2026-12-21';pet=read(petdir/'DELIVERY.json');pf=pet.get('video',pet);proposed.append((petdir,dict(pf,scene='S64.1',chapters=[[c['start'],c['label']]for c in pet['chapters']],recordKeys=pet['recordKeys'])))
 assert len(proposed)==28 and len({f['scene']for _,f in proposed})==28
 assert {f['scene']for _,f in proposed}==set(baseline)
 chapters=json.loads(m.blob(refs['refs/heads/main'],'content/video-chapters.json'));owned=[];movies=[];changed=[];patches=[]
 for directory,f in proposed:
  scene=f['scene'];base=baseline[scene];source=directory/f['file'];assert f['expectedOldAlias']==base['alias'],(scene,'Wrong runtime baseline');assert sha(source)==f['sha256'];assert source.stat().st_size==f['bytes']
  alias='media/editor/review-brand-r03-'+scene.lower().replace('.','-')+'-'+f['sha256'][:8]+'.webm';mirror(alias,source.read_bytes());owned.extend([alias,P+alias])
  for key in base['recordKeys']:
   assert d['scenes'][key]['images']['hero']['src']==base['alias'],(scene,key,'Concurrent content change')
   d['scenes'][key]['images']['hero']['src']=alias;changed.append(key)
  rows=f['chapters'];assert rows and rows[0][0]==0 and all(0<=t<f['frames']/f['fps']for t,_ in rows)
  chapters['chapters'][alias]=rows;movies.append({'scene':scene,'alias':alias,'sha256':f['sha256'],'bytes':f['bytes'],'frames':f['frames'],'fps':f['fps'],'seconds':f['frames']/f['fps'],'chapters':rows,'recordKeys':base['recordKeys'],'oldAlias':base['alias']})
 # Update only obsolete pet manager wording; preserve all authored visual overlays and intro/context.
 proposal=read(ROOT/'outputs/main-pet-life-r02-2026-12-21/INTEGRATION-PROPOSAL.json');pk=proposal['recordKey']
 for field in ['manager-cue','manager-cue-action','manager-cue-action-display','manager-cue-proof','video-autostart-delay-ms']:
  value=proposal['fieldsPatch'][field]
  if d['scenes'][pk].setdefault('fields',{}).get(field)!=value:
   patches.append({'record':pk,'field':field,'before':before['scenes'][pk].get('fields',{}).get(field)});d['scenes'][pk]['fields'][field]=value
 # One recap video, then the existing closing. Old selection and experimental movies stay hidden.
 selection=read(ROOT/'outputs/selection-summary-brand-r02-2026-12-21/release.json');source=ROOT/'outputs/selection-summary-brand-r02-2026-12-21'/selection['file'];assert sha(source)==selection['sha256']
 alias='media/editor/selection-summary-'+selection['sha256'][:8]+'.webm';mirror(alias,source.read_bytes());owned.extend([alias,P+alias]);chapters['chapters'][alias]=selection['chapters']
 key=json.dumps(['eko-bunino',SUMMARY,'brand','',0,alias],ensure_ascii=False,separators=(',',':'))
 assert '$slide:'+SUMMARY not in before['scenes']
 title='От привычек — к выбору квартиры'
 d['scenes']['$slide:'+SUMMARY]={'fields':{'title':title,'stage':'9','position':'first','after':'','needsMode':'none','context':'','detached':'no'},'images':{'hero':{'src':alias,'fit':'contain','kind':'video','muted':True,'loop':False}},'objects':[]}
 d['scenes'][key]={'fields':{'title':title,'intro':'','context':'','manager-cue':'Сначала сравним расположение дома и планировку с вашим обычным днем. Затем проверим мебель и хранение, бюджет, способ оплаты и срок переезда. Оставим два варианта и договоримся о следующем шаге.','manager-cue-action':'Можно поставить ролик на паузу в нужной главе. После просмотра нажмите «Далее»: на итоговом экране собраны сохраненные параметры и пожелания.','manager-cue-action-display':'collapsed','manager-cue-proof':'Сжатое содержание прежних экранов 9-го блока: генплан, образ жизни, мебель и хранение, переезд и оплата, сравнение вариантов, вопросы и следующий шаг. Планы — официальные архивные примеры от 19.12.2026, без подтверждения текущего наличия или цены. Иллюстрация хранения не является фотографией конкретного предлагаемого лота.','route-review':'v1','video-autostart-delay-ms':'2000'},'images':{'hero':{'src':alias,'fit':'contain','kind':'video','muted':True,'loop':False}},'captions':[],'objects':[]}
 for field,value in [('position','after'),('after',SUMMARY)]:
  ck='$slide:'+CLOSING;patches.append({'record':ck,'field':field,'before':before['scenes'][ck]['fields'].get(field)});d['scenes'][ck]['fields'][field]=value
 movies.append({'scene':SUMMARY,'alias':alias,**{k:selection[k]for k in ['sha256','bytes','frames','fps','chapters']},'seconds':30,'recordKeys':[key],'oldAlias':None})
 # Clear only historically conflicting minute details; destination text/icons/order are preserved.
 city=read(ROOT/'outputs/main-city-drive-r02-2026-12-21/fields-patch-proposal.json');citykey=city['recordKey']
 for field,value in city['fieldsPatch'].items():
  assert before['scenes'][citykey]['fields'].get(field)==city['expectedOldFields'][field]
  patches.append({'record':citykey,'field':field,'before':before['scenes'][citykey]['fields'].get(field)});d['scenes'][citykey]['fields'][field]=value
 # Supplied investment videos remain byte-identical. Only stage8 source records and its graph are updated.
 investment=read(ROOT/'outputs/investment-block8-2026-12-21/INTEGRATION-PROPOSAL.json');extraNew=[];extraRecords=[]
 introSource=ROOT/'content/meeting-2026-12-21/investment-block8/investment-goals.webp';introAlias='media/editor/investment-goals-'+sha(introSource)[:8]+'.webp';mirror(introAlias,introSource.read_bytes());owned.extend([introAlias,P+introAlias])
 for item in investment['scenes']:
  rk=item['recordKey']
  if item['scene']=='U15':parts=json.loads(rk);parts[5]='media/brand/photo-71450e7a5df7da1ce35a.webp';rk=json.dumps(parts,ensure_ascii=False,separators=(',',':'))
  assert before['scenes'].get(rk)==item['expectedRecord']
  if rk not in d['scenes']:d['scenes'][rk]={'fields':{},'images':{},'captions':[],'objects':[]};extraNew.append(rk)
  for field,value in item['fieldsPatch'].items():
   if rk in before['scenes']:patches.append({'record':rk,'field':field,'before':before['scenes'][rk].get('fields',{}).get(field)})
   d['scenes'][rk].setdefault('fields',{})[field]=value
  hero=copy.deepcopy(item['hero'])
  if hero['src']=='content/meeting-2026-12-21/investment-block8/investment-goals.webp':hero['src']=introAlias
  if hero.get('kind')=='video':d['scenes'][rk]['fields'].update({'route-review':'v1','video-autostart-delay-ms':'2000'})
  if item['scene']=='S82.1':d['scenes'][rk]['fields']['context']=''
  d['scenes'][rk].setdefault('images',{})['hero']=hero;extraRecords.append(rk)
 screen=investment['screenPatch'];assert before['scenes'].get(screen['key'])==screen['expectedRecord']
 if screen['key']not in d['scenes']:d['scenes'][screen['key']]={'fields':{}};extraNew.append(screen['key'])
 d['scenes'][screen['key']]['fields'].update(screen['fields'])
 for f in investment['movies']:
  source=pathlib.Path(f['absoluteSource']);assert sha(source)==f['sha256'] and source.stat().st_size==f['bytes'];mirror(f['alias'],source.read_bytes());owned.extend([f['alias'],P+f['alias']]);chapters['chapters'][f['alias']]=f['chapters'];movies.append({k:f[k]for k in ['scene','alias','sha256','bytes','frames','fps','seconds','chapters','recordKeys']})
 art='content/meeting-2026-12-21/investment-block8/investment-goals.webp';mirror(art,(ROOT/art).read_bytes());owned.extend([art,P+art])
 layoutKeys=[]
 for lk,value in investment['layoutPatch'].items():
  if lk=='appendSkipped':d['layout']['skipped-slides']=list(dict.fromkeys(d['layout'].get('skipped-slides',[])+value));layoutKeys.append('skipped-slides')
  else:assert lk=='story-links-eight';d['layout'][lk]=value;layoutKeys.append(lk)
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save(OUT/'before.private.json',before);save(OUT/'candidate.private.json',d)
 for name in ['presentation-edits.json',P+'presentation-edits.json']:save(ROOT/name,d)
 mirror('content/video-chapters.json',(json.dumps(chapters,ensure_ascii=False,indent=2)+'\n').encode());mirror('video-chapters-data.js',('window.PresenterVideoChapterData='+json.dumps(chapters['chapters'],ensure_ascii=False,separators=(',',':'))+';\n').encode())
 for name in ['index.html','client.html']:
  path=ROOT/P/name;t=path.read_text('utf8')
  for module in ['meeting-closing.js','meeting-closing.css','video-chapters-data.js','manager.js']:t=re.sub(re.escape(module)+r'\?v=[^"\s]+',module+'?v='+VERSION,t)
  if 'brand-system.css'not in t:t=t.replace('</head>','  <link rel="stylesheet" href="brand-system.css?v='+VERSION+'">\n</head>')
  path.write_text(t,'utf8')
 plan={'baseRefs':refs,'candidateRevision':d['revision'],'summary':SUMMARY,'summaryFrame':key,'closing':CLOSING,'newRecords':['$slide:'+SUMMARY,key]+extraNew,'newFilms':movies,'changedFrameKeys':sorted(set(changed)),'fieldPatches':patches,'ownedAssets':owned,'scope':'main only, no author ref/cache changes','version':VERSION,'investment':{'entry':'U15','chain':['S82.1','S83.1']},'layoutKeys':layoutKeys,'skippedFilmScenes':[f['scene']for f in movies if f['scene']in set(d['layout'].get('skipped-slides',[])+d['layout'].get('hidden-slides',[]))]}
 save(OUT/'plan.json',plan)
 # Scope recovery is stronger than checking selected unchanged examples.
 restored=copy.deepcopy(d)
 for k in plan['newRecords']:del restored['scenes'][k]
 for k in plan['changedFrameKeys']:restored['scenes'][k]['images']['hero']['src']=before['scenes'][k]['images']['hero']['src']
 for item in patches:
  f=restored['scenes'][item['record']]['fields'];old=before['scenes'][item['record']].get('fields',{})
  if item['field']in old:f[item['field']]=old[item['field']]
  else:f.pop(item['field'],None)
 for k in ['revision','updatedAt']:
  if k in before:restored[k]=before[k]
  else:restored.pop(k,None)
 for lk in layoutKeys:
  if lk in before['layout']:restored['layout'][lk]=copy.deepcopy(before['layout'][lk])
  else:restored['layout'].pop(lk,None)
 assert restored==before,'Unplanned authored change';assert d['scenes']['$global']==before['scenes']['$global']
 save(OUT/'scope-checks.json',{'passed':True,'oldDocumentExactlyRecoverable':True,'globalsUnchanged':True,'oldRecordCount':len(before['scenes']),'newRecords':len(plan['newRecords']),'newMovies':len(movies),'onlyAllowedLayoutKeys':layoutKeys})
 subprocess.run(['node','tools/build.mjs'],cwd=ROOT,check=True);print('Prepared31movies, newinvestment→stage9recap→closing, preserved authored data outside scoped fields')
def publish():
 plan=read(OUT/'plan.json');refs=plan['baseRefs'];assert m.fresh()==refs
 qa=read(OUT/'local-checks.json');assert not qa['errors']and all(x['ok']for x in qa['checks'])and len(qa['checks'])>=120
 assert read(OUT/'scope-checks.json')['passed']
 for f in plan['newFilms']:assert sha(ROOT/f['alias'])==f['sha256']
 names=['presentation-edits.json','meeting-closing.js','meeting-closing.css','manager.js','brand-system.css','media/ui/fonts/CoFoSans-Regular.otf','media/ui/fonts/CoFoSans-Medium.otf','index.html','client.html','video-chapters-data.js','content/video-chapters.json']
 owned=[pre+name for pre in ['',P]for name in names]+plan['ownedAssets']
 for folder in ['content/meeting-2026-12-21/selection-summary','content/meeting-2026-12-21/route-neighbourhood','content/meeting-2026-12-21/review-increment','docs/design','openspec/changes/review-movie-quality-and-selection']:
  owned +=[p.relative_to(ROOT).as_posix()for p in (ROOT/folder).rglob('*')if p.is_file()and '__pycache__'not in p.parts]
 for folder in ['content/meeting-2026-12-21/selection-summary','content/meeting-2026-12-21/route-neighbourhood','content/meeting-2026-12-21/review-increment']:
  owned +=[p.relative_to(ROOT).as_posix()for p in (ROOT/P/folder).rglob('*')if p.is_file()and '__pycache__'not in p.parts]
 owned+=['tools/release-review-increment.py','tools/package-review-increment.py','tools/check-review-increment.cjs','tests/meeting-closing.cjs','docs/handoff/REVIEW_INCREMENT_2026_12_21.md','AGENTS.md','docs/handoff/START_HERE.md']
 owned+=['outputs/review-increment-2026-12-21/'+x for x in ['STATE.md','plan.json','scope-checks.json','asset-checks.json','local-checks.json','REPORT.md','gemma-integration-disposition.md']]
 owned+=['outputs/selection-summary-2026-12-21/'+x for x in ['gemma-request.json','gemma-response.json','gemma-disposition.md']]
 assert all((ROOT/x).is_file()for x in owned)
 commit=m.create(refs['refs/heads/main'],owned,{},'Apply Samolet design throughout, reviewed films, investments and final selection')
 changed=set(m.m.git('diff-tree','--no-commit-id','--name-only','-r',refs['refs/heads/main'],commit).decode().splitlines());assert changed<=set(owned)
 for path in ['workspaces',P+'workspaces','team',P+'team','workspace-registry.json','team-state.json']:assert not m.m.git('diff',refs['refs/heads/main'],commit,'--',path),path
 save(OUT/'prepared-publication.json',{'commit':commit,'parent':refs['refs/heads/main'],'owned':sorted(set(owned)),'filesChanged':len(changed),'candidateRevision':plan['candidateRevision'],'authorRefsMustRemain':{k:v for k,v in refs.items()if k!='refs/heads/main'}})
 assert m.fresh()==refs;m.m.git('push','origin',commit+':refs/heads/main');after=m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main')
 save(OUT/'publication.json',{'main':commit,'before':refs,'after':after,'force':False,'authorRefsUnchanged':True,'candidateRevision':plan['candidateRevision']});m.m.git('update-ref','refs/heads/codex/review-increment-2026-12-21',commit);print(json.dumps({'main':commit,'authorRefsUnchanged':True}))

def accept():
 plan=read(OUT/'plan.json');pub=read(OUT/'publication.json');refs=m.fresh();assert refs['refs/heads/main']==pub['main'];assert all(refs.get(k)==v for k,v in pub['before'].items()if k!='refs/heads/main')
 qa=read(OUT/'public-checks.json');media=read(OUT/'public-media-checks.json');stress=read(OUT/'public-closing-stress.json')
 assert len(qa['checks'])>=165 and not qa['errors']and all(x['ok']for x in qa['checks']);assert media['complete']and media['passed']and len(media['checks'])==31;assert stress['ok'];assert read(OUT/'deployment-final-checks.json')['passed']
 assert json.loads(m.blob(pub['main'],'presentation-edits.json'))==read(OUT/'candidate.private.json')
 for f in plan['newFilms']:
  item=next(x for x in media['checks']if x['scene']==f['scene']);assert item['sha256']==f['sha256']and item['bytes']==f['bytes']
 report=(OUT/'REPORT.md').read_text('utf8').replace('Public acceptance remains pending until actual deployment.',f"Actual public acceptance: {len(qa['checks'])} checks,0errors, no JSON/media/CSS fixtures. All31public files match full accepted SHA and byte size. The27-needs layout stress also passes, with the final action inside the1000pxcanvas.")
 local=read(OUT/'local-checks.json');assert not local['errors']and all(x['ok']for x in local['checks']);report=re.sub(r'Local acceptance: \d+ actual two-window checks',f"Local acceptance: {len(local['checks'])} actual two-window checks",report);report=report.replace('6new records;',str(len(plan['newRecords']))+'new records;')
 report+='\n\nPublished content '+pub['main']+' (initial full payload '+pub.get('contentMain',pub['main'])+'). Pages network deployment attempts are retained, including the wait for the newer build. The initial workflow was superseded by the compact-closing CSS patch, not a content failure. Final deployment compares actual bytes to accepted Git blobs; initial checkout comparisons falsely differed for two CRLF JavaScript files after deployment. The Git-blob SHA checks pass without normalizing actual public bytes.\n'
 (OUT/'REPORT.md').write_text(report,'utf8')
 handoff=ROOT/'docs/handoff/REVIEW_INCREMENT_2026_12_21.md';t=handoff.read_text('utf8').replace('Статус до публичной приемки: подготовка.','Статус: опубликовано и проверено на GitHub Pages.');handoff.write_text(t,'utf8')
 task=ROOT/'openspec/changes/review-movie-quality-and-selection/tasks.md';task.write_text(task.read_text('utf8').replace('- [ ] Publish and verify public','- [x] Publish and verify public'),'utf8')
 with(OUT/'STATE.md').open('a',encoding='utf8')as f:f.write(f'\nPublic acceptance complete: {len(qa["checks"])}checks/0errors,31exactactualmedia hashes,27needs stress fits928.75pxof1000. Actual client/manager flow, CSS+CoFo400/500, allmoviechapters/seek/intrinsicratio, archivedT02.2,Evgenii selector confirmed. Content main{pub["main"]}; no authorrefs changed.\n')
 a={'contentMain':pub['main'],'firstContentMain':pub.get('contentMain',pub['main']),'candidateRevision':plan['candidateRevision'],'publicBrowserChecks':len(qa['checks']),'publicMoviesExactSHA':31,'chapters':sum(len(f['chapters'])for f in plan['newFilms']),'publicStress':stress,'authorRefsUnchanged':True,'force':False};save(OUT/'acceptance.json',a)
 owned=['tools/release-review-increment.py','tools/fix-investment-entry-key.py','tools/check-review-increment.cjs','tools/check-closing-stress.cjs','tools/check-review-deployment.py','tools/verify-review-public-media.py','docs/handoff/REVIEW_INCREMENT_2026_12_21.md','openspec/changes/review-movie-quality-and-selection/tasks.md','openspec/changes/video-framing-without-bands/tasks.md']
 owned+=['outputs/review-increment-2026-12-21/'+x for x in ['STATE.md','REPORT.md','publication.json','acceptance.json','plan.json','scope-checks.json','local-checks.json','deployment-checks.json','deployment-final-checks.json','public-checks.json','public-media-checks.json','local-closing-stress.json','public-closing-stress.json']]
 owned+=['outputs/review-increment-2026-12-21/'+x for x in ['public-closing-client.jpg','public-closing-manager.jpg','public-closing-goals-client.jpg','public-overview-client.jpg','public-closing-stress.jpg']]
 commit=m.create(pub['main'],owned,{},'Record public acceptance of the full reviewed Samolet increment')
 changed=set(m.m.git('diff-tree','--no-commit-id','--name-only','-r',pub['main'],commit).decode().splitlines());assert changed<=set(owned);assert m.fresh()==refs
 m.m.git('push','origin',commit+':refs/heads/main');after=m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main');m.m.git('update-ref','refs/heads/codex/review-increment-2026-12-21',commit);save(OUT/'acceptance-publication.json',{'main':commit,'contentMain':pub['main'],'authorRefsUnchanged':True,'metadataOnly':True});print(json.dumps({'main':commit,'contentMain':pub['main'],'publicChecks':len(qa['checks']),'publicMovies':31}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','publish','accept']);a=p.parse_args();globals()[a.mode]()
