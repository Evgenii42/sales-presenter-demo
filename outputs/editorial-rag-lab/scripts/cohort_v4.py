"""Reusable blind cohort runner; one rubric, immutable raw prompts per cohort."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import copy,hashlib,json,statistics
from n8n_editorial import read,save
from editorial_model import call
from research_v4 import ROOT,MODELS,cases
from review_gemini_increment import RUBRIC

def evaluate(folder,briefs,sets,reviewers=MODELS,batch_size=2,workers=2):
    arms=list(sets);byid={m:{a['id']:a for a in s} for m,s in sets.items()}
    def run(name,model,batch):
        dest=folder/f'{name}-{batch}.json'
        if dest.exists():return
        tasks=[];mapping=[]
        for b in briefs[batch*batch_size:(batch+1)*batch_size]:
            vs=[{'arm':m,'answer':byid[m][b['id']],'key':hashlib.sha256(f'{folder.name}:{b["id"]}:{m}:v4-fixed'.encode()).hexdigest()} for m in arms]
            vs.sort(key=lambda x:x['key'])
            for i,v in enumerate(vs):v['label']=chr(65+i)
            tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['answer']} for v in vs]})
            mapping.extend({'brief_id':b['id'],'label':v['label'],'arm':v['arm']} for v in vs)
        prompt=RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False);stem=folder/f'raw/{name}-{batch}';rejected=[]
        try:r=call(prompt,stem,model,timeout=540)
        except (RuntimeError,ValueError):
            # Retry transport, invalid JSON or forbidden tool use once. Never
            # retry a completed usable review because of its grades.
            failed=read(stem.with_suffix('.json'))
            assert failed['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest() and failed['model']==model
            assert not failed.get('response_completed') or failed.get('parsed') is None or failed.get('tool_event_count',0)>0
            events=[]
            for line in stem.with_suffix('.jsonl').read_text(encoding='utf8').splitlines():
                try:events.append(json.loads(line))
                except ValueError:pass
            if any(e.get('type')=='error' and e.get('error',{}).get('status')==402 for e in events):
                raise RuntimeError('Provider credit limit; no automatic retry or paid-account change')
            rejected.append({'raw':str(stem.with_suffix('.json')),'reason':'Incomplete response, invalid JSON or tool use; no score-based retry'})
            r=call(prompt,stem.with_name(stem.name+'-retry1'),model,timeout=540)
        rows=copy.deepcopy(r['parsed']['reviews']);expected={b['id'] for b in tasks};repairs=[]
        if {x['id'] for x in rows}!=expected:
            unknown=[x for x in rows if x['id'] not in expected];missing=expected-{x['id'] for x in rows}
            if len(unknown)==1 and len(missing)==1 and len(rows)==len(expected):
                old_id=unknown[0]['id'];new_id=next(iter(missing))
                one_deletion=(len(old_id)==len(new_id)+1 and any(old_id[:i]+old_id[i+1:]==new_id for i in range(len(old_id))))
                one_insertion=(len(new_id)==len(old_id)+1 and any(new_id[:i]+new_id[i+1:]==old_id for i in range(len(new_id))))
                one_substitution=len(old_id)==len(new_id) and sum(a!=b for a,b in zip(old_id,new_id))==1
                assert one_deletion or one_insertion or one_substitution,'Ambiguous case identifier; no automatic score repair'
                unknown[0]['id']=new_id;repairs.append({'before':old_id,'after':new_id,'reason':'Only unknown and missing case; single-character edit; scores unchanged; raw response retained'})
            assert {x['id'] for x in rows}==expected
        for row in rows:
            assert {v['label'] for v in row['variants']}=={chr(65+i) for i in range(len(arms))}
            for v in row['variants']:assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
        save(dest,{'reviewer':name,'model':model,'mapping':mapping,'reviews':rows,'case_id_repairs':repairs,'rejected_attempts':rejected});print(folder.name,name,batch,'OK',flush=True)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for f in as_completed([pool.submit(run,k,m,b) for k,m in reviewers.items() for b in range((len(briefs)+batch_size-1)//batch_size)]):f.result()
    rows=[];groups=[]
    for name,model in reviewers.items():
        for batch in range((len(briefs)+batch_size-1)//batch_size):
            d=read(folder/f'{name}-{batch}.json');mp={(x['brief_id'],x['label']):x['arm'] for x in d['mapping']}
            for b in d['reviews']:
                for v in b['variants']:rows.append({**v,'reviewer':name,'model':model,'brief_id':b['id'],'arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
        for arm in arms:
            s=[x for x in rows if x['reviewer']==name and x['arm']==arm]
            groups.append({'arm':arm,'reviewer':name,'model':model,'rated':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'minimum':min(x['total'] for x in s),'critical_flags':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s),'preferred':sum(x['preferred'] for x in s)})
    save(folder/'summary.json',{'groups':groups,'rows':rows})
    for g in groups:print(g['arm'],g['reviewer'],g['mean'],g['critical_flags'],flush=True)
    return groups

if __name__=='__main__':
    arms=['kimi_writer','kimi_no_rag','kimi_polished','reflect_r1_gemini','reflect_r2_gemini','reflect_r1_kimi','reflect_r2_kimi']
    sets={m:read(ROOT/f'development/{m}.json')['answers'] for m in arms}
    evaluate(ROOT/'development/wave3',cases(),sets)
