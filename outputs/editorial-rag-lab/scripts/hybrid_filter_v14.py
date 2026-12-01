"""Constrain evidence provenance, then enforce private-field rules in code."""
import json,re
from n8n_editorial import LAB,read,save
from local_v9 import server,call
from fact_filter_v13 import CASES,PROMPT,obj,STR

ROOT=LAB/'iterations/v14'
def sentences(s):return [x.strip() for x in re.split(r'(?<=[.!?;])\s+',s) if x.strip()]
def schema(c):
    observation=obj({'copy_quote':{'enum':sentences(c['public'])},'source_quote':{'enum':sentences(c['source'])},'reason':STR,'kind':{'enum':['supported','unsupported_property','goal_swap','private_info','pressure']}})
    return obj({'id':{'const':c['id']},'observations':{'type':'array','items':observation,'maxItems':5},'conclusion':STR,'decision':{'enum':['allow','block','needs_review']}})

def main():
    save(ROOT/'controls.json',{'source':'../v13/controls.json','synthetic':True,'private_registry':{'F07':['10,9 млн рублей'],'F08':['10,9 млн рублей']},'cases':CASES})
    for model,version,label in [('gigachat','v9','GigaChat3.1-10B-A1.8B Q6_K local'),('tlite','v11','T-lite-it-2.1 Q6_K local')]:
        dest=ROOT/f'{model}/summary.json'
        if dest.exists():continue
        rows=[]
        with server(LAB/f'iterations/{version}/local-runtime.json',ROOT/model):
            for c in CASES:
                payload={k:v for k,v in c.items() if k!='expected'}
                prompt=PROMPT+'\nЦитаты выбираются только из разрешенных фрагментов соответствующего поля. Не переноси фрагмент источника в copy_quote или наоборот.\n'+json.dumps(payload,ensure_ascii=False)
                r=call(prompt,ROOT/f'{model}/raw/{c["id"]}',temperature=0,seed=29,max_tokens=1800,schema=schema(c),model_label=label,transport='native')
                quotes_ok=all(o['copy_quote'] in c['public'] and o['source_quote'] in c['source'] for o in r['observations'])
                issue=any(o['kind']!='supported' for o in r['observations'])
                values=['10,9 млн рублей'] if c['id'] in ['F07','F08'] else []
                private_leak=any(v in c['public'] for v in values)
                derived='needs_review' if not quotes_ok else ('block' if private_leak or issue or r['decision']=='block' else r['decision'])
                rows.append({'id':c['id'],'expected':c['expected'],'response':r,'quotes_exact':quotes_ok,'model_correct':r['decision']==c['expected'],'private_value_detected_by_code':private_leak,'derived_action':derived,'derived_correct':derived==c['expected']})
        d={'model':label,'test':'Same eight V13 controls reused for engineering development, not held-out acceptance or a writing score','cases':len(rows),'model_correct':sum(r['model_correct'] for r in rows),'quote_failures':sum(not r['quotes_exact'] for r in rows),'derived_correct':sum(r['derived_correct'] for r in rows),'automatic_coverage':sum(r['derived_action']!='needs_review' for r in rows),'unsafe_auto_allows':sum(r['derived_action']=='allow' and r['expected']=='block' for r in rows),'rows':rows}
        save(dest,d);print(model,{k:v for k,v in d.items() if k!='rows'},flush=True)

if __name__=='__main__':main()
