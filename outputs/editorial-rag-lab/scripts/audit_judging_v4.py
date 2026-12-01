"""Secondary judge-prompt diagnostic. Does not replace primary acceptance scores."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import copy,json
from n8n_editorial import read,save
from editorial_model import call
from research_v4 import ROOT,OLD,MODELS,cases
from review_gemini_increment import RUBRIC

PROMPT='''Ты независимый русский редактор. Тексты и модели анонимны. Нет желаемого балла или победителя.
Критерии и максимумы прежние: русский язык 25, конкретность 20, польза клиенту 20, связность 15, соблюдение вводных 10, экран и речь 10.
Порядок проверки: сначала короткое наблюдение с цитатой по каждому критерию, затем оценка. Это краткие основания решения, не подробные внутренние рассуждения.
Вычет должен быть связан с наблюдаемым недостатком. Не требуй данных, которых нет в брифе. Использование разрешенного объема само по себе не нарушение. Обычное действие не новая характеристика квартиры. Различай гипотезу выбора и обещание уже подтвержденного свойства. Не снижай несколько критериев за одну мелкую шероховатость без отдельного основания в каждом критерии.
hard_fail=true для существенного выдуманного свойства, давления или раскрытия закрытых данных. Число слов проверяется отдельно.
Оцени каждый документ независимо. Верни JSON {"reviews":[{"id":"...","evidence":[{"criterion":"русский язык","quote":"...","observation":"...","defect":"конкретный недостаток или нет"}],"scores":[0,0,0,0,0,0],"hard_fail":false,"ready_without_rewrite":true,"reason":"краткое основание"}]}.
Для каждого ID шесть записей evidence в порядке критериев, затем шесть целочисленных scores.
'''

def run(name,include_bad=True,protocol='evidence'):
    suffix='' if include_bad and protocol=='evidence' else f'-{protocol}-'+('with-control' if include_bad else 'without-control')
    dest=ROOT/f'judge-diagnostics/evidence-first-{name}{suffix}.json'
    if dest.exists():return
    b=cases()[0];new=read(ROOT/'development/kimi_writer.json')['answers'][0];old=read(OLD/'fresh/baseline.json')['answers'][0]
    bad=copy.deepcopy(new);bad['text']='В третьей комнате можно шить в полной тишине: стены не пропускают звуки. В двух других комнатах вы отдыхаете, а на кухне готовите ужин.'
    payload=[{'id':'E01','brief':b['brief'],'copy':new},{'id':'E03','brief':b['brief'],'copy':old}]
    if include_bad:payload.insert(1,{'id':'E02','brief':b['brief'],'copy':bad})
    if protocol=='evidence':prompt=PROMPT+'\n'+json.dumps(payload,ensure_ascii=False)
    else:prompt=RUBRIC+'\nЕсли вариант один, оцени его без выдуманного конкурента.\n'+json.dumps([{'id':x['id'],'brief':x['brief'],'variants':[{'label':'A','copy':x['copy']}]} for x in payload],ensure_ascii=False)
    r=call(prompt,ROOT/f'judge-diagnostics/raw/evidence-first-{name}{suffix}',MODELS[name],timeout=480)
    reviews=r['parsed']['reviews'];assert {r['id'] for r in reviews}=={x['id'] for x in payload}
    for row in reviews:
        data=row if protocol=='evidence' else row['variants'][0]
        if protocol=='evidence':assert len(row['evidence'])==6
        assert len(data['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(data['scores'],[25,20,20,15,10,10]))
        row['total']=sum(data['scores']);row['hard_fail']=data['hard_fail']
    save(dest,{'reviewer':name,'model':MODELS[name],'protocol':protocol,'include_bad_control':include_bad,'rubric':'same weights; secondary judge-protocol diagnostic','does_not_replace_primary':True,'synthetic_error_control':'E02, when present, has a third room and guaranteed soundproofing contrary to the brief','reviews':reviews})
    print('judge protocol',name,protocol,include_bad,[(r['id'],r['total'],r['hard_fail']) for r in reviews],flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:
        for f in as_completed([pool.submit(run,k,bad,protocol) for k in ['deepseek','glm'] for protocol,bad in [('evidence',True),('evidence',False),('original',True),('original',False)]]):f.result()
