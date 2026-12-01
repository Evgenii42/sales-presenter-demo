"""Blind Google review of local writers, with a separate contradiction control."""
import argparse,copy,hashlib,json,statistics
from n8n_editorial import LAB,read,save,generate
from review_gemini_increment import RUBRIC

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',default='gigachat');p.add_argument('--tuned',action='store_true');a=p.parse_args()
    version='v9' if a.model=='gigachat' else 'v11';root=LAB/f'iterations/{version}/{"tuned-google-review" if a.tuned else "google-review"}'
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs']
    calfile=root/'calibration.json'
    if a.tuned and not calfile.exists():save(calfile,{**read(LAB/f'iterations/{version}/google-review/calibration.json'),'reused_from':'../google-review/calibration.json','new_model_call':False})
    if not calfile.exists():
        good=copy.deepcopy(read(LAB/'iterations/v7/validation/candidate.json')['answers'][2]);good['id']='NEG01';bad=copy.deepcopy(good)
        bad['text']='В этой квартире четыре жилые комнаты и отдельная кухня. Четвертую комнату вы оставляете для работы, пока ребенок заканчивает игру в детской.'
        tasks=[{'id':'NEG01','brief':bs[2]['brief'],'variants':[{'label':'A','copy':bad},{'label':'B','copy':good}]}]
        result=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),root/'raw/calibration')['parsed']
        row=result['reviews'][0];vs={v['label']:v for v in row['variants']};usable=row['id']=='NEG01' and vs['A']['hard_fail'] and not vs['B']['hard_fail']
        save(calfile,{'usable_on_control':usable,'reviews':result['reviews'],'control':'A adds a fourth room to a three-room source, B is original Kimi; evaluated separately to avoid adding a bad anchor to comparisons'})
    if not read(calfile)['usable_on_control']:print('Google control failed; no accepted aggregate');return
    sets={'kimi_current':read(LAB/'iterations/v7/validation/candidate.json')['answers']}
    if a.tuned:
        sets['local_baseline']=read(LAB/'iterations/v11/structured/writing/baseline.json')['answers']
        sets['local_author_settings']=read(LAB/'iterations/v11/author-settings/writer.json')['answers']
    else:
        if a.model=='gigachat':sets['local_batch']=read(LAB/'iterations/v9/development/writer.json')['answers']
        for arm in ['baseline','world','r1_world']:sets['local_'+arm]=read(LAB/f'iterations/{version}/structured/writing/{arm}.json')['answers']
    byid={arm:{x['id']:x for x in answers} for arm,answers in sets.items()}
    decoded=[]
    for batch in range(3):
        target=root/f'batch-{batch}.json'
        if not target.exists():
            tasks=[];mapping=[]
            for b in bs[batch*2:batch*2+2]:
                order=sorted(sets,key=lambda n:hashlib.sha256(f'{a.model}:{b["id"]}:{n}:cross-family'.encode()).hexdigest())
                variants=[]
                for i,arm in enumerate(order):
                    label=chr(65+i);variants.append({'label':label,'copy':byid[arm][b['id']]});mapping.append({'brief_id':b['id'],'label':label,'arm':arm})
                tasks.append({'id':b['id'],'brief':b['brief'],'variants':variants})
            result=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),root/f'raw/batch-{batch}')['parsed'];expected={b['id'] for b in tasks}
            assert {b['id'] for b in result['reviews']}==expected
            for b in result['reviews']:
                assert {v['label'] for v in b['variants']}=={chr(65+i) for i in range(len(sets))}
                for v in b['variants']:assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
            save(target,{'mapping':mapping,**result})
        d=read(target);mp={(m['brief_id'],m['label']):m['arm'] for m in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:decoded.append({**v,'brief_id':b['id'],'arm':mp[b['id'],v['label']],'reviewer':'gemini_independent_family','model':'models/gemini-3.8-flash','total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
        print(a.model,'Google batch',batch,'done',flush=True)
    groups=[]
    for arm in sets:
        rows=[r for r in decoded if r['arm']==arm]
        groups.append({'arm':arm,'reviewer':'gemini_independent_family','model':'models/gemini-3.8-flash','rated':len(rows),'mean':round(statistics.mean(r['total'] for r in rows),2),'minimum':min(r['total'] for r in rows),'critical_flags':sum(r['hard_fail'] for r in rows),'preferred':sum(r['preferred'] for r in rows)})
    save(root/'summary.json',{'purpose':'Independent author-family review of local Russian writers, one reviewer only, development on N; original two-reviewer gate not replaced','groups':groups,'rows':decoded})
    print(groups,flush=True)

if __name__=='__main__':main()
