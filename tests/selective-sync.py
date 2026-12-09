"""Offline sync resume/CAS regression; fake credentials, fake API, no GitHub writes."""
import copy,importlib.util,json,pathlib,tempfile,types,urllib.parse
spec=importlib.util.spec_from_file_location('selective_sync',pathlib.Path(__file__).resolve().parents[1]/'tools/sync-maria-client.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[]
def check(name,ok):
 checks.append({'name':name,'ok':bool(ok)})
 if not ok:raise AssertionError(name)
key=json.dumps(['eco','U01','brand','','','photo']);later=json.dumps(['eco','U15','brand','','','photo'])
source={'schemaVersion':2,'scenes':{key:{'fields':{'title':'Maria','manager-cue':'not copied'},'objects':[],'images':{},'captions':[]}},'layout':{}}
target={'schemaVersion':2,'scenes':{key:{'fields':{'title':'Old','intro':'removed','manager-cue':'keep','nav-title-X':'keep too'},'objects':[{'id':'visual'}],'images':{},'captions':[{'id':'old','text':'old'}]},later:{'fields':{'title':'later'},'objects':[],'images':{}}},'layout':{'client-blocks':['visual','intro']}}
result,changed=m.sync(source,target)
check('Only client fields are replaced',result['scenes'][key]['fields']=={'title':'Maria','manager-cue':'keep','nav-title-X':'keep too'})
check('Approved caption deletion is propagated',result['scenes'][key]['captions']==[])
check('Later stages and layout are unchanged',result['scenes'][later]==target['scenes'][later] and result['layout']==target['layout'])
check('Input is not mutated',target['scenes'][key]['fields']['title']=='Old')
again,changes=m.sync(source,result);check('A completed sync is idempotent',not changes and again==result)
actualRun=m.subprocess.run
m.subprocess.run=lambda *args,**kwargs:types.SimpleNamespace(returncode=0,stdout='username=fixture\npassword=fake-offline-token\n')
actualOut=m.OUT
try:
 for failure in ['before-patch','after-patch','none']:
  with tempfile.TemporaryDirectory() as directory:
   m.OUT=pathlib.Path(directory);refs={};steps=[];counter=[100];parents={};patches=[];inject=[failure!='none']
   for index,ident in enumerate(['final','evgeniiz','nikitas','marial'],1):
    sha=f'{index:040x}';ref='main' if ident=='final' else 'codex/edit/'+ident;refs[ref]=sha
    steps.append({'id':ident,'ref':ref,'sha':sha,'path':'presentation-edits.json' if ident=='final' else f'workspaces/{ident}/presentation-edits.json','basePath':f'workspaces/{ident}/base.json','next':copy.deepcopy(result),'nextBase':copy.deepcopy(result),'changed':[key],'baseChanged':[key]})
   data={'source':steps[-1]['sha'],'media':{},'steps':steps}
   def api(method,path,body=None,optional=False):
    path=urllib.parse.unquote(path)
    if path.startswith('/git/ref/heads/'):return {'object':{'sha':refs[path.removeprefix('/git/ref/heads/')]}}
    if path.startswith('/contents/'):return None
    if path.startswith('/git/commits/') and method=='GET':return {'tree':{'sha':path.rsplit('/',1)[1]}}
    if path=='/git/trees':counter[0]+=1;return {'sha':f'{counter[0]:040x}'}
    if path=='/git/commits':counter[0]+=1;sha=f'{counter[0]:040x}';parents[sha]=body['parents'][0];return {'sha':sha}
    if path.startswith('/git/refs/heads/'):
     ref=path.removeprefix('/git/refs/heads/');assert body['force'] is False;assert parents[body['sha']]==refs[ref]
     fail=ref=='codex/edit/nikitas' and inject[0]
     if fail and failure=='before-patch':inject[0]=False;raise RuntimeError('fixture connection lost before apply')
     refs[ref]=body['sha'];patches.append(ref)
     if fail and failure=='after-patch':inject[0]=False;raise RuntimeError('fixture acknowledgment lost after apply')
     return {'object':{'sha':refs[ref]}}
    raise AssertionError((method,path))
   m.api=api
   try:m.apply(data)
   except RuntimeError as error:
    assert failure!='none';check('Partial failure retains a pending receipt: '+failure,json.loads((m.OUT/'sync-receipt.json').read_text())['pending']['id']=='nikitas')
   m.apply(data)
   receipt=json.loads((m.OUT/'sync-receipt.json').read_text());check('Resume completes four refs: '+failure,receipt['done'] and len(receipt['completed'])==4)
   check('Resume never applies a completed ref twice: '+failure,len(patches)==4 and len(set(patches))==4)
   check('All commits are descendants of each original head: '+failure,all(parents[refs[w['ref']]]==w['sha'] for w in steps))
   m.apply(data);check('Repeated successful apply writes nothing: '+failure,len(patches)==4)
finally:m.OUT=actualOut;m.subprocess.run=actualRun
out=actualOut/'sync-offline-verification.json';out.write_text(json.dumps({'checks':checks,'noLiveWrites':True},indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':len(checks),'noLiveWrites':True}))
