"""Manual, isolated Gemini experiment through the existing n8n MCP connection.

The connection is read in place; no credentials are copied into the project.
Never modifies any previous experiment or production workflow.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, time, urllib.request, urllib.error

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB / 'iterations/v3'
connection=None
SESSION=None

def post(message):
    global SESSION,connection
    if connection is None:
        private_config=Path(os.environ.get('SAMOLET_N8N_MCP_CONFIG',r'C:\Emtalk\n8n_t.txt'))
        private_text=private_config.read_text(encoding='utf-8-sig')
        private_object,_=json.JSONDecoder().raw_decode(private_text[private_text.index('{'):])
        connection=private_object['mcpServers']['n8n-mcp']
    headers={**connection.get('headers',{}),'Accept':'application/json, text/event-stream','Content-Type':'application/json'}
    if SESSION:headers['mcp-session-id']=SESSION
    while True:
        request=urllib.request.Request(connection['url'],data=json.dumps(message).encode(),headers=headers,method='POST')
        try:
            with urllib.request.urlopen(request,timeout=55) as response:
                SESSION=response.headers.get('mcp-session-id') or SESSION
                body=response.read().decode()
                if 'text/event-stream' in response.headers.get('content-type',''):
                    packets=[json.loads(x[5:].strip()) for x in body.splitlines() if x.startswith('data:')]
                    return next((x for x in reversed(packets) if 'result' in x or 'error' in x),{})
                return json.loads(body) if body.strip() else {}
        except urllib.error.HTTPError as error:
            if error.code!=429:raise RuntimeError(f'n8n MCP HTTP {error.code}') from None
            delay=int(error.headers.get('Retry-After','60'))+2
            print('n8n MCP rate limit; honoring Retry-After:',delay,'seconds',flush=True)
            while delay>0:
                interval=min(30,delay);time.sleep(interval);delay-=interval

def mcp_call(method,params):
    if SESSION is None:
        initialized=post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'samolet-editorial-rag-v3','version':'0.3'}}})
        if initialized.get('error'):raise RuntimeError('n8n initialization rejected')
        post({'jsonrpc':'2.0','method':'notifications/initialized'})
    return post({'jsonrpc':'2.0','id':2,'method':method,'params':params})

def read(p): return json.loads(Path(p).read_text(encoding='utf8'))
def save(p, v):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding='utf8')

def tool(name, args, destination):
    response = mcp_call('tools/call', {'name': name, 'arguments': args})
    save(destination, response)
    result = response.get('result', {})
    if response.get('error') or result.get('isError'):
        raise RuntimeError(f'n8n {name} failed; details saved locally')
    result = result.get('structuredContent') or json.loads(result['content'][0]['text'])
    if result.get('error'): raise RuntimeError(f'n8n {name} returned an error; details saved locally')
    return result

def prepare():
    folder = ROOT / 'n8n'
    state = folder / 'created.json'
    if state.exists(): return read(state)['workflowId']
    code = """import {languageModel,newCredential,node,trigger,workflow} from '@n8n/workflow-sdk';
const start=trigger({type:'n8n-nodes-base.manualTrigger',version:1,config:{name:'Manual editorial test'}});
const model=languageModel({type:'@n8n/n8n-nodes-langchain.lmChatGoogleGemini',version:1.1,
config:{name:'Gemini 3.8 Flash',parameters:{modelName:'models/gemini-3.8-flash',options:{maxOutputTokens:12000}},
credentials:{googlePalmApi:newCredential('Google Gemini(PaLM) Api account 2')}}});
const write=node({type:'@n8n/n8n-nodes-langchain.chainLlm',version:1.9,
config:{name:'Editorial batch',parameters:{promptType:'define',text:'Ответь одним словом: готово'},subnodes:{model}}});
export default workflow('samolet-editorial-rag-v3','Самолет | редакторская лаборатория v3 | ручной тест').add(start).to(write);
"""
    (folder/'workflow.ts').write_text(code, encoding='utf8')
    valid = tool('validate_workflow', {'code':code}, folder/'validation.json')
    if not valid.get('valid'): raise RuntimeError('Workflow did not pass validation')
    created = tool('create_workflow_from_code', {'code':code, 'description':'Изолированный ручной тест русских текстов: Gemini с образцами и без. Обезличенные брифы. Без публикации и расписаний.'}, folder/'create-response.json')
    wid = created['workflowId']
    # Explicitly select the previously working account, rather than trusting auto-assignment.
    old = tool('list_credentials',{'query':'Google Gemini(PaLM) Api account 2'},folder/'credential-metadata.json')
    credential = next(x for x in old['data'] if x['name']=='Google Gemini(PaLM) Api account 2')
    tool('update_workflow', {'workflowId':wid,'operations':[{'type':'setNodeCredential','nodeName':'Gemini 3.8 Flash','credentialKey':'googlePalmApi','credentialId':credential['id'],'credentialName':credential['name']}]}, folder/'account2-response.json')
    details = tool('get_workflow_details', {'workflowId':wid}, folder/'details.json')
    assert not details['workflow']['active']
    save(state, created)
    print('Created manual workflow', wid, created.get('targetProject',{}), flush=True)
    return wid

def parse(text):
    import re
    try:return json.loads(text)
    except ValueError:
        match=re.fullmatch(r'```(?:json)?\s*(.*?)\s*```',text.strip(),re.S)
        if match:return json.loads(match.group(1))
        raise

def generate(prompt, stem, timeout=900):
    stem = Path(stem); destination=stem.with_suffix('.json')
    digest = hashlib.sha256(prompt.encode()).hexdigest()
    if destination.exists():
        old=read(destination)
        if old['prompt_sha256']!=digest: raise ValueError('Cached prompt mismatch')
        if old.get('parsed') is not None: return old
        raise ValueError('Failed attempt retained; choose a new explicit attempt name')
    stem.parent.mkdir(parents=True,exist_ok=True)
    stem.with_suffix('.prompt.txt').write_text(prompt,encoding='utf8')
    wid=prepare();started=time.monotonic()
    if stem.with_suffix('.launch.json').exists():
        prior=read(stem.with_suffix('.launch.json'))['result']
        launched=prior.get('structuredContent') or json.loads(prior['content'][0]['text'])
    else:
        tool('update_workflow',{'workflowId':wid,'operations':[{'type':'setNodeParameter','nodeName':'Editorial batch','path':'/text','value':prompt}]},stem.with_suffix('.update.json'))
        # Required schema/description check before every manual execution.
        details=tool('get_workflow_details',{'workflowId':wid},stem.with_suffix('.workflow.json'))
        assert not details['workflow']['active']
        launched=tool('execute_workflow',{'workflowId':wid,'executionMode':'manual'},stem.with_suffix('.launch.json'))
        time.sleep(20)
    execution=launched['executionId']
    while time.monotonic()-started<timeout:
        result=tool('get_execution',{'workflowId':wid,'executionId':execution,'includeData':True,'nodeNames':['Editorial batch']},stem.with_suffix('.execution.json'))
        status=(result.get('execution') or {}).get('status')
        if status in ['success','error','crashed','canceled']: break
        time.sleep(15)
    else: raise TimeoutError('n8n execution still running; execution ID saved')
    data=result.get('data',{});texts=[]
    def walk(v):
        if isinstance(v,dict):
            if isinstance(v.get('json'),dict) and isinstance(v['json'].get('text'),str): texts.append(v['json']['text'])
            for k,x in v.items():
                if k!='workflowData': walk(x)
        elif isinstance(v,list):
            for x in v:walk(x)
    walk(data)
    text=next(iter(dict.fromkeys(texts)),'')
    record={'model':'models/gemini-3.8-flash','transport':'n8n Google account 2','workflow_id':wid,'execution_id':execution,
            'created_at':datetime.now(timezone.utc).isoformat(),'seconds':round(time.monotonic()-started,2),
            'status':status,'prompt_sha256':digest,'text':text,'parsed':None,'generation_settings':{'maxOutputTokens':12000,'temperature':'provider default; not controlled'}}
    if text:
        try:record['parsed']=parse(text)
        except ValueError:pass
    save(destination,record)
    if status!='success' or record['parsed'] is None: raise RuntimeError('n8n generation failed or returned unstructured output: '+stem.name)
    return record

if __name__=='__main__':
    print(generate('Верни только JSON {"ready":true}.',ROOT/'n8n/smoke')['parsed'])
