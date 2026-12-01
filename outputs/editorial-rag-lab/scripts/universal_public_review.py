"""Measurement diagnostic: identical copy, manager-only field excluded by code.

Not a new writing result and not a chance to pick the higher score.
"""
import hashlib,json
from universal_flow import ROOT,freeze,public_contract,RUBRIC
from universal_runner import client_package
from n8n_editorial import read,save,generate

def main():
    cs=freeze();arms=['legacy_adapter','publication_contract']
    sets={arm:{a['id']:a for a in read(ROOT/f'writing/{arm}.json')['answers']} for arm in arms}
    protocol={'intervention':'Remove manager_cue from judged copies; keep original text, original rubric, original cases and label/order mapping.',
       'reason':'Original judge imposed a direct-speech requirement absent from brief and treated closed manager notes as public leakage.',
       'interpretation':'Measurement correction diagnostic, not a new author method or quality gain. No independent acceptance.',
       'rubric_sha256':hashlib.sha256(RUBRIC.encode()).hexdigest(),
       'selected':'All 12 original cases, no favorable subset or score-driven rewrite'}
    save(ROOT/'review-public-only/protocol.json',protocol)
    rows=[]
    for batch in range(3):
        old=read(ROOT/f'review/google-{batch}.json');mapping=old['mapping']
        tasks=[]
        for c in cs[batch*4:(batch+1)*4]:
            entries=sorted([m for m in mapping if m['id']==c['id']],key=lambda m:m['label'])
            tasks.append({'id':c['id'],'brief':public_contract(c),'variants':[{'label':m['label'],'copy':client_package(sets[m['arm']][c['id']])} for m in entries]})
        r=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'review-public-only/raw/google-{batch}')['parsed']['reviews']
        assert len(r)==len(tasks) and {x['id'] for x in r}=={x['id'] for x in tasks}
        mp={(m['id'],m['label']):m['arm'] for m in mapping}
        for b in r:
            assert len(b['variants'])==2 and {x['label'] for x in b['variants']}=={'A','B'}
            for v in b['variants']:
                assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
                assert type(v['hard_fail'])==bool and type(v['ready_without_rewrite'])==bool
                rows.append({**v,'id':b['id'],'arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
        save(ROOT/f'review-public-only/batch-{batch}.json',{'mapping':mapping,'reviews':r})
        print('Public-only diagnostic',batch,'saved',flush=True)
    groups=[]
    for arm in arms:
        s=[x for x in rows if x['arm']==arm]
        groups.append({'arm':arm,'n':len(s),'mean':round(sum(x['total'] for x in s)/len(s),2),'min':min(x['total'] for x in s),'critical':sum(x['hard_fail'] for x in s),'preferred':sum(x['preferred'] for x in s)})
    save(ROOT/'review-public-only/summary.json',{'groups':groups,'rows':rows,'protocol':protocol,'target_achieved':False})
    print(groups,flush=True)

if __name__=='__main__':main()
