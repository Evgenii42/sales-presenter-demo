"""Reusable client-only blind comparison/review. Dry-run prepares queued reviews.

No auto-release, no wish for a target grade inside the judge prompt.
"""
import argparse,hashlib,json
from pathlib import Path
from universal_flow import RUBRIC,public_contract
from universal_runner import validate_brief,client_package
from n8n_editorial import read,save,generate

def main():
    p=argparse.ArgumentParser();p.add_argument('--brief',required=True);p.add_argument('--draft',required=True)
    p.add_argument('--baseline');p.add_argument('--out',required=True);p.add_argument('--allow-fixture',action='store_true')
    p.add_argument('--provider',choices=['google','opencode'],default='opencode');p.add_argument('--model')
    p.add_argument('--dry-run',action='store_true');a=p.parse_args()
    c=validate_brief(read(a.brief),a.allow_fixture);d=read(a.draft)
    current=d.get('client',d)
    arms={'candidate':client_package(current)}
    if a.baseline:
        b=read(a.baseline);arms['baseline']=client_package(b.get('client',b))
    assert all(v['id']==c['id'] for v in arms.values())
    order=sorted(arms,key=lambda n:hashlib.sha256((c['id']+n+'generic-blind-v1').encode()).hexdigest())
    mapping={chr(65+i):n for i,n in enumerate(order)}
    task={'id':c['id'],'brief':public_contract(c),
      'variants':[{'label':label,'copy':arms[arm]} for label,arm in mapping.items()]}
    prompt=RUBRIC+'\n'+json.dumps([task],ensure_ascii=False)
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    ph=hashlib.sha256(prompt.encode()).hexdigest()
    if (out/'manifest.json').exists():
        old=read(out/'manifest.json')
        if old['prompt_sha256']!=ph or old['provider']!=a.provider or old['model']!=a.model:
            raise ValueError('Review directory already belongs to another configuration')
    (out/'public-review.prompt.txt').write_text(prompt,encoding='utf8')
    save(out/'manifest.json',{'mapping':mapping,'prompt_sha256':ph,'provider':a.provider,'model':a.model,
      'status':'queued' if a.dry_run else 'requested','input_format':'client-only; manager_cue excluded in code',
      'acceptance':'Human/independent-family qualification and factual checks remain separate; no automatic publication'})
    if a.dry_run:print('Blind review prompt prepared; no external call');return
    if a.provider=='google':r=generate(prompt,out/'raw/review')
    else:
        if not a.model:raise ValueError('--model required for opencode')
        from editorial_model import call
        r=call(prompt,out/'raw/review',a.model)
    reviews=r['parsed']['reviews'];assert len(reviews)==1 and reviews[0]['id']==c['id']
    row=reviews[0];assert len(row['variants'])==len(arms) and {x['label'] for x in row['variants']}==set(mapping)
    for v in row['variants']:
        assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
        assert type(v['hard_fail'])==bool and type(v['ready_without_rewrite'])==bool
    save(out/'review.json',{'review':row,'mapping':mapping,'model':r['model'],'release_acceptance':False})
    print('Review saved separately from factual and publication approval')

if __name__=='__main__':main()
