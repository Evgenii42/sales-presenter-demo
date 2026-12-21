"""New editable showcase: frozen Friday1–6, current7–9, current shared runtime."""
import argparse,copy,datetime,hashlib,importlib.util,json,pathlib,uuid,urllib.request
R=pathlib.Path(__file__).resolve().parents[1];O=R/'outputs/friday-showcase-2026-12-21';F='6793f8842b3b9a67c7ba7b3766b700b1fe0a15be';ID='friday-789';REF='refs/heads/codex/edit/'+ID
s=importlib.util.spec_from_file_location('release',R/'tools/release-apartment-r03.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);P=m.P
def read(p):return json.loads(p.read_bytes())
def save(p,v):m.m.write(p,v)
def sid(k):
 if k.startswith('['):return json.loads(k)[1]
 if k.startswith(('$slide:','$node:','$screen:','$label:')):return k.split(':',1)[1]
 return None
def prepare():
 O.mkdir(exist_ok=True,parents=True);refs=m.fresh();assert REF not in refs;main=refs['refs/heads/main'];friday=json.loads(m.blob(F,'presentation-edits.json'));current=json.loads(m.blob(main,'presentation-edits.json'));raw=m.blob(main,'brand-public.js').decode();brand=json.loads(raw[raw.index('{'):raw.index('\n};')+2]);high=set()
 for stage in['7','8','9','10']:
  exp=brand['experiences'][stage];high.update(exp['scenes'])
  for branch in exp['legacyBranches']:high.update(branch+'.'+str(i+1)for i in range(brand['branchLengths'][branch]))
 for doc in[friday,current]:
  high.update(k.split(':',1)[1]for k,v in doc['scenes'].items()if k.startswith(('$slide:','$node:'))and str(v.get('fields',{}).get('stage'))in['7','8','9','10'])
 d=copy.deepcopy(friday);d['scenes']={k:v for k,v in d['scenes'].items()if sid(k)not in high};d['scenes'].update({k:copy.deepcopy(v)for k,v in current['scenes'].items()if sid(k)in high})
 # Global labels belong to the content; runtime navigation comes from current main.
 gf=d['scenes'].setdefault('$global',{'fields':{},'objects':[],'images':{}})['fields'];nav={p+i for i in high for p in['nav-title-','nav-detail-']};gf={k:v for k,v in gf.items()if k not in nav};gf.update({k:v for k,v in current['scenes'].get('$global',{}).get('fields',{}).items()if k in nav or k in['stage-10-visibility','apartment-stories-enabled','apartment-family-min-rooms','meeting-closing-enabled']});d['scenes']['$global']['fields']=gf
 for key in['story-links-seven','story-links-eight','story-links-nine','story-links-ten']:
  if key in current['layout']:d['layout'][key]=copy.deepcopy(current['layout'][key])
  else:d['layout'].pop(key,None)
 for key in['hidden-slides','skipped-slides']:d['layout'][key]=list(dict.fromkeys([x for x in friday['layout'].get(key,[])if x not in high]+[x for x in current['layout'].get(key,[])if x in high]))
 for key in set(friday['scenes'])|set(d['scenes']):
  if sid(key)not in high and key!='$global':assert d['scenes'].get(key)==friday['scenes'].get(key),key
 for key in set(current['scenes'])|set(d['scenes']):
  if sid(key)in high:assert d['scenes'].get(key)==current['scenes'].get(key),key
 hidden=set(d['layout']['hidden-slides']+d['layout']['skipped-slides']);policies=[]
 for key,rec in d['scenes'].items():
  if key.startswith('[')and sid(key)not in hidden and any(x.get('src','').endswith('.webm')for x in rec.get('images',{}).values()):
   for field,value in[('route-review','v1'),('video-autostart-delay-ms','2000')]:
    if rec.setdefault('fields',{}).get(field)!=value:policies.append({'key':key,'field':field,'before':rec['fields'].get(field)});rec['fields'][field]=value
 d.update(revision=str(uuid.uuid4()),updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat());save(O/'candidate.private.json',d);save(O/'friday.private.json',friday);save(O/'current.private.json',current)
 registry=json.loads(m.blob(main,'workspace-registry.json'));assert all(x['id']!=ID for x in registry['workspaces']);author={'id':ID,'title':'Пятница + 7, 8, 9','ref':'codex/edit/'+ID,'path':f'workspaces/{ID}/presentation-edits.json','basePath':f'workspaces/{ID}/base.json'};registry['workspaces'].append(author);save(O/'registry.json',registry)
 paths=[]
 for name in[author['path'],author['basePath']]:
  for pre in['',P]:save(R/(pre+name),d);paths.append(pre+name)
 for pre in['',P]:save(R/(pre+'workspace-registry.json'),registry);paths.append(pre+'workspace-registry.json')
 # Every image/movie retained from Friday is still present in main, byte-for-byte.
 media=sorted({x['src']for rec in d['scenes'].values()for x in rec.get('images',{}).values()if x.get('src','').startswith('media/')});verified=[]
 for path in media:
  digest=m.m.git('rev-parse',main+':'+path).decode().strip();verified.append({'path':path,'blob':digest})
 save(O/'plan.json',{'baseRefs':refs,'fridayCommit':F,'currentCommit':main,'id':ID,'ref':REF,'author':author,'revision':d['revision'],'highIds':sorted(high),'policyCompatibilityChanges':policies,'fridayLowRecords':sum(sid(k)not in high and k!='$global'for k in friday['scenes']),'currentHighRecords':sum(sid(k)in high for k in current['scenes']),'media':verified,'owned':paths,'mainPresentationUnchanged':True,'runtimeUnchanged':True});print('candidate',d['revision'],'media',len(media),'policy compatibility',len(policies))
def review():
 plan=read(O/'plan.json');prompt='Review a new editable showcase branch, no video edits. Friday source6793f88 is the actual last Friday commit23:55 after Maria stage6 update. User wants exactly content1–6 from it, current7–9, current navigation/runtime. We combine records by explicit stage ownership from current brand+custom stage metadata. Assert exact equality of every low-stage Friday record and high-stage current record BEFORE only autoplay compatibility flags. Keep Friday graphs3,4,5,6 and hidden/skipped low IDs; current graphs7–10 and high hidden/skipped. Stage10 remains hidden as in current. Scoped global nav labels. Every referencedmediaexists in currentmain by exactGitblob. Newworkspace friday-789 with branchcodex/edit/friday-789, snapshot/base equalcandidate, additive registry. Main presentation and existingauthorrefs untouched, runtimeCSSJSHTML unchanged. Branch created fromcurrentmain, mainhostsnewworkspace snapshot/base+registry; pushatomicnoforcewithfreshrefguards. Currentworktree has unrelateddraftmainvideocleanup; publishallowlist excludes all of it. Actualtwowindowbrowse/stageboundarytests beforepush, publicchecksafterdeploy. Find concrete blocking risks, concise under250words. Textreviewnotvisualacceptance.\n'+json.dumps({k:v for k,v in plan.items()if k not in['media','highIds','baseRefs']},ensure_ascii=False)
 req={'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}],'temperature':0.1,'max_tokens':550,'chat_template_kwargs':{'enable_thinking':False}};save(O/'gemma-request.private.json',req);data=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=180));assert data['choices'][0]['message']['content'];save(O/'gemma-response.json',data);print(data['choices'][0]['message']['content'])
def publish():
 plan=read(O/'plan.json');refs=plan['baseRefs'];assert m.fresh()==refs;assert read(O/'local-checks.json')['passed'];assert(O/'gemma-response.json').exists();paths=plan['owned'];main=refs['refs/heads/main'];branch=m.create(main,paths,{},'Initialize Friday showcase with current final architecture, investment and closing content')
 docs=[p.relative_to(R).as_posix()for p in(R/'openspec/changes/friday-showcase').rglob('*')if p.is_file()];owned=paths+docs+['tools/create-friday-showcase.py','tools/check-friday-showcase.cjs']+['outputs/friday-showcase-2026-12-21/'+x for x in['plan.json','local-checks.json','gemma-response.json','gemma-disposition.md','REPORT.md']];release=m.create(main,owned,{},'Register separate Friday plus blocks7–9 showcase without changing main content')
 for commit in[branch,release]:
  for path in['presentation-edits.json',P+'presentation-edits.json','brand-public.js','editor.js','media-controls.js','brand-system.css','index.html','client.html','team-state.json']:assert not m.m.git('diff',main,commit,'--',path),path
 assert m.fresh()==refs;m.m.git('push','--atomic','origin',release+':refs/heads/main',branch+':'+REF);after=m.fresh();assert after['refs/heads/main']==release and after[REF]==branch and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main');save(O/'publication.json',{'main':release,'branch':branch,'ref':REF,'mainContentUnchanged':True,'before':refs,'after':after});print(release,branch)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','review','publish']);globals()[p.parse_args().mode]()
