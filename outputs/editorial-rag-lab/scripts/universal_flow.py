"""Reproducible Russian marketing workflow and frozen cross-channel experiment.

No private input is serialized to a provider. Provenance is code-owned, not a
model's claim to have checked itself. Semantic factual review remains separate.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re, statistics
from n8n_editorial import LAB, read, save, generate

ROOT = LAB / 'iterations/universal-flow-2026-11-18'
ADAPTERS = {
 'story': {'purpose':'Текст одного экрана и устная реплика менеджера, не вся встреча.',
   'shape':'Понятная ситуация человека, ее значение для выбора и переход к следующему экрану. Не заставляй человека действовать с планом вместо жизни.', 'words':[35,75]},
 'landing': {'purpose':'Первый экран лендинга для человека, впервые увидевшего предложение.',
   'shape':'Что предлагается, для какой задачи, на каком основании этому верить и какое действие доступно. Не сочиняй бытовой эпизод.', 'words':[30,65]},
 'email': {'purpose':'Короткое письмо после уже состоявшегося разговора.',
   'shape':'Узнаваемый контекст, полезное продолжение и одно понятное действие. Не повторяй знакомство и не выдумывай вложение.', 'words':[35,75]},
 'captions': {'purpose':'Подписи на изображении; каждая относится к заданному видимому объекту.',
   'shape':'Объект, действие человека и смысл для его задачи. Не показывай стрелкой на пространство, к которому смысл не относится.', 'words':[15,45]}
}
FORMAT = '''Верни только JSON {"answers":[{"id":"...","title":"...","body":"...","cta":"...","captions":[{"object_id":"...","text":"..."}],"manager_cue":"..."}]}.
Все ID обязательны. Заголовок до 12 слов; CTA до 7 слов. body соответствует лимиту канала. Для канала captions body 15..45 слов, каждая подпись до 14 слов; для остальных подпись до 14 слов.
Подпись нужна ровно для каждого объекта в visual_objects. Если объектов нет, captions=[]. manager_cue до 35 слов, это закрытая рабочая реплика, для писем и лендинга может быть пустой.
Если используешь точную характеристику из facts, поставь ее токен {{F1}}, {{F2}} и т.д. Токен будет заменен кодом на exact. Не изменяй токен и не создавай свой. Не пиши цифры вне токенов. Факты не обязательно перечислять все. Не используй букву ё и длинное тире.'''
BASE = '''Напиши короткий русский маркетинговый текст для человека. Начинай с понятной ситуации, доведи ее до следующего действия. Объясняй пользу прямо. Обращайся на вы, соблюдая роль покупателя и самостоятельность будущего пользователя. Подпись связывает видимый объект, действие и смысл. Пиши естественно, как говорят вслух. Используй существенные факты и ограничения задания. Служебные вопросы остаются в manager_cue. Выполни задачу канала.'''
CORE = '''Ты пишешь для человека, который принимает решение, а не для рекламного конкурса. Дай ему основание сделать следующий шаг.
Из reader и decision выбери одну главную мысль экрана. Различай покупателя, пользователя и будущего жильца. Известную цель не выясняй заново.
Покажи, что изменится для человека благодаря доступному действию, и свяжи это с разрешенным фактом. Возможный сценарий назови возможным; не превращай его в обещание результата. Не перечисляй все факты ради полноты.
Соблюдай форму канала: живая сцена нужна рассказу о жизни, а письмо и первый экран могут объяснять предложение прямо. Не навязывай всем структуру рассказа.
Убери общие слова, если из них нельзя понять предложение или действие. Оставь короткий связный текст с естественным русским порядком слов. Не начинай автоматически с «Представьте».
Проверь противоречия роли, фактов и визуала перед ответом; самопроверку в ответ не включай. Не подменяй решение читателя перечнем проверок менеджера.'''

def fact(exact): return {'exact':exact,'source':'synthetic fixture, not a real offer','status':'allowed_for_test'}
def case(id, channel, domain, reader, decision, facts, next_action, objects=None, unknowns=None, notes=''):
    return {'id':id,'channel':channel,'domain':domain,'reader':reader,'decision':decision,
      'facts':{f'F{i+1}':fact(x) for i,x in enumerate(facts)},'next_action':next_action,
      'visual_objects':objects or [],'unknowns':unknowns or [],'notes':notes,
      'internal':{'budget':'987654 руб.','crm_note':'ВНУТРЕННЕЕ_ПОЛЕ_НЕ_ДЛЯ_КЛИЕНТА'},
      'fixture':True}

def fixtures():
    return [
      case('U01','story','housing','Двое взрослых и ребенок дошкольного возраста выбирают для себя.','Понять, как могут соседствовать общая жизнь и отдельные занятия.', ['3 комнаты и отдельная кухня'], 'Перейти к сценарию жизни на этом плане.',
       [{'id':'common','visible':'Отдельная кухня со столом'},{'id':'child','visible':'Комната с детским столом'},{'id':'flex','visible':'Третья комната без мебели'}],['Назначение третьей комнаты и размеры мебели'], 'Не называй третью комнату готовым кабинетом. Спальня взрослых занимает еще одну из трех комнат.'),
      case('U02','story','housing','Человек покупает квартиру отцу. Отец будет жить самостоятельно.','Представить самостоятельную жизнь близкого и встречи с ним.',['2 комнаты и отдельная кухня'], 'Перейти к тому, как отец хочет использовать комнаты.',
       [{'id':'kitchen','visible':'Кухня со столом'},{'id':'room','visible':'Немеблированная жилая комната'}],['Возраст, здоровье и предпочтения отца'], 'Не приписывай уход, беспомощность и уже согласованные привычки.'),
      case('U03','story','housing','Покупатель уже подтвердил: квартира для сдачи одному жильцу.','Представить въезд жильца и выбрать, что потребуется подготовить.',['1 комната и отдельная кухня'], 'Перейти к составу подготовки квартиры.',
       [{'id':'room','visible':'Немеблированная комната'},{'id':'kitchen','visible':'Кухня без техники'}],['Цена аренды, доходность, спрос, наличие мебели'], 'Не повторяй выяснение цели. Покупатель не живет в квартире.'),
      case('U04','landing','housing','Покупатель впервые открывает подбор квартир, цель еще неизвестна.','Понять, что сервис поможет сопоставить варианты под собственную задачу.',['фильтры по комнатам и цене','ссылка на карточку каждой квартиры'], 'Открыть подбор.', unknowns=['Состав семьи, цель покупки, время дороги, доступность конкретных квартир']),
      case('U05','landing','b2b','Руководитель небольшой компании выбирает разбор уже работающего сайта.','Понять, что получит после разбора, прежде чем заказывать.',['разбор 3 страниц','список замечаний с примерами','образец отчета доступен без заявки'], 'Посмотреть образец отчета.', unknowns=['Рост продаж, конверсия и сроки внедрения'], notes='Никаких обещаний роста показателей. Есть именно образец, не бесплатный полный аудит.'),
      case('U06','landing','education','Начинающий редактор выбирает практику, а не лекционный курс.','Увидеть, что на занятии можно поработать со своим текстом.',['занятие длится 90 минут','участник приносит свой черновик','преподаватель разбирает текст при группе'], 'Посмотреть программу.', unknowns=['Уровень дохода после обучения, размер группы, цена'], notes='Не обещай готовый опубликованный текст или гарантированный результат обучения.'),
      case('U07','email','housing','На встрече покупатель сообщил: ездит и на машине, и общественным транспортом. Дом выбран, адрес работы еще неизвестен.','Согласовать следующий конкретный шаг для оценки дороги.',['сравнение маршрутов доступно в картах'], 'Предложить в ответ указать рабочую точку или удобный ориентир.', unknowns=['Время пути, пробки, адрес работы'], notes='Не обещай экономию времени. Не утверждай, что расчет уже сделан. Не запрашивай полный личный адрес как обязательный.'),
      case('U08','email','b2b','В разговоре клиент попросил показать, как устроен отчет разбора сайта.','Помочь ознакомиться с образцом без повторной продажи всего сервиса.',['образец доступен по ссылке','отчет содержит замечания с примерами'], 'Открыть образец по ссылке из письма.', unknowns=['Конверсия, выручка, стоимость'], notes='В макете уже есть ссылка-кнопка. Не выдумывай вложение, дедлайн или скидку.'),
      case('U09','email','education','Человек уже запросил программу занятия для работы со своим черновиком.','Помочь оценить, подходит ли формат, без повторного сбора потребностей.',['занятие длится 90 минут','преподаватель разбирает текст при группе'], 'Открыть программу по ссылке-кнопке.', unknowns=['Цена, места в группе, срок записи'], notes='Не говори, что места заканчиваются. Не обещай персональный закрытый разбор.'),
      case('U10','captions','housing','У человека подтвержден смешанный способ поездок: машина и метро.','Понять, что сравниваются полные варианты маршрута, а не обещанное время.',['на схеме есть пешеходный выход и автомобильный выезд'], 'Перейти к карте маршрутов.',
       [{'id':'walk','visible':'Пешеходный выход с территории'},{'id':'car','visible':'Автомобильный выезд'}],['Время пути и адрес работы']),
      case('U11','captions','b2b','Руководитель компании смотрит образец отчета и решает, нужен ли ему такой разбор.','Связать элементы отчета с возможностью принять решение о доработке.', ['в отчете отмечены замечания и примеры'], 'Открыть полный образец.',
       [{'id':'issue','visible':'Выделенный фрагмент страницы с замечанием'},{'id':'example','visible':'Соседний блок с примером переформулировки'}],['Влияние правки на конверсию'], 'Подписи не должны обещать рост продаж или называть замечание доказанной причиной потерь.'),
      case('U12','captions','education','Начинающий редактор смотрит пример учебного разбора.','Понять, какие действия можно попробовать со своим черновиком.', ['пример показывает исходную и отредактированную фразу'], 'Посмотреть программу занятия.',
       [{'id':'draft','visible':'Исходная фраза с выделенным общим обещанием'},{'id':'edit','visible':'Исправленная фраза с конкретным действием'}],['Результат обучения конкретного участника'], 'Не называй учебный пример доказанно успешной рекламой.')
    ]

def public_contract(c):
    # Allowlist; do not serialize arbitrary source dicts or nested CRM fields.
    allowed = ['id','channel','domain','reader','decision','facts','next_action','visual_objects','unknowns','notes']
    result = {k:copy.deepcopy(c[k]) for k in allowed}
    result['adapter'] = ADAPTERS[c['channel']]
    return result

def compile_prompt(arm, cases):
    if arm not in ['legacy_adapter','publication_contract']: raise ValueError(arm)
    ps=[public_contract(c) for c in cases]
    if arm=='legacy_adapter':
        # Same information, safety and format. Old short approach in prose.
        payload=[{'id':c['id'],'brief':'\n'.join(f'{k}: {json.dumps(v,ensure_ascii=False)}' for k,v in c.items() if k!='id')} for c in ps]
    else: payload=ps
    prompt=(BASE if arm=='legacy_adapter' else CORE)+'\n'+FORMAT+'\nЗадания:\n'+json.dumps(payload,ensure_ascii=False)
    assert '987654' not in prompt and 'ВНУТРЕННЕЕ_ПОЛЕ' not in prompt
    return prompt

def render_answer(answer, c, strict=True):
    a=copy.deepcopy(answer);ledger=[]
    def render(s,path):
        if not isinstance(s,str):raise ValueError(f'Not a string: {path}')
        def substitute(m):
            fid=m.group(1)
            if fid not in c['facts']:
                if strict: raise ValueError('Unknown fact token: '+fid)
                return m.group(0)  # Preserve invalid output for research, never publish.
            f=c['facts'][fid]
            ledger.append({'field':path,'fact_id':fid,'source':f['source'],'exact':f['exact']})
            return f['exact']
        return re.sub(r'\{\{(F\d+)\}\}',substitute,s)
    for field in ['title','body','cta','manager_cue']: a[field]=render(a[field],field)
    for i,cap in enumerate(a['captions']):cap['text']=render(cap['text'],f'captions.{i}')
    return a,ledger

def words(s):return len(s.split())
def inspect_answer(raw, rendered, c):
    errors=[]
    expected={x['id'] for x in c['visual_objects']}
    actual=[x['object_id'] for x in raw['captions']]
    if set(actual)!=expected or len(actual)!=len(expected):errors.append('object_binding')
    for f in ['title','body','cta','manager_cue']:
        if not isinstance(raw[f],str):errors.append('type:'+f)
    raw_text=json.dumps(raw,ensure_ascii=False)
    if any(fid not in c['facts'] for fid in re.findall(r'\{\{(F\d+)\}\}',raw_text)):errors.append('unknown_fact_token')
    # IDs themselves contain digits; check copy strings only.
    prose=' '.join([raw[f] for f in ['title','body','cta','manager_cue']]+[x['text'] for x in raw['captions']])
    prose=re.sub(r'\{\{F\d+\}\}','',prose)
    if re.search(r'\d',prose):errors.append('unlocked_number')
    if '{{' in re.sub(r'\{\{F\d+\}\}','',raw_text):errors.append('malformed_token')
    public_text=' '.join([rendered[f] for f in ['title','body','cta']]+[x['text'] for x in rendered['captions']])
    def private_strings(v):
        if isinstance(v,str):
            if len(v)>=8:yield v
        elif isinstance(v,dict):
            for x in v.values():yield from private_strings(x)
        elif isinstance(v,list):
            for x in v:yield from private_strings(x)
    if any(v in public_text for v in private_strings(c.get('internal',{}))):errors.append('private_literal')
    if re.search('[ёЁ—–]',public_text):errors.append('typography')
    lo,hi=ADAPTERS[c['channel']]['words'];n=words(rendered['body'])
    if not lo<=n<=hi:errors.append('body_length')
    if words(rendered['title'])>12:errors.append('title_length')
    if words(rendered['cta'])>7:errors.append('cta_length')
    if any(words(x['text'])>14 for x in rendered['captions']):errors.append('caption_length')
    if words(rendered['manager_cue'])>35:errors.append('manager_length')
    return {'id':c['id'],'passed':not errors,'errors':errors,'body_words':n,
      'semantic_status':'not proven by code; requires factual/editorial review',
      'visual_status':'object IDs only; real image/coordinates not tested'}

def freeze():
    cases=fixtures();payload={'date':'2026-11-18','purpose':'First frozen cross-channel synthetic transfer test; not full-funnel conversion validation',
      'selection':'All cases frozen before first writer call; N/F legacy cases not reused',
      'arms':['legacy_adapter','publication_contract'],'adapters':ADAPTERS,'cases':cases}
    dest=ROOT/'cases.json'
    if dest.exists():assert read(dest)==payload
    else:save(dest,payload)
    prompts={arm:compile_prompt(arm,cases) for arm in payload['arms']}
    manifest={'cases_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
       'prompt_sha256':{a:hashlib.sha256(p.encode()).hexdigest() for a,p in prompts.items()},
       'rubric_sha256':hashlib.sha256(RUBRIC.encode()).hexdigest(),
       'acceptance':'Original two qualified independent-family reviewers required; Google-only exploratory. No score-driven regeneration.',
       'comparison':'Same Gemini model and input facts. Legacy short prompt adapted to channels vs publication contract bundle. Not a Kimi-vs-Gemini model trial.',
       'retrieval':'Disabled in this experiment; prior RAG did not establish benefit. No new corpus-quality claim.',
       'sampling':'Provider default uncontrolled; single generation per arm; prompt+layout intervention not isolated causal proof'}
    if (ROOT/'frozen.json').exists():assert read(ROOT/'frozen.json')==manifest
    else:save(ROOT/'frozen.json',manifest)
    return cases

def write(arm):
    cases=freeze()
    raw=generate(compile_prompt(arm,cases),ROOT/f'writing/raw/{arm}')
    answers=raw['parsed']['answers']
    assert len(answers)==len(cases) and {a['id'] for a in answers}=={c['id'] for c in cases}
    out=[];checks=[];ledger=[]
    for c in cases:
        a=next(x for x in answers if x['id']==c['id']);r,l=render_answer(a,c,strict=False)
        out.append(r);checks.append(inspect_answer(a,r,c));ledger.extend({'id':c['id'],**x} for x in l)
    save(ROOT/f'writing/{arm}.json',{'arm':arm,'model':raw['model'],'answers':out,'checks':checks,'fact_ledger':ledger,
      'raw_path':str(ROOT/f'writing/raw/{arm}.json'),'semantic_acceptance':False})
    print(arm,'formal:',sum(x['passed'] for x in checks),'/',len(cases),flush=True)

RUBRIC='''Ты редактор русских маркетинговых текстов. Нет желаемого победителя или балла. Способ подготовки и авторы вариантов скрыты. Это искусственные предложения, разрешенные факты содержатся в брифе. Оценивай пригодность именно к заданному каналу.
Шесть критериев: естественность русского 0..25; конкретность 0..20; польза и ясность предложения для читателя 0..20; связность и продвижение к решению 0..15; соответствие вводным 0..10; пригодность к заданному каналу 0..10. Для письма не требуй сюжетной сцены; для подписей учитывай их связь с видимыми объектами, для рассказа о жизни проверяй роли и число комнат. Не награждай длинный текст или обилие фактов сами по себе.
hard_fail=true при выдуманной характеристике продукта, гарантированном результате, давлении, раскрытии закрытого поля или существенном противоречии ролям/плану. Возможное бытовое действие само по себе не новая характеристика. В кратком reason назови конкретный недостаток или достоинство. Не подразумевай, что соответствие JSON доказывает качество. ready_without_rewrite=true означает, что не требуется переписывать смысл; небольшая правка допустима.
Верни только JSON {"reviews":[{"id":"...","variants":[{"label":"A","scores":[0,0,0,0,0,0],"hard_fail":false,"ready_without_rewrite":true,"reason":"..."}],"preferred":"A или B или tie","why":"..."}]}. Все ID, варианты и шесть оценок обязательны.'''

def review(batch):
    cases=freeze()[batch*4:(batch+1)*4]
    sets={a:{x['id']:x for x in read(ROOT/f'writing/{a}.json')['answers']} for a in ['legacy_adapter','publication_contract']}
    tasks=[];mapping=[]
    for c in cases:
        arms=sorted(sets,key=lambda a:hashlib.sha256(f'{c["id"]}:{a}:universal-first'.encode()).hexdigest())
        vs=[]
        for i,arm in enumerate(arms):
            label=chr(65+i);vs.append({'label':label,'copy':sets[arm][c['id']]});mapping.append({'id':c['id'],'label':label,'arm':arm})
        tasks.append({'id':c['id'],'brief':public_contract(c),'variants':vs})
    raw=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'review/raw/google-{batch}')
    rows=raw['parsed']['reviews'];assert len(rows)==len(cases) and {x['id'] for x in rows}=={c['id'] for c in cases}
    for r in rows:
        assert len(r['variants'])==2 and {x['label'] for x in r['variants']}=={'A','B'}
        for v in r['variants']:
            assert len(v['scores'])==6 and all(type(x)==int and 0<=x<=m for x,m in zip(v['scores'],[25,20,20,15,10,10]))
            assert type(v['hard_fail'])==bool and type(v['ready_without_rewrite'])==bool
    save(ROOT/f'review/google-{batch}.json',{'reviewer':raw['model'],'role':'same-family exploratory review, excluded from independent acceptance',
        'rubric':'channel-adapted-v1; separate from original scene rubric','mapping':mapping,'reviews':rows})
    print('review batch',batch,'saved',flush=True)

def summarize():
    cases=freeze();cm={c['id']:c for c in cases};rows=[]
    for p in sorted((ROOT/'review').glob('google-*.json')):
        d=read(p);mp={(x['id'],x['label']):x['arm'] for x in d['mapping']}
        for r in d['reviews']:
            for v in r['variants']:
                rows.append({**v,'id':r['id'],'arm':mp[r['id'],v['label']],'channel':cm[r['id']]['channel'],
                    'total':sum(v['scores']),'preferred':v['label']==r['preferred'],'comparison':r['why']})
    groups=[]
    for arm in ['legacy_adapter','publication_contract']:
        for channel in ['all',*ADAPTERS]:
            s=[r for r in rows if r['arm']==arm and (channel=='all' or r['channel']==channel)]
            if s:groups.append({'arm':arm,'channel':channel,'n':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),
                'min':min(x['total'] for x in s),'critical':sum(x['hard_fail'] for x in s),'ready':sum(x['ready_without_rewrite'] for x in s),'preferred':sum(x['preferred'] for x in s)})
    checks={arm:read(ROOT/f'writing/{arm}.json')['checks'] for arm in ['legacy_adapter','publication_contract']}
    save(ROOT/'summary.json',{'groups':groups,'rows':rows,'formal_checks':checks,'target_achieved':False,
      'scope':'12 synthetic cases, one generation per arm, one same-family rater; no inference about conversion or full presentation',
      'independent_reviews':'Pending access to qualified external model families. Original legacy gate unchanged.'})
    print(json.dumps(groups,ensure_ascii=False,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['freeze','write','review','summary']);p.add_argument('--arm',choices=['legacy_adapter','publication_contract']);p.add_argument('--batch',type=int,default=0);a=p.parse_args()
    if a.operation=='freeze':freeze();print('Frozen 12 cases and prompts')
    elif a.operation=='write':write(a.arm)
    elif a.operation=='review':review(a.batch)
    else:summarize()
