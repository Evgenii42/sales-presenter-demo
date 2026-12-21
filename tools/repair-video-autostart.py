"""Normalize active main video policies without changing media or other authored fields."""
import argparse,copy,datetime,importlib.util,json,pathlib,uuid
R=pathlib.Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('release',R/'tools/release-review-increment.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);O=R/'outputs/video-autostart-2026-12-21';P=m.P
def read(p):return m.read(p)
def save(p,v):m.save(p,v)
def prepare():
 refs=m.m.fresh();before=json.loads(m.m.blob(refs['refs/heads/main'],'presentation-edits.json'));d=copy.deepcopy(before);hidden=set(d['layout'].get('hidden-slides',[])+d['layout'].get('skipped-slides',[]));patches=[];inventory=[]
 for key,record in d['scenes'].items():
  try:parts=json.loads(key);scene=parts[1]
  except (ValueError,TypeError,IndexError):continue
  videos=[v['src']for v in record.get('images',{}).values()if v.get('src','').lower().endswith('.webm')]
  if not videos or scene in hidden:continue
  inventory.append({'scene':scene,'recordKey':key,'videos':videos,'before':{k:record.get('fields',{}).get(k)for k in ['route-review','video-autostart-delay-ms','video-autostart-once']}})
  for field,value in [('route-review','v1'),('video-autostart-delay-ms','2000')]:
   if record.setdefault('fields',{}).get(field)!=value:patches.append({'key':key,'field':field,'before':record['fields'].get(field),'after':value});record['fields'][field]=value
 rent=[x for x in inventory if x['scene']=='S82.1'];assert len(rent)==1;rk=rent[0]['recordKey'];line='1,39 млн — условная модель 2026–2028, до расходов и налогов.';assert d['scenes'][rk]['fields']['context']==line;assert '2026–2028'in d['scenes'][rk]['fields']['manager-cue-proof'];patches.append({'key':rk,'field':'context','before':line,'after':''});d['scenes'][rk]['fields']['context']=''
 assert {json.loads(x['key'])[1]for x in patches}=={'S82.1','S83.1','C-1457d240-17db-4c24-9f62-4adbb125f71e'}
 restored=copy.deepcopy(d)
 for x in patches:
  old=before['scenes'][x['key']].get('fields',{});f=restored['scenes'][x['key']]['fields']
  if x['field']in old:f[x['field']]=old[x['field']]
  else:f.pop(x['field'],None)
 assert restored==before
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save(O/'before.private.json',before);save(O/'candidate.private.json',d)
 scenes=[]
 for row in inventory:
  fields=d['scenes'][row['recordKey']]['fields'];assert fields['route-review']=='v1'and fields['video-autostart-delay-ms']=='2000'
  if row['scene']not in [x['scene']for x in scenes]:scenes.append({'scene':row['scene'],'alias':row['videos'][0],'once':fields.get('video-autostart-once')})
 assert len(scenes)==30
 save(O/'plan.json',{'baseRefs':refs,'candidateRevision':d['revision'],'patches':patches,'inventory':inventory,'scenes':scenes,'authoredOtherwiseExactlyRecoverable':True,'scope':'main only; original media and other author refs unchanged'})
 for pre in ['',P]:save(R/(pre+'presentation-edits.json'),d)
 print(json.dumps({'visibleVideoScenes':len(scenes),'videoRecords':len(inventory),'fieldsChanged':len(patches),'scenesChanged':sorted({json.loads(x['key'])[1]for x in patches})}))
def publish():
 plan=read(O/'plan.json');refs=plan['baseRefs'];assert m.m.fresh()==refs;qa=read(O/'local-checks.json');assert not qa['errors']and len(qa['autostarts'])==30 and all(x['ok']for x in qa['autostarts']);assert read(O/'local-manual-checks.json')['passed'];assert(O/'gemma-response.json').exists()
 owned=['presentation-edits.json',P+'presentation-edits.json','tools/repair-video-autostart.py','tools/check-video-autostart.cjs','tools/check-video-autostart-manual.cjs','tools/release-review-increment.py']
 owned+=[p.relative_to(R).as_posix()for p in(R/'openspec/changes/active-video-autostart').rglob('*')if p.is_file()]
 owned+=['outputs/video-autostart-2026-12-21/'+x for x in ['plan.json','local-checks.json','local-manual-checks.json','gemma-response.json','gemma-disposition.md','REPORT.md']]
 commit=m.m.create(refs['refs/heads/main'],owned,{},'Enable two-second loaded-video autoplay throughout main and move rental clarification to manager help')
 for path in ['media',P+'media','workspaces',P+'workspaces','team',P+'team','editor.js',P+'editor.js','media-controls.js',P+'media-controls.js']:assert not m.m.m.git('diff',refs['refs/heads/main'],commit,'--',path),path
 assert m.m.fresh()==refs;m.m.m.git('push','origin',commit+':refs/heads/main');after=m.m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main');save(O/'publication.json',{'main':commit,'before':refs,'after':after,'mediaUnchanged':True,'authorRefsUnchanged':True,'candidateRevision':plan['candidateRevision']});m.m.m.git('update-ref','refs/heads/codex/video-autostart-2026-12-21',commit);print(json.dumps({'main':commit,'mediaUnchanged':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','publish']);globals()[p.parse_args().mode]()
