"""Exercise real GitHub CAS only in a unique temporary QA branch. Never write main."""
import base64, concurrent.futures, json, os, pathlib, subprocess, time, urllib.error, urllib.parse, urllib.request, uuid

root=pathlib.Path(__file__).resolve().parents[1]
out=root/'outputs/concurrency-review-2026-12-05';out.mkdir(exist_ok=True)
report={'scope':'real GitHub API, temporary QA ref only','tests':[],'mainWrites':0,'created':False,'cleanup':None}
repo='https://api.github.com/repos/Evgenii42/sales-presenter-demo'
branch='codex/qa-concurrency-20261205-'+uuid.uuid4().hex[:8]
refpath='/git/refs/heads/'+urllib.parse.quote(branch,safe='')
getref='/git/ref/heads/'+urllib.parse.quote(branch,safe='')
created=False
def auth():
    env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'Never'}
    result=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath=Evgenii42/sales-presenter-demo.git\n\n',text=True,capture_output=True,env=env,cwd=root,timeout=20)
    if result.returncode:
        raise RuntimeError('Existing Git credential is unavailable without an interactive prompt')
    values=dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)
    if not values.get('password'):raise RuntimeError('No existing Git credential returned')
    return 'Basic '+base64.b64encode((values.get('username','git')+':'+values['password']).encode()).decode()
authorization=None
def request(method,path,data=None,allow_error=False):
    if method!='GET':
        if path.startswith('/contents/'):
            assert data['branch']==branch and '/.qa-concurrency/' in path
        elif path.startswith('/git/refs'):
            assert path==refpath or (path=='/git/refs' and data['ref']=='refs/heads/'+branch)
        else:assert path in ['/git/trees','/git/commits']
    headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'PresenterIsolatedConcurrencyReview','Authorization':authorization}
    req=urllib.request.Request(repo+path,data=None if data is None else json.dumps(data).encode(),headers=headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=30) as response:
            raw=response.read();return response.status,json.loads(raw) if raw else {}
    except urllib.error.HTTPError as error:
        if allow_error:return error.code,{}
        raise RuntimeError('GitHub HTTP '+str(error.code)+' for '+path) from None
def contents(name):
    return '/contents/.qa-concurrency/'+name+'.json'
def get_file(name):return request('GET',contents(name)+'?ref='+urllib.parse.quote(branch,safe=''))[1]
def put_file(name,value,sha):
    started=time.monotonic()
    status,_=request('PUT',contents(name),{'message':'Isolated concurrency QA','branch':branch,'sha':sha,'content':base64.b64encode(json.dumps(value).encode()).decode()},True)
    return {'name':name,'status':status,'elapsedMs':round((time.monotonic()-started)*1000)}
try:
    authorization=auth()
    _,main=request('GET','/git/ref/heads/main');main_sha=main['object']['sha'];report['mainBefore']=main_sha
    _,parent=request('GET','/git/commits/'+main_sha)
    request('POST','/git/refs',{'ref':'refs/heads/'+branch,'sha':main_sha});created=True;report['created']=True;report['branch']=branch
    _,tree=request('POST','/git/trees',{'base_tree':parent['tree']['sha'],'tree':[{'path':'.qa-concurrency/'+name+'.json','mode':'100644','type':'blob','content':json.dumps({'revision':'initial','value':name})} for name in ['shared','independent-0','independent-1','independent-2','independent-3']]})
    _,commit=request('POST','/git/commits',{'message':'Initialize isolated concurrency probe','tree':tree['sha'],'parents':[main_sha]})
    request('PATCH',refpath,{'sha':commit['sha'],'force':False})
    initial=get_file('shared')['sha']
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        same=list(pool.map(lambda value:put_file('shared',{'revision':uuid.uuid4().hex,'value':value},initial),['author-A','author-B']))
    report['tests'].append({'name':'Two writers use the same file SHA','requests':same,'accepted':sum(x['status'] in [200,201] for x in same),'protected':sum(x['status'] in [409,422] for x in same)==1})
    names=['independent-'+str(i) for i in range(4)]
    shas={name:get_file(name)['sha'] for name in names}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        independent=list(pool.map(lambda name:put_file(name,{'revision':uuid.uuid4().hex,'value':'changed-'+name},shas[name]),names))
    report['tests'].append({'name':'Four writers update different files on the same ref','requests':independent,'note':'Any conflict here requires an explicit retry in the deployed v0.27 editor; it does not retry blindly.'})
    _,current=request('GET',getref);old_head=current['object']['sha'];_,old_commit=request('GET','/git/commits/'+old_head)
    _,candidate=request('POST','/git/commits',{'message':'Unpublished stale candidate for CAS check','tree':old_commit['tree']['sha'],'parents':[old_head]})
    item=get_file('shared');advance=put_file('shared',{'revision':uuid.uuid4().hex,'value':'intervening change'},item['sha'])
    assert advance['status'] in [200,201],advance
    status,_=request('PATCH',refpath,{'sha':candidate['sha'],'force':False},True)
    after=json.loads(base64.b64decode(get_file('shared')['content']).decode())
    report['tests'].append({'name':'Stale whole-tree release after an intervening commit','status':status,'protected':status in [409,422] and after['value']=='intervening change'})
    _,main_after=request('GET','/git/ref/heads/main');report['mainAfter']=main_after['object']['sha'];report['mainUnchanged']=report['mainBefore']==report['mainAfter'];report['status']='completed'
except Exception as error:
    report['status']='incomplete';report['error']=str(error)
finally:
    if created:
        try:report['cleanup']={'deleted':request('DELETE',refpath)[0]==204}
        except Exception as error:report['cleanup']={'deleted':False,'error':str(error)}
    (out/'real-github-api.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:report.get(key) for key in ['status','mainWrites','mainUnchanged','cleanup','error']}))
