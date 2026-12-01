"""V15: full phrases vs atomic values vs function-specific examples.

Development U is already exposed. Fresh W is frozen before development calls.
No score-driven regeneration; public-only rubric stays unchanged.
"""
import argparse,copy,hashlib,json,re,statistics
from universal_flow import ROOT as PREVIOUS,CORE,FORMAT,ADAPTERS,public_contract,inspect_answer,case,RUBRIC
from universal_runner import client_package
from n8n_editorial import LAB,read,save,generate

ROOT=LAB/'iterations/grammar-flow-2026-11-18'
EXAMPLES={
 'story':{'id':'STYLE_STORY','status':'author example, not team approved or a measured success',
   'context':'Возможный вечер взрослого, который выбирает место для занятий рисунком. Не факт о тестируемом продукте.',
   'copy':'После работы вы достаете альбом и возвращаетесь к рисунку, который вчера не успели закончить. Для этого занятия хочется оставить место, где материалы можно держать под рукой. Посмотрим, какую часть пространства вы готовы ему отвести.',
   'transfer':'Ситуация, действие и смысл для выбора; не переносить предметы, характеристики и привычки в другой бриф.'},
 'landing':{'id':'STYLE_LANDING','status':'author example, not team approved or a measured success',
   'context':'Условная мастерская печати: есть образцы бумаги и макет. Не факт о тестируемом продукте.',
   'copy':'Посмотрите, как будет выглядеть приглашение до печати тиража. Сравните образцы бумаги и выберите оформление на макете. Начать можно с примеров готовых работ.',
   'transfer':'Понятное предложение и доступное небольшое действие; не переносить состав услуги или гарантии.'},
 'email':{'id':'STYLE_EMAIL','status':'author example, not team approved or a measured success',
   'context':'Клиент попросил показать варианты оформления приглашения. Не факт о тестируемом продукте.',
   'copy':'На встрече вы попросили показать варианты оформления. По ссылке можно посмотреть примеры и отметить тот, который ближе вашей идее. Если понравится отдельная деталь, напишите о ней в ответ: так будет проще обсудить ваш макет.',
   'transfer':'Продолжение известного запроса и одно действие; не выдумывать вложения, скидки и сроки.'},
 'captions':{'id':'STYLE_CAPTION','status':'author example, not team approved or a measured success',
   'context':'На учебной иллюстрации видны раскрытый альбом и образцы бумаги. Не факт о тестируемом продукте.',
   'copy':['Альбом: сравните варианты оформления рядом','Образцы бумаги: выберите фактуру для своего приглашения'],
   'transfer':'Назван видимый объект и действие, полезное для выбора; не добавлять свойства продукта.'}
}
ATOMIC_FORMAT=FORMAT[:FORMAT.index('Если используешь точную характеристику')]+'''
В facts даны допустимые сведения. Их можно естественно переформулировать, сохраняя смысл. Не вставляй неграмматичный фрагмент ради дословного повтора.
Только числовые значения заменены токенами вида {{W01_F1_N1}}. Если называешь число, используй соответствующий токен; слова вокруг склоняй естественно. Не добавляй других чисел цифрами или словами. Если число не помогает решению читателя, его можно не упоминать. Для нечисловых фактов токен не нужен.
Не выводи новые свойства из числа комнат или площади. Не делай предположений о работе, возрасте и здоровье человека. Не используй букву ё и длинное тире.'''

def numeric_contract(c):
    p=public_contract(c);tokens={}
    for fid,f in p['facts'].items():
        n=0
        def sub(m):
            nonlocal n
            n+=1;key=f'{c["id"]}_{fid}_N{n}'
            tokens[key]={'exact':m.group(0),'fact_id':fid,'source':f['source']}
            return '{{'+key+'}}'
        f['exact']=re.sub(r'\d+(?:[.,]\d+)?',sub,f['exact'])
    p['numeric_values']=tokens
    return p,tokens

def prompt(arm,cs):
    from universal_flow import compile_prompt
    if arm=='full_phrase':return compile_prompt('publication_contract',cs)
    tasks=[]
    for c in cs:
        p,_=numeric_contract(c)
        if arm=='atomic_example':p['style_example']=EXAMPLES[c['channel']]
        tasks.append(p)
    prefix=CORE+'\n'+ATOMIC_FORMAT
    if arm=='atomic_example':prefix+='\nОбразец показывает только прием письма. Все сведения о текущем предложении берутся только из facts текущего задания.'
    result=prefix+'\nЗадания:\n'+json.dumps(tasks,ensure_ascii=False)
    assert '987654' not in result and 'ВНУТРЕННЕЕ_ПОЛЕ' not in result
    return result

def fresh():
    return [
      case('W01','story','housing','Пара без детей выбирает для себя. Один работает дома, второй иногда приглашает друзей.','Представить, как чередовать работу и общение, не обещая отдельный кабинет.',['2 комнаты и отдельная кухня'],'Обсудить, какой комнате отдать вечерние занятия.',
        [{'id':'kitchen','visible':'Кухня со столом'},{'id':'room','visible':'Вторая жилая комната без мебели'}],['Размеры мебели, изоляция комнат, график работы'], 'Спальня уже занимает одну комнату. Не добавлять третью комнату или звукоизоляцию.'),
      case('W02','story','housing','Покупатель помогает взрослой дочери купить квартиру. Дочь выбирает уклад жизни сама.','Показать возможность самостоятельного обустройства, сохраняя роль покупателя.',['1 комната и отдельная кухня'],'Перейти к предпочтениям дочери по использованию комнаты.',
        [{'id':'room','visible':'Пустая жилая комната'},{'id':'kitchen','visible':'Кухня со столом'}],['Работа, семья и привычки дочери'], 'Не приписывать покупателю проживание, а дочери учебу, детей или недостаток самостоятельности.'),
      case('W03','landing','b2b','Владелец компании хочет понять устройство сервиса подготовки клиентских писем.','Оценить состав работы по образцу до заявки.',['редактор разбирает 2 письма','клиент получает комментарии к формулировкам','образец разбора открыт без регистрации'],'Посмотреть образец разбора.',unknowns=['Влияние на продажи, цена, срок выполнения']),
      case('W04','landing','education','Взрослый начинающий фотограф выбирает практический разбор своего снимка.','Понять формат участия без обещания роста мастерства.',['встреча длится 45 минут','участник приносит свой снимок','разбор проходит при группе'],'Посмотреть программу.',unknowns=['Размер группы, цена, индивидуальное время участника']),
      case('W05','email','housing','На встрече человек подтвердил, что сейчас работает по одному адресу. Менеджер еще не знает этот адрес; место работы менять не планируют.','Получить удобный ориентир для сравнения маршрутов без требования точного адреса.',['маршруты можно сравнить на карте'],'Предложить ответить с ориентиром рядом с работой.',unknowns=['Время дороги, точный адрес, пробки'],notes='Не говорить о будущей работе и не утверждать, что маршруты уже рассчитаны.'),
      case('W06','email','b2b','После разговора клиент запросил образец разбора писем.','Продолжить конкретный запрос без повторного знакомства.',['в образце есть 2 письма с комментариями','образец открыт по ссылке-кнопке'],'Открыть образец.',unknowns=['Дедлайн, цена, коммерческие результаты'],notes='Не придумывать вложение или уже выполненную работу над письмами клиента.'),
      case('W07','captions','housing','Семья с ребенком смотрит план: спальня родителей, детская и общая кухня.','Связать видимые зоны с общением и отдельными занятиями.',['2 комнаты и отдельная кухня'],'Обсудить, достаточно ли такого распределения.',
        [{'id':'parents','visible':'Спальня родителей'},{'id':'child','visible':'Детская со столом'},{'id':'kitchen','visible':'Кухня с обеденным столом'}],['Вместимость мебели, площадь, акустика'], 'Не добавлять кабинет или гостиную как третью жилую комнату.'),
      case('W08','captions','education','Человек смотрит учебный пример разбора фотографии.','Понять, что можно обсудить на своем снимке.',['рядом показаны исходный кадр и вариант кадрирования'],'Посмотреть программу разбора.',
        [{'id':'original','visible':'Исходная фотография с выделенной границей кадра'},{'id':'crop','visible':'Тот же снимок после кадрирования'}],['Будущий результат обучения, коммерческая успешность снимка'], 'Не обещать профессиональный уровень или рост дохода.')
    ]

def freeze():
    dev=read(PREVIOUS/'cases.json')['cases'];w=fresh()
    protocol={'development_ids':[c['id'] for c in dev],'fresh_cases':w,'examples':EXAMPLES,
      'arms':['full_phrase','atomic','atomic_example'],'sampling':'Google provider default uncontrolled; one response per arm; shared n8n sequential only',
      'rubric_sha256':hashlib.sha256(RUBRIC.encode()).hexdigest(),
      'selection':'On U: highest formal-pass count, then lowest count of flagged factual cases, then highest public-only mean; ties favor atomic simplicity. Single same-family review is developmental only.',
      'scope':'Full phrase vs atomic changes value-locking instruction and fact representation together. Atomic vs example adds exactly one channel example; not one-factor causal proof with uncontrolled sampling.',
      'acceptance':'Original independent two-family gate remains unmet; W is first-use only until analysis; no invented human approval',
      'hashes':{arm:hashlib.sha256(prompt(arm,dev).encode()).hexdigest() for arm in ['atomic','atomic_example']}}
    p=ROOT/'protocol.json'
    if p.exists():assert read(p)==protocol
    else:save(p,protocol)
    return dev,w

def atomic_render(raw,c):
    r=copy.deepcopy(raw);_,tokens=numeric_contract(c);ledger=[];unknown=[]
    def subtext(s,path):
        def sub(m):
            key=m.group(1)
            if key not in tokens:unknown.append(key);return m.group(0)
            ledger.append({'field':path,'token':key,**tokens[key]});return tokens[key]['exact']
        return re.sub(r'\{\{([A-Za-z0-9_]+)\}\}',sub,s)
    for f in ['title','body','cta','manager_cue']:r[f]=subtext(r[f],f)
    for i,cap in enumerate(r['captions']):cap['text']=subtext(cap['text'],f'captions.{i}')
    # Reuse channel/role boundary checks, replacing known atomic tokens with the
    # legacy checker's inert fact reference. Unknown tokens remain visibly invalid.
    checkraw=copy.deepcopy(raw)
    def safe(s):
        for key in tokens:s=s.replace('{{'+key+'}}','{{F1}}')
        return s
    for f in ['title','body','cta','manager_cue']:checkraw[f]=safe(checkraw[f])
    for cap in checkraw['captions']:cap['text']=safe(cap['text'])
    check=inspect_answer(checkraw,r,c)
    if unknown:check['errors'].append('unknown_scoped_token');check['passed']=False
    return r,ledger,check

def write(split,arm):
    dev,w=freeze();cs=dev if split=='development' else w
    if split=='development' and arm=='full_phrase':
        old=read(PREVIOUS/'writing/publication_contract.json');save(ROOT/f'{split}/{arm}.json',old);return
    raw=generate(prompt(arm,cs),ROOT/f'{split}/raw/{arm}')['parsed']['answers']
    assert len(raw)==len(cs) and {x['id'] for x in raw}=={c['id'] for c in cs}
    out=[];ledger=[];checks=[]
    for c in cs:
        a=next(x for x in raw if x['id']==c['id'])
        if arm=='full_phrase':
            from universal_flow import render_answer
            r,l=render_answer(a,c,strict=False);check=inspect_answer(a,r,c)
        else:r,l,check=atomic_render(a,c)
        out.append(r);ledger.extend({'id':c['id'],**x} for x in l);checks.append(check)
    save(ROOT/f'{split}/{arm}.json',{'answers':out,'checks':checks,'fact_ledger':ledger,'arm':arm,'acceptance':False})
    print(split,arm,'formal',sum(x['passed'] for x in checks),'/',len(cs),flush=True)

def review(split,arms):
    dev,w=freeze();cs=dev if split=='development' else w;rows=[];allmapping=[]
    sets={arm:{a['id']:a for a in read(ROOT/f'{split}/{arm}.json')['answers']} for arm in arms}
    for batch in range((len(cs)+3)//4):
        tasks=[];mp=[]
        for c in cs[batch*4:(batch+1)*4]:
            order=sorted(arms,key=lambda a:hashlib.sha256((c['id']+a+'grammar-v15').encode()).hexdigest());vs=[]
            for i,arm in enumerate(order):
                label=chr(65+i);vs.append({'label':label,'copy':client_package(sets[arm][c['id']])});mp.append({'id':c['id'],'label':label,'arm':arm})
            tasks.append({'id':c['id'],'brief':public_contract(c),'variants':vs})
        r=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'{split}/review/raw/google-{batch}')['parsed']['reviews']
        assert len(r)==len(tasks) and {x['id'] for x in r}=={x['id'] for x in tasks}
        mapping={(x['id'],x['label']):x['arm'] for x in mp};allmapping.extend(mp)
        for b in r:
            assert len(b['variants'])==len(arms) and {x['label'] for x in b['variants']}==set(chr(65+i) for i in range(len(arms)))
            for v in b['variants']:
                assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
                assert type(v['hard_fail'])==bool
                rows.append({**v,'id':b['id'],'arm':mapping[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
        print(split,'review',batch,'saved',flush=True)
    groups=[]
    for arm in arms:
        s=[x for x in rows if x['arm']==arm];ck=read(ROOT/f'{split}/{arm}.json')['checks']
        groups.append({'arm':arm,'n':len(s),'mean':round(statistics.mean(x['total'] for x in s),2),'min':min(x['total'] for x in s),
          'critical':sum(x['hard_fail'] for x in s),'preferred':sum(x['preferred'] for x in s),'formal_pass':sum(x['passed'] for x in ck)})
    save(ROOT/f'{split}/review/summary.json',{'groups':groups,'rows':rows,'mapping':allmapping,'acceptance':False,'reviewer':'Google same-family, exploratory'})
    print(groups,flush=True)

def select():
    freeze();groups=read(ROOT/'development/review/summary.json')['groups'];eligible=[g for g in groups if g['arm']!='full_phrase']
    best=sorted(eligible,key=lambda g:(-g['formal_pass'],g['critical'],-g['mean'],g['arm']!='atomic'))[0]
    save(ROOT/'selection.json',{'selected':best['arm'],'evidence':best,'frozen_before_fresh_generation':True,
      'rule':'Formal pass count, then critical flags, then mean, then simplicity; no target score sent to models','independent_acceptance':False})
    print('Selected for W:',best['arm'],flush=True);return best['arm']

def run():
    freeze()
    for arm in ['full_phrase','atomic','atomic_example']:write('development',arm)
    review('development',['full_phrase','atomic','atomic_example'])
    chosen=select()
    for arm in ['full_phrase',chosen]:write('fresh',arm)
    review('fresh',['full_phrase',chosen])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('op',choices=['freeze','run']);a=p.parse_args()
    if a.op=='freeze':freeze();print('V15 protocol and W frozen')
    else:run()
