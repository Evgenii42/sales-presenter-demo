"""Fixed-rubric blind evaluation of all V4 arms, including unsuccessful ones."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse,hashlib,json,statistics
from n8n_editorial import read,save,LAB
from editorial_model import call
from research_v4 import ROOT,OLD,MODELS,cases,validate
from review_gemini_increment import RUBRIC

ARMS=['previous_gemini','scene_contract_v3','contrast','selected','kimi_writer','deepseek_writer']
ACCEPTANCE={'previous_gemini':['deepseek','kimi'],'scene_contract_v3':['deepseek','kimi'],'contrast':['deepseek','kimi'],'selected':['deepseek','kimi'],'kimi_writer':['deepseek','glm'],'deepseek_writer':['glm','kimi']}

def data(arm):
    if arm=='previous_gemini':return read(OLD/'fresh/baseline.json')['answers']
    if arm=='scene_contract_v3':return read(OLD/'fresh/candidate.json')['answers']
    return read(ROOT/f'development/{arm}.json')['answers']

def run(reviewer,batch):
    dest=ROOT/f'development/reviews/{reviewer}-{batch}.json'
    if dest.exists():return dest.name+' EXISTS'
    bs=cases()[batch*2:(batch+1)*2];sets={arm:{a['id']:a for a in data(arm)} for arm in ARMS};tasks=[];mapping=[]
    for b in bs:
        vs=[{'mode':m,'answer':sets[m][b['id']],'key':hashlib.sha256(f'{b["id"]}:{m}:v4-blind-fixed'.encode()).hexdigest()} for m in ARMS]
        vs.sort(key=lambda v:v['key'])
        for i,v in enumerate(vs):v['label']=chr(65+i)
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['answer']} for v in vs]})
        mapping.extend({'brief_id':b['id'],'label':v['label'],'arm':v['mode']} for v in vs)
    r=call(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'development/reviews/raw/{reviewer}-{batch}',MODELS[reviewer],timeout=480)
    rows=r['parsed']['reviews'];assert {x['id'] for x in rows}=={b['id'] for b in bs}
    for row in rows:
        assert {v['label'] for v in row['variants']}==set('ABCDEF')
        for v in row['variants']:assert len(v['scores'])==6 and all(type(x)==int and 0<=x<=m for x,m in zip(v['scores'],[25,20,20,15,10,10]))
    save(dest,{'reviewer':reviewer,'model':MODELS[reviewer],'mapping':mapping,'reviews':rows});return dest.name+' OK'

def summary():
    rows=[]
    for p in (ROOT/'development/reviews').glob('*.json'):
        d=read(p);mp={(x['brief_id'],x['label']):x['arm'] for x in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:rows.append({**v,'reviewer':d['reviewer'],'model':d['model'],'brief_id':b['id'],'arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[];selection=[]
    for arm in ARMS:
        generated=data(arm);validate(generated)
        for reviewer in MODELS:
            s=[r for r in rows if r['arm']==arm and r['reviewer']==reviewer]
            if s:groups.append({'arm':arm,'reviewer':reviewer,'model':MODELS[reviewer],'rated':len(s),'mean':round(statistics.mean(r['total'] for r in s),2),'minimum':min(r['total'] for r in s),'critical_flags':sum(r['hard_fail'] for r in s),'ready':sum(r['ready_without_rewrite'] for r in s),'preferred':sum(r['preferred'] for r in s),'acceptance_reviewer':reviewer in ACCEPTANCE[arm]})
        pair=[g for g in groups if g['arm']==arm and g['acceptance_reviewer']]
        if len(pair)==2 and all(g['rated']==4 and g['critical_flags']==0 for g in pair):selection.append({'arm':arm,'worst_acceptance_mean':min(g['mean'] for g in pair),'means':{g['reviewer']:g['mean'] for g in pair}})
    selection.sort(key=lambda x:(-x['worst_acceptance_mean'],x['arm']))
    save(ROOT/'development/summary.json',{'groups':groups,'rows':rows,'selection':selection,'selected_arm':selection[0]['arm'] if selection else None,'heldout_evaluated':False})
    for g in groups:print(g['arm'],g['reviewer'],g['mean'],g['critical_flags'],flush=True)
    print('Selection:',selection,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('op',choices=['review','summary']);p.add_argument('--workers',type=int,default=2);p.add_argument('--reviewers',default='deepseek,glm,kimi');a=p.parse_args()
    if a.op=='summary':summary()
    else:
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            for f in as_completed([pool.submit(run,r,b) for r in a.reviewers.split(',') for b in range(2)]):print(f.result(),flush=True)
