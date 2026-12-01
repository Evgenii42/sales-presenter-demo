"""Blind comparison of the saved baseline, Gemini guide, and Gemini RAG."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import argparse,hashlib,json,statistics
from n8n_editorial import read,save,LAB,ROOT
from editorial_model import call

MODELS={'glm':'togetherai/zai-org/GLM-5.3-Flash','deepseek':'togetherai/deepseek-ai/DeepSeek-V4-Pro-0813'}
RUBRIC='''Ты независимый русскоязычный редактор. Модели и способы подготовки вариантов тебе неизвестны. Нет желаемого победителя и целевого балла. Оцени каждый текст по брифу и сравни варианты. Не используй инструменты.
Шесть целочисленных критериев в порядке: естественность русского языка 0..25; конкретность 0..20; польза клиенту 0..20; связность рассказа 0..15; соблюдение вводных 0..10; пригодность для экрана и устной речи 0..10.
Нужны человеческая ситуация и ясное продолжение выбора, а не только осторожный перечень проверок. Не награждай ни рекламность, ни сухость сами по себе. Проверь связь подписи с данным в брифе объектом, бытовую логику и число помещений. Число слов проверяется программой отдельно.
hard_fail=true только при существенной выдуманной характеристике продукта, обещанном результате, давлении или раскрытии закрытой информации. Обычная шероховатость языка не критическая ошибка. Допустимое бытовое действие не равно новой характеристике недвижимости. Например, выражение «свой дом» само по себе не означает отдельный коттедж. Сомнительный смысл обоснуй точной цитатой и фактом брифа.
ready_without_rewrite=true означает пригодность после небольших языковых правок без переписывания смысла. Обоснуй оценки конкретно.
Верни только JSON {"reviews":[{"id":"...","variants":[{"label":"A","scores":[0,0,0,0,0,0],"hard_fail":false,"ready_without_rewrite":true,"reason":"точное основание"}],"preferred":"A или tie","why":"сравнение"}]}. Все ID и все буквы обязательны.
'''

def answers(split,mode):
    if mode=='previous_manual':
        if split=='development':return read(LAB/'results/manual__1.json')['answers']
        return [x for p in sorted((LAB/'iterations/editorial-release/baseline-validation').glob('batch-*.json')) for x in read(p)['answers']]
    return [x for p in sorted((ROOT/split).glob(f'{mode}__1__*.json')) for x in read(p)['answers']]

def run(split,batch,reviewer):
    destination=ROOT/f'reviews/{split}-{reviewer}-{batch}.json'
    if destination.exists():return destination.name+' EXISTS'
    briefpath=LAB/'data/briefs.json' if split=='development' else LAB/'iterations/v2/data/validation-briefs.json'
    bs=read(briefpath)['briefs'][batch*3:(batch+1)*3];tasks=[];mapping=[]
    sets={m:{x['id']:x for x in answers(split,m)} for m in ['previous_manual','guide','rag']}
    for b in bs:
        vs=[{'mode':m,'answer':sets[m][b['id']]} for m in sets]
        for x in vs:x['key']=hashlib.sha256(f'{split}:{b["id"]}:{x["mode"]}:gemini-v3-fixed'.encode()).hexdigest()[:12]
        vs.sort(key=lambda x:x['key'])
        for i,x in enumerate(vs):x['label']=chr(65+i)
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':x['label'],'copy':x['answer']} for x in vs]})
        mapping.extend({'brief_id':b['id'],'label':x['label'],'mode':x['mode']} for x in vs)
    result=call(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'reviews/raw/{split}-{reviewer}-{batch}',MODELS[reviewer])
    rows=result['parsed']['reviews'];assert {x['id'] for x in rows}=={x['id'] for x in bs}
    for row in rows:
        assert {x['label'] for x in row['variants']}=={'A','B','C'}
        for v in row['variants']:
            assert len(v['scores'])==6 and all(type(x)==int and 0<=x<=m for x,m in zip(v['scores'],[25,20,20,15,10,10]))
    save(destination,{'reviewer':MODELS[reviewer],'split':split,'batch':batch,'mapping':mapping,'reviews':rows})
    return destination.name+' OK'

def summary(split):
    rows=[]
    for p in (ROOT/'reviews').glob(f'{split}-*.json'):
        d=read(p);mapping={(x['brief_id'],x['label']):x['mode'] for x in d['mapping']}
        for b in d['reviews']:
            for v in b['variants']:rows.append({**v,'brief_id':b['id'],'mode':mapping[b['id'],v['label']],'reviewer':d['reviewer'],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[]
    for reviewer in sorted({x['reviewer'] for x in rows}):
        for mode in ['previous_manual','guide','rag']:
            s=[x for x in rows if x['mode']==mode and x['reviewer']==reviewer]
            groups.append({'reviewer':reviewer,'mode':mode,'rated':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'minimum':min(x['total'] for x in s),'preferred':sum(x['preferred'] for x in s),'critical_flags':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s)})
    save(ROOT/f'{split}/review-summary.json',{'split':split,'groups':groups,'rows':rows})
    print(split,[(x['reviewer'].split('/')[-1],x['mode'],x['rated'],x['mean'],x['critical_flags']) for x in groups])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['review','summary']);p.add_argument('--split',default='development');p.add_argument('--reviewers',default='glm,deepseek');p.add_argument('--workers',type=int,default=2);p.add_argument('--batches',default='0,1,2,3');a=p.parse_args()
    if a.operation=='summary':summary(a.split)
    else:
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            jobs=[pool.submit(run,a.split,b,r) for r in a.reviewers.split(',') for b in map(int,a.batches.split(','))]
            for job in as_completed(jobs):print(job.result(),flush=True)
