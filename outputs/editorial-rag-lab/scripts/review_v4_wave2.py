from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib,json,statistics
from n8n_editorial import read,save
from editorial_model import call
from research_v4 import ROOT,MODELS,cases,validate
from review_gemini_increment import RUBRIC

ARMS=['kimi_writer','glm_full_writer','spoken_atomic','patch_based']
REVIEWERS={**MODELS,'glm_full':'togetherai/zai-org/GLM-5.3'}

def run(name,model):
    dest=ROOT/f'development/wave2/{name}.json'
    if dest.exists():return
    sets={m:{a['id']:a for a in read(ROOT/f'development/{m}.json')['answers']} for m in ARMS}
    tasks=[];mapping=[]
    for b in cases():
        vs=[{'arm':m,'answer':sets[m][b['id']],'key':hashlib.sha256(f'{m}:{b["id"]}:wave2'.encode()).hexdigest()} for m in ARMS]
        vs.sort(key=lambda x:x['key'])
        for i,x in enumerate(vs):x['label']=chr(65+i)
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':x['label'],'copy':x['answer']} for x in vs]})
        mapping.extend({'brief_id':b['id'],'label':x['label'],'arm':x['arm']} for x in vs)
    result=call(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'development/wave2/raw/{name}',model,timeout=480)
    rows=result['parsed']['reviews'];assert {x['id'] for x in rows}=={b['id'] for b in cases()}
    for r in rows:
        assert {x['label'] for x in r['variants']}==set('ABCD')
        for v in r['variants']:assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
    save(dest,{'reviewer':name,'model':model,'mapping':mapping,'reviews':rows});print('wave2',name,'OK',flush=True)

def summary():
    rows=[]
    for name,model in REVIEWERS.items():
        d=read(ROOT/f'development/wave2/{name}.json');mp={(x['brief_id'],x['label']):x['arm'] for x in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:rows.append({**v,'reviewer':name,'model':model,'brief_id':b['id'],'arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[]
    for arm in ARMS:
        for reviewer,model in REVIEWERS.items():
            s=[x for x in rows if x['reviewer']==reviewer and x['arm']==arm]
            groups.append({'arm':arm,'reviewer':reviewer,'model':model,'rated':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'minimum':min(x['total'] for x in s),'critical_flags':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s),'preferred':sum(x['preferred'] for x in s)})
    save(ROOT/'development/wave2/summary.json',{'groups':groups,'rows':rows})
    for g in groups:print(g['arm'],g['reviewer'],g['mean'],g['critical_flags'],flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:
        for f in as_completed([pool.submit(run,k,m) for k,m in REVIEWERS.items()]):f.result()
    summary()
