"""Guarded first increment: shorten stage five while preserving all source media."""
import importlib.util,json,pathlib,argparse,uuid,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/meeting-stage-five-six-2026-12-19/phase-one'
spec=importlib.util.spec_from_file_location('publication',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.OUT=OUT
VIDEOS={'E01.1','E01.3','E02.1','E02.3','E03.1','E03.2','E04.1','E04.2'}
SPORT='C-f2516e4d-a8d7-4da4-ab08-5c7ac9ed431d';OLDINTRO='C-f9506daf-e28b-57df-9c15-0d336f3ba34a';PREV='C-4e28ec96-567a-4999-a830-e39d87927cce'
SKIP={'C-c3fc0128-de57-5a01-a3e4-0e5210ff5c65','E01.4','E01.5','C-37b672ba-1e3c-4c7f-a868-d5c5ad8afdfb','E01.6','C-8db79db0-270e-424c-beaf-d1e64ae5c145','U07R','C-714bba27-6e70-51c0-9ee5-5127d06ad08a','C-28478cb9-c68b-5efe-b2ea-617bc1c3b184',OLDINTRO}
def prepare():
 m.guard();assert not(OUT/'candidate.json').exists();before=m.read(OUT/'before.json');d=json.loads(json.dumps(before));changed=[]
 for key,r in d['scenes'].items():
  if key.startswith('[')and m.sid(key)in VIDEOS and r.get('images',{}).get('hero',{}).get('kind')=='video':
   r['fields'].update({'route-review':'v1','video-autostart-delay-ms':'2000'});changed.append(key)
 assert len(changed)==8
 for key,r in d['scenes'].items():
  if key.startswith('[')and m.sid(key)==SPORT:
   r['fields']['manager-cue']='Можно начать с короткой разминки во дворе. Здесь есть уличные тренажеры и площадки для активных игр. Затем посмотрим прогулку у дома и тренировку после работы.';r['fields']['manager-cue-proof']='В кадре - дворовая площадка по исходному фото проекта. Дворовые тренажеры и места для активных игр показаны в брендовых материалах. Отдельная спортивная зона школы «Альфа» не означает свободный доступ всем жителям; ее условия уточняются отдельно. Два следующих фильма показывают прогулку и занятия после работы. Исходная детская редакция этого кадра сохранена в before.json.';changed.append(key)
 links=d['layout']['story-links-five'];remove={PREV+'|'+SPORT+'|any',SPORT+'|E01.5|any',OLDINTRO+'|E02.1|any'};assert remove<=set(links)
 d['layout']['story-links-five']=[x for x in links if x not in remove]+[PREV+'|E01.5|any',OLDINTRO+'|'+SPORT+'|any',SPORT+'|E02.1|any']
 d['layout']['skipped-slides']=sorted(set(d['layout'].get('skipped-slides',[]))|SKIP)
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();m.write(OUT/'candidate.json',d);m.write(OUT/'plan.json',dict(revision=d['revision'],changedKeys=changed,newSkipped=sorted(SKIP),media=[],refsBefore=m.read(OUT/'refs-before.json')))
 for path in [ROOT/m.PATH,ROOT/m.PREFIX/m.PATH]:m.write(path,d)
 print(json.dumps({'revision':d['revision'],'videoPolicies':len(VIDEOS),'changedRecords':len(changed),'newSkipped':len(SKIP)}))
def verify():
 before=m.read(OUT/'before.json');d=m.read(OUT/'candidate.json');plan=m.read(OUT/'plan.json');checks=[]
 def check(name,value):checks.append({'name':name,'ok':bool(value)});assert value,name
 check('Only eight policies and the moved sport narration change',set(k for k in set(before['scenes'])|set(d['scenes'])if before['scenes'].get(k)!=d['scenes'].get(k))==set(plan['changedKeys'])and all(m.sid(k)in VIDEOS|{SPORT}for k in plan['changedKeys']))
 for key in [k for k in plan['changedKeys']if m.sid(k)in VIDEOS]:
  a=json.loads(json.dumps(d['scenes'][key]));a['fields'].pop('route-review',None);a['fields'].pop('video-autostart-delay-ms',None);check('Preserved all content/objects/images '+m.sid(key),a==before['scenes'][key])
 for key in [k for k in plan['changedKeys']if m.sid(k)==SPORT]:
  a=json.loads(json.dumps(d['scenes'][key]));a['fields']['manager-cue']=before['scenes'][key]['fields']['manager-cue'];a['fields']['manager-cue-proof']=before['scenes'][key]['fields']['manager-cue-proof'];check('Moved sport visual, positions and objects preserved',a==before['scenes'][key])
 check('Only stage-five graph and skip list change',all(before['layout'].get(k)==d['layout'].get(k)for k in set(before['layout'])|set(d['layout'])if k not in ['story-links-five','skipped-slides']))
 check('Previous skips retained and new skips are approved stage-five IDs',set(before['layout']['skipped-slides'])<=set(d['layout']['skipped-slides'])and set(d['layout']['skipped-slides'])-set(before['layout']['skipped-slides'])<=SKIP)
 check('Only the author fallback receives the candidate',m.read(ROOT/m.PATH)==d and m.read(ROOT/m.PREFIX/m.PATH)==d)
 ref=plan['refsBefore']['refs/heads/main']
 for path in ['presentation-edits.json',m.PREFIX+'presentation-edits.json','workspace-registry.json','team-state.json','workspaces/evgeniiz/base.json','team/accepted/evgeniiz.json','workspaces/nikitas/presentation-edits.json','workspaces/zhanna/presentation-edits.json','workspaces/marial/presentation-edits.json']:
  check('Preserved '+path,(ROOT/path).read_bytes().replace(b'\r\n',b'\n')==m.git('show',ref+':'+path).replace(b'\r\n',b'\n'))
 paths={r['images']['hero']['src']for key,r in before['scenes'].items()if key.startswith('[')and m.sid(key)in VIDEOS and 'hero'in r.get('images',{})}
 check('All eight existing films are byte-identical',len(paths)==8 and all(m.git('hash-object',str(ROOT/p)).decode().strip()==m.git('rev-parse',plan['refsBefore'][m.AUTHOR]+':'+p).decode().strip()for p in paths))
 m.write(OUT/'scope-checks.json',dict(checks=checks,errors=[]));print(json.dumps({'passed':len(checks),'errors':[]}))
m.verify=verify
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','verify','publish']);args=p.parse_args()
 if args.mode=='prepare':prepare()
 elif args.mode=='verify':verify()
 else:m.publish('Shorten selected infrastructure stories in Evgenii workspace')
