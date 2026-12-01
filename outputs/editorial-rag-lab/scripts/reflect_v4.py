"""Small reflective prompt search inspired by GEPA; not the GEPA library."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import json
from n8n_editorial import generate,read,save
from editorial_model import call
from research_v4 import ROOT,MODELS,COMMON,WRITER_SYSTEM,tasks,validate

def reflect():
    dest=ROOT/'reflection/instructions.json'
    if dest.exists():return read(dest)
    summaries=read(ROOT/'development/summary.json')
    evidence=[]
    for b in tasks():
        samples=[]
        for arm in ['scene_contract_v3','contrast','selected','kimi_writer','deepseek_writer']:
            a=next(a for a in (read(ROOT/f'development/{arm}.json')['answers'] if arm!='scene_contract_v3' else read(ROOT.parent/'v3/fresh/candidate.json')['answers']) if a['id']==b['id'])
            comments=[{'reviewer':r['reviewer'],'reason':r['reason']} for r in summaries['rows'] if r['brief_id']==b['id'] and r['arm']==arm]
            samples.append({'copy':a,'comments':comments})
        evidence.append({'brief':b['brief'],'samples':samples})
    prompt=('Ты исследователь качества русских текстов. По неудачным и более удачным примерам предложи ДВЕ разные инструкции автору, '
      'которые можно применять к новым брифам. Нужна переносимая стратегия, а не переписывание ответов на эти случаи. '
      'Первая инструкция должна улучшать сцену и пользу; вторая убирать сухой редакторский голос, сохраняя факты. '
      'Внимательно проверь, справедливы ли замечания рецензентов. Не пытайся угождать их вкусу или манипулировать оценкой. '
      'Не ссылайся на имена моделей и на конкретные имена персонажей. Не включай готовые тексты примеров. '
      'Общие ошибки: инвентаризация комнат вместо события, рекламные выводы, пустые подписи, выдуманная тишина, '
      'подмена известной цели, обещание близости до проверки адреса. '
      'Верни JSON {"hypotheses":[{"id":"R1","instruction":"до 200 слов","mechanism":"почему должно помочь","risk":"как может стать хуже"}]}. '
      'Ровно две гипотезы R1 и R2.\n'+json.dumps(evidence,ensure_ascii=False))
    r=generate(prompt,ROOT/'reflection/raw/instructions')['parsed'];assert {x['id'] for x in r['hypotheses']}=={'R1','R2'}
    save(dest,r);return r

def run(hyp,writer):
    arm=f'reflect_{hyp["id"].lower()}_{writer}'
    dest=ROOT/f'development/{arm}.json'
    if dest.exists():return
    payload=[{k:v for k,v in t.items() if k!='language_examples'} for t in tasks()]
    prompt=COMMON+'\nДополнительная инструкция:\n'+hyp['instruction']+'\nБрифы и факты:\n'+json.dumps(payload,ensure_ascii=False)
    r=generate(prompt,ROOT/f'reflection/raw/{arm}') if writer=='gemini' else call(prompt,ROOT/f'reflection/raw/{arm}',MODELS['kimi'],timeout=480,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];validate(a);save(dest,{'arm':arm,'generator':'Gemini 3.8 Flash via n8n' if writer=='gemini' else MODELS['kimi'],'instruction_id':hyp['id'],'no_retrieval':True,'answers':a});print(arm,'OK',flush=True)

def no_rag():
    dest=ROOT/'development/kimi_no_rag.json'
    if dest.exists():return
    payload=[{k:v for k,v in t.items() if k!='language_examples'} for t in tasks()]
    r=call(COMMON+'\n'+json.dumps(payload,ensure_ascii=False),ROOT/'reflection/raw/kimi_no_rag',MODELS['kimi'],timeout=480,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];validate(a);save(dest,{'arm':'kimi_no_rag','generator':MODELS['kimi'],'change':'Only removed language_examples; same brief, contract, common instruction and writer persona. One sample.','answers':a});print('kimi_no_rag OK',flush=True)

if __name__=='__main__':
    hs=reflect()['hypotheses']
    # Only one n8n workflow is used. Its mutations must remain sequential.
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs=[pool.submit(run,h,'kimi') for h in hs];jobs.append(pool.submit(no_rag))
        for h in hs:run(h,'gemini')
        for f in as_completed(jobs):f.result()
