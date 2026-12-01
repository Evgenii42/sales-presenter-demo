"""Matched local T-lite test of the V15 bundle on four exposed W cases."""
import json,hashlib
from grammar_experiment import ROOT,freeze,prompt,atomic_render
from universal_flow import render_answer,inspect_answer,RUBRIC,public_contract
from universal_local import schema as base_schema
from universal_runner import client_package
from local_v9 import server,call
from research_v4 import WRITER_SYSTEM
from n8n_editorial import LAB,read,save,generate

IDS=['W01','W03','W05','W08']
def write():
    _,fresh=freeze();cs=[c for c in fresh if c['id'] in IDS];folder=ROOT/'portability-tlite-corrected'
    save(folder/'protocol.json',{'ids':IDS,'reason':'One per channel, all three domains. W already exposed to Google; portability development, not fresh validation.',
      'arms':['full_phrase','atomic_example'],'held_equal':'Same T-lite Q6_K, one case, same schema, temp0.6, presence1, seed11, max1700, native API',
      'intervention':'Fact representation + instruction + one style example bundle. No isolated causal claim.',
      'rule':'All outputs retained, no score-driven regeneration, local reviewer remains excluded'})
    with server(LAB/'iterations/v11/local-runtime.json',folder):
        for arm in ['full_phrase','atomic_example']:
            out=[];checks=[];ledger=[]
            for c in cs:
                sc=base_schema(c)
                # Atomic tokens use underscores; permit them in both arms.
                sc=json.loads(json.dumps(sc).replace('{}-','{}_-'))
                def patterns(v):
                    if isinstance(v,dict):
                        if 'pattern' in v:yield v['pattern']
                        for x in v.values():yield from patterns(x)
                    elif isinstance(v,list):
                        for x in v:yield from patterns(x)
                assert all('_' in p for p in patterns(sc)), 'Atomic token grammar must permit underscores in both arms'
                r=call(prompt(arm,[c]),folder/f'raw/{arm}-{c["id"]}',system=WRITER_SYSTEM,temperature=0.6,seed=11,max_tokens=1700,
                  schema=sc,model_label='T-lite-it-2.1 Q6_K local',transport='native',presence_penalty=1.0)
                assert len(r['answers'])==1 and r['answers'][0]['id']==c['id'];a=r['answers'][0]
                if arm=='full_phrase':rendered,l=render_answer(a,c,strict=False);check=inspect_answer(a,rendered,c)
                else:rendered,l,check=atomic_render(a,c)
                out.append(rendered);checks.append(check);ledger.extend({'id':c['id'],**x} for x in l)
                print('T-lite',arm,c['id'],check['errors'],flush=True)
            save(folder/f'{arm}.json',{'answers':out,'checks':checks,'ledger':ledger})

def review():
    _,fresh=freeze();cs=[c for c in fresh if c['id'] in IDS];folder=ROOT/'portability-tlite-corrected';tasks=[];mp=[]
    if not(folder/'atomic_example.json').exists():
        print('Corrected schema run not finished; no invalid-schema review will be sent',flush=True);return
    arms=['full_phrase','atomic_example'];sets={arm:{a['id']:a for a in read(folder/f'{arm}.json')['answers']} for arm in arms}
    for c in cs:
        order=sorted(arms,key=lambda a:hashlib.sha256((c['id']+a+'tlite-matched').encode()).hexdigest());vs=[]
        for i,arm in enumerate(order):
            label=chr(65+i);vs.append({'label':label,'copy':client_package(sets[arm][c['id']])});mp.append({'id':c['id'],'label':label,'arm':arm})
        tasks.append({'id':c['id'],'brief':public_contract(c),'variants':vs})
    r=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),folder/'review/raw/google')['parsed']['reviews']
    assert len(r)==len(cs) and {x['id'] for x in r}==set(IDS)
    mapping={(x['id'],x['label']):x['arm'] for x in mp};rows=[]
    for b in r:
        assert len(b['variants'])==2 and {x['label'] for x in b['variants']}=={'A','B'}
        for v in b['variants']:
            assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
            rows.append({**v,'id':b['id'],'arm':mapping[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[]
    for arm in arms:
        rs=[r for r in rows if r['arm']==arm];checks=read(folder/f'{arm}.json')['checks']
        groups.append({'arm':arm,'n':len(rs),'mean':round(sum(r['total'] for r in rs)/len(rs),2),'min':min(r['total'] for r in rs),
          'critical':sum(r['hard_fail'] for r in rs),'preferred':sum(r['preferred'] for r in rs),'formal_pass':sum(c['passed'] for c in checks)})
    save(folder/'review/summary.json',{'groups':groups,'rows':rows,'mapping':mp,'reviewer':'Google, independent family from both T-lite arms, one rater only','acceptance':False})
    print(groups,flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='write':write()
    else:review()
