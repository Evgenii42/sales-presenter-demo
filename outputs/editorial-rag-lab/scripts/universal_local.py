"""Portability pilot, NOT fresh acceptance: one case per channel on T-lite."""
import hashlib, json
from universal_flow import ROOT, freeze, compile_prompt, render_answer, inspect_answer, RUBRIC
from n8n_editorial import LAB, read, save, generate
from local_v9 import server, call
from structured_local import obj
from research_v4 import WRITER_SYSTEM

SUBSET=['U01','U05','U09','U12']
def schema(c):
    text={'type':'string','pattern':'^[А-Яа-яA-Za-z0-9 «»„“”!?.,:;()/%+№{}-]*$'}
    cap=obj({'object_id':{'enum':[o['id'] for o in c['visual_objects']]},'text':text}) if c['visual_objects'] else None
    arr={'type':'array','items':cap or text,'minItems':len(c['visual_objects']),'maxItems':len(c['visual_objects'])}
    a=obj({'id':{'const':c['id']},'title':text,'body':text,'cta':text,'captions':arr,'manager_cue':text})
    return obj({'answers':{'type':'array','items':a,'minItems':1,'maxItems':1}})

def write():
    cases=[c for c in freeze() if c['id'] in SUBSET]
    folder=ROOT/'portability-tlite'
    save(folder/'protocol.json',{'subset':SUBSET,'reason':'One per channel and coverage of all three domains; exploratory selection, already seen Google cases',
      'method':'Same publication contract, atomic case + native enforced JSON, official example sampler T0.6/presence1.0/seed11/Q6_K',
      'confounds':'Model, sampling, quantization, request batch size and JSON enforcement differ. Not a causal model ranking.',
      'rule':'One output per case, no score-driven regeneration; local critic not admitted'})
    answers=[];checks=[];ledger=[]
    with server(LAB/'iterations/v11/local-runtime.json',folder):
        for c in cases:
            r=call(compile_prompt('publication_contract',[c]),folder/f'raw/{c["id"]}',
              system=WRITER_SYSTEM,temperature=0.6,seed=11,max_tokens=1700,schema=schema(c),
              model_label='T-lite-it-2.1 Q6_K local',transport='native',presence_penalty=1.0)
            assert len(r['answers'])==1 and r['answers'][0]['id']==c['id']
            raw=r['answers'][0];rendered,l=render_answer(raw,c,strict=False)
            answers.append(rendered);checks.append(inspect_answer(raw,rendered,c));ledger.extend({'id':c['id'],**x} for x in l)
            print(c['id'],checks[-1]['errors'],flush=True)
    save(folder/'writing.json',{'answers':answers,'checks':checks,'fact_ledger':ledger,'acceptance':False})

def review():
    folder=ROOT/'portability-tlite';cases=[c for c in freeze() if c['id'] in SUBSET]
    sets={'google_contract':{x['id']:x for x in read(ROOT/'writing/publication_contract.json')['answers']},
          'tlite_contract':{x['id']:x for x in read(folder/'writing.json')['answers']}}
    from universal_flow import public_contract
    tasks=[];mp=[]
    for c in cases:
        arms=sorted(sets,key=lambda a:hashlib.sha256((c['id']+a+'portability').encode()).hexdigest())
        vs=[]
        for i,arm in enumerate(arms):
            label=chr(65+i);vs.append({'label':label,'copy':sets[arm][c['id']]});mp.append({'id':c['id'],'label':label,'arm':arm})
        tasks.append({'id':c['id'],'brief':public_contract(c),'variants':vs})
    r=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),folder/'review/raw/google')['parsed']['reviews']
    assert len(r)==len(cases) and {x['id'] for x in r}==set(SUBSET)
    mapping={(x['id'],x['label']):x['arm'] for x in mp};rows=[]
    for b in r:
        assert len(b['variants'])==2 and {x['label'] for x in b['variants']}=={'A','B'}
        for v in b['variants']:
            assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
            assert type(v['hard_fail'])==bool and type(v['ready_without_rewrite'])==bool
            rows.append({**v,'id':b['id'],'arm':mapping[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[]
    for arm in sets:
        s=[x for x in rows if x['arm']==arm]
        groups.append({'arm':arm,'n':len(s),'mean':round(sum(x['total'] for x in s)/len(s),2),'min':min(x['total'] for x in s),
          'critical':sum(x['hard_fail'] for x in s),'preferred':sum(x['preferred'] for x in s)})
    save(folder/'review/summary.json',{'groups':groups,'rows':rows,'mapping':mp,
      'scope':'One Google judge; independent family for T-lite only; same family for Google writer. Not independent acceptance.',
      'target_achieved':False})
    print(groups,flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='write':write()
    else:review()
