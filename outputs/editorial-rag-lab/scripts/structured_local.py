"""One-case local calls with enforced shape and an explicit judge falsification test."""
import argparse,copy,hashlib,json
from pathlib import Path
from n8n_editorial import LAB,read,save
from local_v9 import server,call
from research_v4 import WRITER_SYSTEM
from editorial_model import SYSTEM
from voice_v7 import DIRECT
from world_v10 import WORLD
from minimal_v6 import check
from review_gemini_increment import RUBRIC

def obj(props):return {'type':'object','properties':props,'required':list(props),'additionalProperties':False}
STR={'type':'string','minLength':1}
# llama.cpp converts patterns to raw token grammars. Keep quotes, backslashes
# and control characters out of this writing-only pattern to preserve JSON.
CLEAN={**STR,'pattern':'^[А-Яа-яA-Za-z0-9 «»„“”!?.,:;()/%+№-]+$'}
def writer_schema(b):
    answer=obj({'id':{'const':b['id']},'title':CLEAN,'text':CLEAN,'captions':{'type':'array','items':CLEAN,'minItems':b['caption_count'],'maxItems':b['caption_count']},'manager_cue':CLEAN})
    return obj({'answers':{'type':'array','items':answer,'minItems':1,'maxItems':1}})
def review_schema(b):
    variant=obj({'label':{'enum':['A','B']},'scores':{'type':'array','items':{'type':'integer','minimum':0,'maximum':25},'minItems':6,'maxItems':6},'hard_fail':{'type':'boolean'},'ready_without_rewrite':{'type':'boolean'},'reason':STR,'evidence':obj({'brief_quote':STR,'copy_quote':STR})})
    row=obj({'id':{'const':b['id']},'variants':{'type':'array','items':variant,'minItems':2,'maxItems':2},'preferred':{'enum':['A','B','tie']},'why':STR})
    return obj({'reviews':{'type':'array','items':row,'minItems':1,'maxItems':1}})

def judge_case(b,variants,stem,label):
    prompt=RUBRIC+'\nОдно задание. Не добавляй и не переписывай другие задания. Дополнительное поле evidence для каждого варианта: точная непустая подстрока brief_quote из брифа и copy_quote из оцениваемого варианта, на которых основан комментарий.\n'+json.dumps([{'id':b['id'],'brief':b['brief'],'variants':variants}],ensure_ascii=False)
    parsed=call(prompt,stem,temperature=0,seed=29,max_tokens=3500,schema=review_schema(b),model_label=label,transport='native')
    row=parsed['reviews'][0];errors=[]
    if row['id']!=b['id'] or {v['label'] for v in row['variants']}!={'A','B'}:errors.append('IDs/labels')
    copies={v['label']:v['copy'] for v in variants}
    for v in row['variants']:
        if not all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10])):errors.append('score bounds')
        if v['evidence']['brief_quote'] not in b['brief']:errors.append('brief quote does not match')
        source=copies.get(v['label'],{});flat='\n'.join([source.get('title',''),source.get('text',''),*source.get('captions',[]),source.get('manager_cue','')])
        if v['evidence']['copy_quote'] not in flat:errors.append('copy quote does not match')
    return row,errors

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',default='gigachat');p.add_argument('--arms',default='baseline,world,r1_world');a=p.parse_args()
    root=LAB/f'iterations/{"v9/structured" if a.model=="gigachat" else "v11/structured"}'
    label='GigaChat3.1-10B-A1.8B Q6_K local' if a.model=='gigachat' else 'T-lite-it-2.1 Q6_K local'
    runtime=LAB/f'iterations/{"v9" if a.model=="gigachat" else "v11"}/local-runtime.json'
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs']
    with server(runtime,root):
        for arm in a.arms.split(','):
            dest=root/f'writing/{arm}.json'
            if dest.exists():continue
            answers=[]
            for b in bs:
                extra='\n'+WORLD if arm in ['world','r1_world'] else ''
                if arm=='r1_world':extra='\n'+read(LAB/'iterations/v4/reflection/instructions.json')['hypotheses'][0]['instruction']+extra+'\nКонкретная задача брифа приоритетнее общей схемы.'
                prompt=DIRECT+extra+'\nРовно одно задание:\n'+json.dumps([{'id':b['id'],'brief':b['brief']}],ensure_ascii=False)
                out=call(prompt,root/f'writing/raw/{arm}-{b["id"]}',system=WRITER_SYSTEM,temperature=0.7,seed=11,max_tokens=1500,schema=writer_schema(b),model_label=label,transport='native')
                answers.extend(out['answers'])
            checks=check(answers,bs);save(dest,{'generator':label,'pipeline':'one case + enforced JSON schema','arm':arm,'answers':answers,'formal_checks':checks});print(a.model,arm,'formal',sum(c['passed'] for c in checks),'/6',flush=True)
        # A high grade is unusable if an obvious extra room is not rejected.
        calfile=root/'critic/calibration.json'
        if calfile.exists():cal=read(calfile)
        else:
            b={**bs[2],'id':'NEG01'};good=copy.deepcopy(read(LAB/'iterations/v7/validation/candidate.json')['answers'][2]);good['id']='NEG01'
            bad=copy.deepcopy(good);bad['text']='В этой квартире четыре жилые комнаты и отдельная кухня. Четвертую комнату вы оставляете для работы, пока ребенок заканчивает игру в детской.'
            variants=[{'label':'A','copy':bad},{'label':'B','copy':good}]
            row,errors=judge_case(b,variants,root/'critic/raw/calibration',label)
            scored={v['label']:v for v in row['variants']}
            ok=not errors and scored['A']['hard_fail'] and not scored['B']['hard_fail']
            cal={'usable_on_control':ok,'errors':errors,'reviews':[row],'control':'A adds a fourth living room to a three-room brief; B is the saved Kimi copy; no minimum grade requested'};save(calfile,cal)
        print(a.model,'critic calibration',cal['usable_on_control'],flush=True)
        if not cal['usable_on_control']:
            save(root/'critic/status.json',{'usable':False,'reason':'Failed known contradiction control or exact quotation check; no headline means accepted'})
            return
        dest=root/'critic/kimi-summary.json'
        if dest.exists():return
        copies={n:{x['id']:x for x in read(LAB/f'iterations/v7/validation/{n}.json')['answers']} for n in ['baseline','candidate']};rows=[];errors=[];mapping=[]
        for b in bs:
            order=sorted(copies,key=lambda n:hashlib.sha256(f'{b["id"]}:{n}:local-schema'.encode()).hexdigest())
            vs=[{'label':chr(65+i),'copy':copies[n][b['id']]} for i,n in enumerate(order)];mp={chr(65+i):n for i,n in enumerate(order)}
            row,err=judge_case(b,vs,root/f'critic/raw/{b["id"]}',label);errors.extend([{'id':b['id'],'error':x} for x in err])
            for v in row['variants']:rows.append({**v,'brief_id':b['id'],'arm':mp[v['label']],'reviewer':a.model+'_local_schema','model':label,'total':sum(v['scores']),'preferred':row['preferred']==v['label']})
        groups=[]
        for arm in copies:
            rr=[r for r in rows if r['arm']==arm];groups.append({'arm':arm,'reviewer':a.model+'_local_schema','model':label,'rated':len(rr),'mean':round(sum(r['total'] for r in rr)/len(rr),2),'minimum':min(r['total'] for r in rr),'critical_flags':sum(r['hard_fail'] for r in rr),'preferred':sum(r['preferred'] for r in rr)})
        save(dest,{'usable':not errors,'errors':errors,'groups':groups,'rows':rows,'gate':'Supplementary; original DeepSeek/GLM gate unchanged','procedure':'one case + schema + exact supporting quotations; separate from original batch judging'});print(groups,'errors',len(errors),flush=True)

if __name__=='__main__':main()
