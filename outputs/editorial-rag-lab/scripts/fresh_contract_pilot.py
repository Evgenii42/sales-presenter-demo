"""Fresh four-case pilot: same facts, explicit scene planning vs previous Gemini process."""
import json,urllib.request,urllib.parse
from n8n_editorial import generate,read,save,LAB,ROOT
from editorial_model import call
from gemini_increment import GUIDE

F=ROOT/'fresh';BS=read(ROOT/'fresh-scene-briefs.json')['briefs']
SCHEMA='Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}. Все четыре ID обязательны.'
COMMON=('Ты русский редактор и сценарист личной продажи жилья. Пиши естественно, точно и с уважением к покупателю. '
        'Клиент читает title, text, captions. manager_cue только для менеджера. Бытовое действие допустимо, характеристика недвижимости требует факта. '
        'Не используй букву ё, длинное тире и выдуманные свойства. Сохраняй человеческую сцену. '+SCHEMA)

def prepare_contexts():
    if (F/'contexts.json').exists():return read(F/'contexts.json')
    rows=[]
    for b in BS:
        query=urllib.parse.urlencode({'q':b['query'],'format':b['format']})
        with urllib.request.urlopen('http://127.0.0.1:8777/api/search?'+query,timeout=90) as response:r=json.load(response)
        rows.append({'id':b['id'],'selected':[{'id':x['id'],'copy':x['card']['copy']} for x in r.get('selected',[])]})
    save(F/'contexts.json',rows);return rows

def baseline():
    dest=F/'baseline.json'
    if dest.exists():return
    tasks=[{'id':b['id'],'brief':b['brief']} for b in BS]
    prompt=COMMON+'\nРуководство:\n'+GUIDE+'\n'+json.dumps(tasks,ensure_ascii=False)
    first=generate(prompt,F/'raw/baseline-writer')
    final=generate(prompt+'\nОтредактируй черновики: убери реальную ошибку, не суши историю и не добавляй неподтвержденные свойства.\n'+json.dumps(first['parsed'],ensure_ascii=False),F/'raw/baseline-editor')
    save(dest,{'generator':'Gemini 3.8 Flash via n8n','pipeline':'previous guide writer/editor','answers':final['parsed']['answers']})
    print('Fresh baseline OK',flush=True)

def candidate():
    if (F/'candidate.json').exists():return
    contexts={x['id']:x['selected'] for x in prepare_contexts()}
    tasks=[{'id':b['id'],'brief':b['brief'],'scene_contract':b['contract'],'language_examples':contexts[b['id']]} for b in BS]
    plan_prompt=('Ты сценарист русской визуальной новеллы о выборе жилья. Спланируй четыре независимых сцены до написания текста. '
        'Изображение и известная потребность ограничивают факты. Примеры дают только язык. '
        'Нужна маленькая история с действием и развитием, которое помогает продолжить выбор. '
        'Каждому видимому якорю соответствует одно бытовое действие и его польза. Не придумывай мебель, комнаты, услуги, тишину, деньги и выгоду. '
        'Клиент не видит анкету и рабочие проверки. Не используй инструменты. '
        'Верни только JSON {"plans":[{"id":"...","opening_action":"...","development":"...","why_it_matters":"...","next_step":"...",'
        '"anchors":[{"id":"...","action":"...","value":"..."}],"claim_limits":["..."]}]}.\n'+json.dumps(tasks,ensure_ascii=False))
    plans=generate(plan_prompt,F/'raw/scene-plans')['parsed']
    draft=generate(COMMON+'\nНапиши короткие живые эпизоды по брифам и планам. '
        'Подписи идут в порядке visible_anchors. Не перечисляй зоны вместо рассказа. Не пиши клиенту, как устроен этот тест. '
        'Назначение комнаты, которое еще обсуждается, не объявляй решенным.\n'+json.dumps({'tasks':tasks,'plans':plans},ensure_ascii=False),F/'raw/scene-writer')['parsed']
    critique=call('Ты независимый редактор смыслов. Проверь черновики по брифам: выдуманные факты, бытовая логика, соответствие подписи конкретному якорю, готовность реплики к произнесению. '
        'Не оценивай баллами и не переписывай тексты. Укажи только реальные замечания, допустим пустой список. '
        'Верни JSON {"checks":[{"id":"...","issues":[{"quote":"...","problem":"...","brief_evidence":"..."}]}]}.\n'+json.dumps({'tasks':tasks,'drafts':draft},ensure_ascii=False),F/'raw/semantic-check','togetherai/zai-org/GLM-5.3-Flash')['parsed']
    final=generate(COMMON+'\nДоработай черновики после смысловой проверки. Исправь подтвержденную ошибку, спорное замечание сопоставь с брифом. '
        'Сохрани сцену и человеческую пользу. Подписи идут в порядке visible_anchors. '
        'Не добавляй объяснения теста и не заменяй рассказ перечнем проверок.\n'+json.dumps({'tasks':tasks,'plans':plans,'drafts':draft,'check':critique},ensure_ascii=False),F/'raw/scene-editor')
    a=final['parsed']['answers'];assert {x['id'] for x in a}=={b['id'] for b in BS}
    save(F/'candidate.json',{'generator':'Gemini 3.8 Flash via n8n','pipeline':'scene contract, retrieval, scene plan, draft, semantic critique, edit','not_isolated_rag_effect':True,'answers':a})
    print('Fresh candidate OK',flush=True)

if __name__=='__main__':prepare_contexts();baseline();candidate()
