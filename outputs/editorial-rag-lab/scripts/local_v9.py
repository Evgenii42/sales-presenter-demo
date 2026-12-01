"""Local Russian writer and independent-family critic; no cloud quota needed."""
from pathlib import Path
from contextlib import contextmanager
import hashlib,json,subprocess,time,urllib.request,urllib.error
from n8n_editorial import LAB,read,save,parse
from research_v4 import WRITER_SYSTEM
from editorial_model import SYSTEM
from review_gemini_increment import RUBRIC
from voice_v7 import DIRECT
from minimal_v6 import check

ROOT=LAB/'iterations/v9';URL='http://127.0.0.1:8788'

@contextmanager
def server(runtime_config=None,state_root=None):
    work=Path(state_root) if state_root else ROOT
    cfg=read(runtime_config or ROOT/'local-runtime.json');exe=next(Path(cfg['runtime_directory']).rglob('llama-server.exe'))
    logs=work/'logs';logs.mkdir(parents=True,exist_ok=True)
    with (logs/'stdout.txt').open('w',encoding='utf8') as out,(logs/'stderr.txt').open('w',encoding='utf8') as err:
        args=[str(exe),'-m',cfg['model_file'],'--host','127.0.0.1','--port','8788','--ctx-size','16384','--parallel','1','--n-gpu-layers','999','--flash-attn','on','--cache-type-k','q8_0','--cache-type-v','q8_0','--jinja']
        proc=subprocess.Popen(args,stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        save(work/'server-state.json',{'pid':proc.pid,'executable':str(exe),'args':args,'lifetime':'Only inside experiment; terminate in finally'})
        try:
            for _ in range(120):
                if proc.poll() is not None:raise RuntimeError('Local server exited; inspect saved stderr')
                try:
                    with urllib.request.urlopen(URL+'/health',timeout=2) as r:
                        if r.status==200:break
                except Exception:pass
                time.sleep(2)
            else:raise TimeoutError('Local model startup timed out')
            yield
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            save(work/'server-state.json',{'pid':proc.pid,'executable':str(exe),'stopped':True,'exit_code':proc.returncode})

def call(prompt,stem,system=SYSTEM,temperature=0,seed=29,max_tokens=7000,schema=None,model_label='GigaChat3.1-10B-A1.8B Q6_K local',transport='chat',presence_penalty=None):
    stem=Path(stem);dest=stem.with_suffix('.json');digest=hashlib.sha256(prompt.encode()).hexdigest()
    response_format={'type':'json_schema','json_schema':{'name':'editorial','strict':True,'schema':schema}} if schema else {'type':'json_object'}
    settings={'temperature':temperature,'seed':seed,'max_tokens':max_tokens,'response_format':response_format}
    if presence_penalty is not None:settings['presence_penalty']=presence_penalty
    if transport!='chat':settings['transport']=transport
    if dest.exists():
        d=read(dest);assert d['prompt_sha256']==digest and d['system']==system and d['settings']==settings and d['model']==model_label
        if d['parsed'] is None:raise ValueError('Failed local response retained; use a new explicit attempt name')
        return d['parsed']
    body={'messages':[{'role':'system','content':system},{'role':'user','content':prompt}],**settings,'stream':False,'tool_choice':'none'}
    stem.parent.mkdir(parents=True,exist_ok=True);stem.with_suffix('.prompt.txt').write_text(prompt,encoding='utf8');start=time.monotonic()
    def post(path,data):
        req=urllib.request.Request(URL+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=600) as response:return json.load(response)
        except urllib.error.HTTPError as e:
            save(stem.with_name(stem.name+'-http-failure').with_suffix('.json'),{'status':e.code,'body':e.read().decode('utf8',errors='replace'),'prompt_sha256':digest,'settings':settings})
            raise
    if transport=='native':
        rendered=post('/apply-template',{'messages':body['messages'],'add_generation_prompt':True})
        native={'prompt':rendered['prompt'],'temperature':temperature,'seed':seed,'n_predict':max_tokens,'stream':False,'json_schema':schema or {'type':'object'}}
        if presence_penalty is not None:native['presence_penalty']=presence_penalty
        raw=post('/completion',native);text=raw.get('content','');usage={'prompt_tokens':raw.get('tokens_evaluated'),'completion_tokens':raw.get('tokens_predicted')}
    else:
        raw=post('/v1/chat/completions',body);text=raw['choices'][0]['message'].get('content','');usage=raw.get('usage')
    save(stem.with_name(stem.name+'-response').with_suffix('.json'),raw)
    try:parsed=parse(text)
    except ValueError:
        save(dest,{'model':model_label,'system':system,'prompt_sha256':digest,'settings':settings,'seconds':round(time.monotonic()-start,3),'usage':usage,'raw':raw,'parsed':None,'failure':'Invalid JSON, not an accepted response'})
        raise
    save(dest,{'model':model_label,'system':system,'prompt_sha256':digest,'settings':settings,'seconds':round(time.monotonic()-start,3),'usage':usage,'raw':raw,'parsed':parsed})
    assert (raw.get('stop_type')!='limit' and not raw.get('stopped_limit',False)) if transport=='native' else raw['choices'][0]['finish_reason']=='stop','Truncated generation; not an accepted response'
    return parsed

def main():
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs']
    with server():
        print('Local smoke',call('Верни только JSON {"ready":true}.',ROOT/'raw/smoke',max_tokens=80),flush=True)
        dest=ROOT/'development/writer.json'
        if not dest.exists():
            a=call(DIRECT+'\nЗадания:\n'+json.dumps([{'id':b['id'],'brief':b['brief']} for b in bs],ensure_ascii=False),ROOT/'development/raw/writer',system=WRITER_SYSTEM,temperature=0.7,seed=11)['answers']
            normalizations=[]
            for x in a:
                for k in ['title','text','manager_cue']:
                    if 'ё' in x[k].lower():normalizations.append({'id':x['id'],'field':k,'operation':'yo to e only'})
                    x[k]=x[k].replace('ё','е').replace('Ё','Е')
                x['captions']=[s.replace('ё','е').replace('Ё','Е') for s in x['captions']]
            checks=check(a,bs)
            save(dest,{'generator':'GigaChat3.1-10B-A1.8B Q6_K local','pipeline':'Same DIRECT prompt as Kimi V7; no RAG','answers':a,'formal_checks':checks,'normalizations':normalizations})
            print('Local writer formal',sum(c['passed'] for c in checks),'/6',flush=True)
        # Judge only Moonshot copies. Never call self-review independent.
        dest=ROOT/'kimi-review/summary.json'
        if not dest.exists():
            arms={n:{a['id']:a for a in read(LAB/f'iterations/v7/validation/{n}.json')['answers']} for n in ['baseline','candidate']}
            tasks=[];mapping=[]
            for b in bs:
                variants=sorted([{'arm':n,'copy':a[b['id']],'key':hashlib.sha256(f'{b["id"]}:{n}:giga-critic'.encode()).hexdigest()} for n,a in arms.items()],key=lambda x:x['key'])
                for i,v in enumerate(variants):v['label']=chr(65+i);mapping.append({'brief_id':b['id'],'label':v['label'],'arm':v['arm']})
                tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['copy']} for v in variants]})
            reviews=[]
            for i in range(0,6,2):reviews.extend(call(RUBRIC+'\n'+json.dumps(tasks[i:i+2],ensure_ascii=False),ROOT/f'kimi-review/raw/batch-{i//2}')['reviews'])
            assert {r['id'] for r in reviews}=={b['id'] for b in bs}
            mp={(r['brief_id'],r['label']):r['arm'] for r in mapping};rows=[]
            for b in reviews:
                assert {v['label'] for v in b['variants']}=={'A','B'}
                for v in b['variants']:
                    assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
                    rows.append({**v,'brief_id':b['id'],'reviewer':'gigachat_local','model':'GigaChat3.1-10B-A1.8B Q6_K','arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
            groups=[]
            for arm in arms:
                a=[r for r in rows if r['arm']==arm];groups.append({'arm':arm,'reviewer':'gigachat_local','model':'GigaChat3.1-10B-A1.8B Q6_K','rated':len(a),'mean':round(sum(r['total'] for r in a)/len(a),2),'minimum':min(r['total'] for r in a),'critical_flags':sum(r['hard_fail'] for r in a),'preferred':sum(r['preferred'] for r in a)})
            save(dest,{'purpose':'Supplementary local Russian critic of Moonshot texts; original DeepSeek/GLM gate unchanged','groups':groups,'rows':rows,'mapping':mapping});print(groups,flush=True)

if __name__=='__main__':main()
