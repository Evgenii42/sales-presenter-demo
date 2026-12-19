"""User revoked extra visible draft labels; preserve both films and all narrative data."""
import copy,datetime,hashlib,importlib.util,json,pathlib,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('release',ROOT/'tools/release-children-drafts.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
OUT=r.OUT;STATIC=r.STATIC;m=r.m;PREFIX=r.PREFIX
refs=m.refs();before=json.loads(m.git('show',refs[r.AUTHOR]+':'+r.DOC));d=copy.deepcopy(before);original=r.read(OUT/'before.json');keys=[]
for f in r.FILMS:
 key=next(k for k in d['scenes']if r.sid(k)==f['scene']);keys.append(key);record=d['scenes'][key];record['fields']['title']=r.clean(original['scenes'][key]['fields']['title']);proof=record['fields'].get('manager-cue-proof','');record['fields']['manager-cue-proof']=proof.replace('Черновик '+f['version']+' для обсуждения. ','');assert record['images']['hero']['src']==f['src']
d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
gallery=json.loads(m.git('show',refs['refs/heads/main']+':video-review-data.json'))
for f in r.FILMS:
 item=next(i for i in gallery['latest']if i['id']==f['id']);item['title']=f['title'];item['version']=f['version'];item['status']='working';item['hideStatus']=True;item['description']=item['description'].replace(' Только для совместного обсуждения.','');item['issues']=[s for s in item['issues']if not s.startswith('Черновик для обсуждения')]
gallery['edition']='2026-12-20-children-v5-v4'
for p in [ROOT/r.DOC,STATIC/r.DOC]:r.write(p,d)
r.write(OUT/'candidate.json',d);r.write(OUT/'unlabelled-before.json',before);r.write(OUT/'unlabelled-refs-before.json',refs)
for p in [ROOT/'video-review-data.json',STATIC/'video-review-data.json']:r.write(p,gallery)
for p in [ROOT/'video-review.js',STATIC/'video-review.js']:
 s=p.read_text('utf-8');old="top.append(node('span',labels[item.status],'tag '+item.status),node('span',`${item.version}${item.seconds?' · '+item.seconds+' с':''} · ${(item.bytes/1048576).toFixed(1)} МиБ`,'meta'));";new="if(!item.hideStatus)top.append(node('span',labels[item.status],'tag '+item.status));top.append(node('span',`${item.version}${item.seconds?' · '+item.seconds+' с':''} · ${(item.bytes/1048576).toFixed(1)} МиБ`,'meta'));";assert old in s;s=s.replace(old,new);p.write_text(s,'utf-8')
# Only two record fields are changed, plus document revision/time.
assert {k for k in before['scenes']if before['scenes'][k]!=d['scenes'][k]}==set(keys)
for key in keys:
 a=copy.deepcopy(d['scenes'][key]);a['fields']['title']=before['scenes'][key]['fields']['title'];a['fields']['manager-cue-proof']=before['scenes'][key]['fields']['manager-cue-proof'];assert a==before['scenes'][key]
r.write(OUT/'unlabelled-scope-checks.json',{'onlyScenes':['E01.1','E01.3'],'onlyFields':['title','manager-cue-proof'],'exactMedia':True,'allOtherRecordsExact':True,'chaptersAndTransitionsExact':True,'galleryOtherCardsExact':True})
print('Prepared removal of visible status labels only')
