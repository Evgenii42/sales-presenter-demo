from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib,json,statistics
from n8n_editorial import read,save,ROOT
from editorial_model import call
from review_gemini_increment import RUBRIC

F=ROOT/'fresh'
MODELS={'deepseek':'togetherai/deepseek-ai/DeepSeek-V4-Pro-0813','kimi':'togetherai/moonshotai/Kimi-K3.1-Pro'}

def review(name,model):
    dest=F/f'review-{name}.json'
    if dest.exists():return
    bs=read(ROOT/'fresh-scene-briefs.json')['briefs'];sets={m:{a['id']:a for a in read(F/f'{m}.json')['answers']} for m in ['baseline','candidate']}
    tasks=[];mapping=[]
    for b in bs:
        variants=[{'mode':m,'answer':sets[m][b['id']],'key':hashlib.sha256(f'{b["id"]}:{m}:fresh-contract-v1'.encode()).hexdigest()[:12]} for m in sets]
        variants.sort(key=lambda x:x['key'])
        for i,x in enumerate(variants):x['label']=chr(65+i)
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['answer']} for v in variants]})
        mapping.extend({'brief_id':b['id'],'label':v['label'],'mode':v['mode']} for v in variants)
    result=call(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),F/f'raw/review-{name}',model,timeout=420)
    rows=result['parsed']['reviews'];assert {x['id'] for x in rows}=={b['id'] for b in bs}
    for b in rows:
        assert {v['label'] for v in b['variants']}=={'A','B'}
        for v in b['variants']:assert len(v['scores'])==6 and all(type(x)==int and 0<=x<=m for x,m in zip(v['scores'],[25,20,20,15,10,10]))
    save(dest,{'reviewer':model,'not_used_in_this_pilot_generation_or_semantic_check':True,'mapping':mapping,'reviews':rows})
    print('Fresh review',name,'OK',flush=True)

def summarize():
    rows=[];groups=[]
    for name,model in MODELS.items():
        d=read(F/f'review-{name}.json');mp={(x['brief_id'],x['label']):x['mode'] for x in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:rows.append({**v,'reviewer':model,'brief_id':b['id'],'mode':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
        for mode in ['baseline','candidate']:
            s=[x for x in rows if x['reviewer']==model and x['mode']==mode]
            groups.append({'reviewer':model,'mode':mode,'rated':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'minimum':min(x['total'] for x in s),'preferred':sum(x['preferred'] for x in s),'critical_flags':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s)})
    formal=[];bs={b['id']:b for b in read(ROOT/'fresh-scene-briefs.json')['briefs']}
    for mode in ['baseline','candidate']:
        for a in read(F/f'{mode}.json')['answers']:
            b=bs[a['id']];content=json.dumps(a,ensure_ascii=False)
            checks={'words':len(a['text'].split())<=b['text_limit'],'captions':len(a['captions'])==b['caption_count'],'typography':'ё' not in content.lower() and '—' not in content and '–' not in content,'encoding':'\ufffd' not in content}
            formal.append({'mode':mode,'id':a['id'],'checks':checks,'passed':all(checks.values())})
    target=[g for g in groups if g['mode']=='candidate']
    passed=all(g['mean']>=90 and g['rated']==4 and g['critical_flags']==0 for g in target) and all(x['passed'] for x in formal if x['mode']=='candidate')
    save(F/'summary.json',{'split':'fresh four-case pilot','groups':groups,'rows':rows,'formal_checks':formal,'gate_passed':passed,
        'notes':['Всего четыре новые ситуации, одно повторение.','Сравнение всего процесса, включая дополнительные вызовы и структурированный контекст; это не изолированный эффект RAG.','Рецензенты не участвовали в смысловой проверке этого пилота.','Контракт содержит словесное описание изображения, а не проверку пикселей.','Нужны приемка команды, новые брифы и связный прогон презентации.']})
    print('Fresh groups',[(g['reviewer'].split('/')[-1],g['mode'],g['mean'],g['critical_flags']) for g in groups],'gate',passed,flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:
        for f in as_completed([pool.submit(review,k,m) for k,m in MODELS.items()]):f.result()
    summarize()
