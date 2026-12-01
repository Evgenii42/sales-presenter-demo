from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import argparse,hashlib,json,statistics,os
from n8n_editorial import read,save,LAB,ROOT
from editorial_model import call
from review_gemini_increment import MODELS,RUBRIC,answers

FOLDER=os.environ.get('SAMOLET_CANDIDATE_FOLDER','refined')
assert FOLDER in ['refined','acceptance']
def refined(split):return [a for i in range(2) for a in read(ROOT/f'{FOLDER}/{split}-{i}.json')['answers']]

def run(split,batch,reviewer):
    dest=ROOT/f'{FOLDER}/reviews/{split}-{reviewer}-{batch}.json'
    if dest.exists():return dest.name+' EXISTS'
    bs=read(LAB/'data/briefs.json' if split=='development' else LAB/'iterations/v2/data/validation-briefs.json')['briefs'][batch*3:(batch+1)*3]
    sets={m:{a['id']:a for a in answers(split,m)} for m in ['previous_manual','rag']};sets['refined']={a['id']:a for a in refined(split)}
    tasks=[];mapping=[]
    for b in bs:
        vs=[{'mode':m,'answer':sets[m][b['id']],'key':hashlib.sha256(f'{split}:{b["id"]}:{m}:refined-v3-blind'.encode()).hexdigest()} for m in sets]
        vs.sort(key=lambda x:x['key'])
        for i,v in enumerate(vs):v['label']=chr(65+i)
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['answer']} for v in vs]})
        mapping.extend({'brief_id':b['id'],'label':v['label'],'mode':v['mode']} for v in vs)
    result=call(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'{FOLDER}/reviews/raw/{split}-{reviewer}-{batch}',MODELS[reviewer])
    rows=result['parsed']['reviews'];assert {x['id'] for x in rows}=={x['id'] for x in bs}
    for row in rows:
        assert {x['label'] for x in row['variants']}=={'A','B','C'}
        for v in row['variants']:assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
    save(dest,{'reviewer':MODELS[reviewer],'mapping':mapping,'reviews':rows,'authorship_disclosed_to_reviewer':False})
    return dest.name+' OK'

def summary(split):
    rows=[]
    for p in (ROOT/FOLDER/'reviews').glob(f'{split}-*.json'):
        d=read(p);mapping={(x['brief_id'],x['label']):x['mode'] for x in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:rows.append({**v,'brief_id':b['id'],'mode':mapping[b['id'],v['label']],'reviewer':d['reviewer'],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[]
    for reviewer in sorted({x['reviewer'] for x in rows}):
        for mode in ['previous_manual','rag','refined']:
            s=[x for x in rows if x['mode']==mode and x['reviewer']==reviewer]
            groups.append({'reviewer':reviewer,'mode':mode,'rated':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'minimum':min(x['total'] for x in s),'preferred':sum(x['preferred'] for x in s),'critical_flags':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s)})
    save(ROOT/f'{FOLDER}/{split}-summary.json',{'split':split,'groups':groups,'rows':rows})
    print(split,[(x['reviewer'].split('/')[-1],x['mode'],x['rated'],x['mean'],x['critical_flags']) for x in groups],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['review','summary']);p.add_argument('--split',default='development');p.add_argument('--reviewers',default='glm,deepseek');p.add_argument('--batches',default='0,1,2,3');p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    if a.operation=='summary':summary(a.split)
    else:
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            for f in as_completed([pool.submit(run,a.split,b,r) for r in a.reviewers.split(',') for b in map(int,a.batches.split(','))]):print(f.result(),flush=True)
