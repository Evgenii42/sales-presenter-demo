"""Prospective held-out acceptance under both review procedures, kept separate."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib,json,statistics
from n8n_editorial import read,save
from editorial_model import call
from research_v4 import ROOT,MODELS
from review_gemini_increment import RUBRIC
from audit_judging_v4 import PROMPT

F=ROOT/'validation';BS=read(ROOT/'validation-briefs.json')['briefs']
EVIDENCE=PROMPT[:PROMPT.index('Оцени каждый документ независимо.')]+'''
Оцени каждый вариант по брифу независимо от соседа. После оценивания укажи предпочтение или равенство.
Верни JSON {"reviews":[{"id":"...","variants":[{"label":"A","evidence":[{"criterion":"русский язык","quote":"...","observation":"...","defect":"точный недостаток или нет"}],"scores":[0,0,0,0,0,0],"hard_fail":false,"ready_without_rewrite":true,"reason":"краткое основание"}],"preferred":"A или B или tie","why":"сравнение"}]}.
Для каждого варианта шесть коротких evidence в порядке критериев, затем шесть целочисленных scores. Все ID и буквы обязательны.
'''

def run(name,protocol,rep):
    dest=F/f'reviews/{protocol}-{name}-{rep}.json'
    if dest.exists():return
    sets={m:{a['id']:a for a in read(F/f'{m}.json')['answers']} for m in ['baseline','candidate']};tasks=[];mapping=[]
    order=sorted(BS,key=lambda b:hashlib.sha256(f'{b["id"]}:{rep}:validation-v4'.encode()).hexdigest())
    for b in order:
        variants=[{'arm':m,'copy':sets[m][b['id']],'key':hashlib.sha256(f'{m}:{b["id"]}:{rep}:validation-v4'.encode()).hexdigest()} for m in sets]
        variants.sort(key=lambda x:x['key'])
        for i,x in enumerate(variants):x['label']=chr(65+i)
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':x['label'],'copy':x['copy']} for x in variants]})
        mapping.extend({'brief_id':b['id'],'label':x['label'],'arm':x['arm']} for x in variants)
    prompt=(RUBRIC if protocol=='legacy' else EVIDENCE)+'\n'+json.dumps(tasks,ensure_ascii=False)
    stem=F/f'reviews/raw/{protocol}-{name}-{rep}'
    rejected=[]
    if stem.with_suffix('.json').exists():
        old=read(stem.with_suffix('.json'))
        if old.get('tool_event_count') or not old.get('response_completed') or old.get('parsed') is None:
            rejected.append({'file':stem.with_suffix('.json').name,'reason':'tool attempt or incomplete response; not rejected because of its score'})
            stem=stem.with_name(stem.name+'-retry1')
    r=call(prompt,stem,MODELS[name],timeout=600)
    rows=r['parsed']['reviews'];assert {x['id'] for x in rows}=={b['id'] for b in BS}
    for row in rows:
        assert {x['label'] for x in row['variants']}=={'A','B'}
        for v in row['variants']:
            assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
            if protocol=='evidence':assert len(v['evidence'])==6
    save(dest,{'reviewer':name,'model':MODELS[name],'protocol':protocol,'rep':rep,'mapping':mapping,'reviews':rows,'target_score_disclosed':False,'rejected_attempts':rejected})
    print('validation',protocol,name,rep,'OK',flush=True)

def summary():
    rows=[];groups=[]
    for p in (F/'reviews').glob('*.json'):
        d=read(p);mp={(x['brief_id'],x['label']):x['arm'] for x in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:rows.append({**v,'reviewer':d['reviewer'],'model':d['model'],'protocol':d['protocol'],'rep':d['rep'],'brief_id':b['id'],'arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    for protocol in ['legacy','evidence']:
        for reviewer in MODELS:
            for arm in ['baseline','candidate']:
                s=[r for r in rows if r['protocol']==protocol and r['reviewer']==reviewer and r['arm']==arm]
                if not s:continue
                byrep=[]
                for rep in sorted({x['rep'] for x in s}):
                    sub=[x for x in s if x['rep']==rep];byrep.append({'rep':rep,'rated':len(sub),'mean':round(statistics.mean(x['total'] for x in sub),2),'critical_flags':sum(x['hard_fail'] for x in sub)})
                groups.append({'protocol':protocol,'arm':arm,'reviewer':reviewer,'model':MODELS[reviewer],'rated':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'minimum':min(x['total'] for x in s),'critical_flags':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s),'preferred':sum(x['preferred'] for x in s),'by_rep':byrep,'acceptance_reviewer':reviewer in ['deepseek','glm']})
    formal={m:read(F/f'{m}.json')['formal_checks'] for m in ['baseline','candidate']}
    gates={}
    for protocol in ['legacy','evidence']:
        pair=[g for g in groups if g['protocol']==protocol and g['arm']=='candidate' and g['acceptance_reviewer']]
        expected=6 if protocol=='legacy' else 12
        gates[protocol]=len(pair)==2 and all(g['rated']==expected and g['mean']>=90 and g['critical_flags']==0 for g in pair) and all(x['passed'] for x in formal['candidate'])
    save(F/'summary.json',{'groups':groups,'rows':rows,'formal_checks':formal,'gates':gates,'evidence_repetitions_are_reviews_not_independent_generation_samples':True,'human_approved':False})
    for g in groups:print(g['protocol'],g['arm'],g['reviewer'],g['mean'],g['critical_flags'],g['by_rep'],flush=True)
    print('GATES',gates,flush=True)

if __name__=='__main__':
    jobs=[(k,'legacy',1) for k in MODELS]+[(k,'evidence',rep) for k in ['deepseek','glm'] for rep in [1,2]]+[('kimi','evidence',1)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for f in as_completed([pool.submit(run,*j) for j in jobs]):f.result()
    summary()
