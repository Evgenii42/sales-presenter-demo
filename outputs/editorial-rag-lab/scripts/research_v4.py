"""V4 research: frozen rubric diagnostics and controlled writing interventions."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import argparse,copy,hashlib,json,statistics
from n8n_editorial import generate,read,save,LAB
from editorial_model import call
from review_gemini_increment import RUBRIC

ROOT=LAB/'iterations/v4';OLD=LAB/'iterations/v3'
MODELS={'deepseek':'togetherai/deepseek-ai/DeepSeek-V4-Pro-0813','glm':'togetherai/zai-org/GLM-5.3-Flash','kimi':'togetherai/moonshotai/Kimi-K3.1-Pro'}
WRITER_SYSTEM=('Ты русский писатель и сценарист, который помогает человеку выбрать жилье. '
 'Пишешь готовый текст для человека, а не отчет редактору. Умеешь рассказывать через небольшие бытовые события. '
 'Точность фактов обязательна. Используй только сообщение; инструменты, файлы и другие сессии запрещены.')
OUTPUT='Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}. Каждый ID ровно один раз.'

def cases():return read(OLD/'fresh-scene-briefs.json')['briefs']
def strip_id(a):return {k:v for k,v in a.items() if k!='id'}

def diagnostic(name):
    target=ROOT/f'judge-diagnostics/{name}.json'
    if target.exists():return name+' diagnostic EXISTS'
    b=cases()[0];old=read(OLD/'fresh/baseline.json')['answers'][0];new=read(OLD/'fresh/candidate.json')['answers'][0]
    tasks=[];mapping=[]
    for bid,vs in [('D01',[('old',old),('new',new)]),('D02',[('new',new),('old',old)]),('D03',[('same',new),('same',new)])]:
        tasks.append({'id':bid,'brief':b['brief'],'variants':[{'label':chr(65+i),'copy':strip_id(a)} for i,(mode,a) in enumerate(vs)]})
        mapping.extend({'id':bid,'label':chr(65+i),'mode':mode} for i,(mode,a) in enumerate(vs))
    # Same item without a competing variant, to measure comparative-context effects.
    tasks.append({'id':'D04','brief':b['brief'],'variants':[{'label':'A','copy':strip_id(new)}]})
    mapping.append({'id':'D04','label':'A','mode':'new'})
    result=call(RUBRIC+'\nНезависимо оцени все задания. Если вариант один, оцени его без выдуманного конкурента.\n'+json.dumps(tasks,ensure_ascii=False),ROOT/f'judge-diagnostics/raw/{name}',MODELS[name],timeout=420)
    reviews=result['parsed']['reviews'];assert {x['id'] for x in reviews}=={'D01','D02','D03','D04'}
    rows=[];mp={(x['id'],x['label']):x['mode'] for x in mapping}
    for row in reviews:
        for v in row['variants']:
            assert len(v['scores'])==6 and all(0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
            rows.append({**v,'id':row['id'],'mode':mp[row['id'],v['label']],'total':sum(v['scores'])})
    byid={r['id']:r for r in reviews};r1=next(r for r in rows if r['id']=='D01' and r['mode']=='new');r2=next(r for r in rows if r['id']=='D02' and r['mode']=='new')
    dup=[r['total'] for r in rows if r['id']=='D03']
    preference=lambda id:next((mp[id,v['label']] for v in byid[id]['variants'] if v['label']==byid[id]['preferred']),'tie')
    save(target,{'reviewer':MODELS[name],'mapping':mapping,'reviews':reviews,'rows':rows,'new_score_order_difference':abs(r1['total']-r2['total']),
        'preference_consistent_on_swap':preference('D01')==preference('D02'),'identical_copy_score_gap':abs(dup[0]-dup[1]),'identical_copy_tied':byid['D03']['preferred']=='tie'})
    return name+' diagnostic OK'

CONTRASTS=[
 {'problem':'Пустое описание вместо действия','before':'Удобное пространство для ваших повседневных занятий.','after':'Вы достаете пряжу, а начатый вчера шарф уже ждет продолжения.','transfer':'Действие и незавершенное дело дают сцену; шарф, пряжа и мебель не переносятся в новый бриф.'},
 {'problem':'Метка называет предмет без пользы','before':'Скамья у двери.','after':'Переобуться сидя после долгой прогулки.','transfer':'Польза вытекает из видимого предмета, а не из оценочного слова.'},
 {'problem':'Недоказанное свойство','before':'Вы можете работать в полной тишине, пока дома играют дети.','after':'Пока вы заканчиваете звонок, в другой комнате уже раскладывают игру.','transfer':'Два одновременных действия не доказывают звукоизоляцию.'},
 {'problem':'Смена цели без разрешения','before':'Вы будущий инвестор: квартира будет дорожать.','after':'Сначала примерим квартиру к вашей жизни сейчас. Возможный переезд обсудим отдельно.','transfer':'Дополнительный сценарий не подменяет сегодняшнюю цель и не обещает доход.'}
]

def tasks():
    ctx={x['id']:x['selected'] for x in read(OLD/'fresh/contexts.json')}
    return [{'id':b['id'],'brief':b['brief'],'contract':b['contract'],'language_examples':ctx[b['id']]} for b in cases()]

COMMON=('Ты пишешь готовые клиентские сцены встречи о выборе жилья. Это рассказ человеку, а не описание устройства презентации. '
 'В title одна живая мысль; text показывает событие, небольшое развитие и смысл для человека. '
 'В captions короткие действия, привязанные к видимым объектам в порядке visible_anchors. '
 'В manager_cue одна готовая реплика или действие, как требует бриф. Вопросы остаются менеджеру. '
 'Не приписывай продукту мебель, помещения, тишину и экономические результаты. '
 'Бытовая деталь допустима, если не становится новой характеристикой квартиры. '
 'Не объясняй клиенту, что это учебный тест. Не используй букву ё и длинное тире. Соблюдай ограничения брифа. '+OUTPUT)

def validate(a):
    assert len(a)==4 and {x['id'] for x in a}=={b['id'] for b in cases()}
    bs={b['id']:b for b in cases()}
    for x in a:
        b=bs[x['id']];s=json.dumps(x,ensure_ascii=False)
        assert len(x['text'].split())<=b['text_limit'] and len(x['captions'])==b['caption_count']
        assert 'ё' not in s.lower() and '—' not in s and '–' not in s

def contrast():
    dest=ROOT/'development/contrast.json'
    if dest.exists():return
    p=COMMON+'\nКонтрастные примеры языка. Переноси прием, а не факты и предметы:\n'+json.dumps(CONTRASTS,ensure_ascii=False)+'\nЗадания:\n'+json.dumps(tasks(),ensure_ascii=False)
    result=generate(p,ROOT/'development/raw/contrast-writer')
    a=result['parsed']['answers'];validate(a);save(dest,{'arm':'contrast','generator':'Gemini 3.8 Flash via n8n','answers':a})
    print('contrast OK',flush=True)

def alternatives():
    dest=ROOT/'development/alternatives.json'
    if dest.exists():return
    p=(COMMON+'\nДля каждого задания создай ТРИ самостоятельных варианта с разным ходом сцены. Не переставляй слова в одной версии. '
      'Первый через последовательность действий, второй через небольшое столкновение разных занятий, третий через обращение «Представьте». '
      'Не добавляй драму, тревогу, конфликт людей и неизвестные факты. '
      'Вместо обычной структуры ответа верни JSON {"cases":[{"id":"...","variants":[{"label":"1","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}]}. '
      'Для каждого ID ровно три варианта с метками 1,2,3.\n'+json.dumps(tasks(),ensure_ascii=False))
    r=generate(p,ROOT/'development/raw/alternatives')
    assert {x['id'] for x in r['parsed']['cases']}=={b['id'] for b in cases()}
    for row in r['parsed']['cases']:assert len(row['variants'])==3
    save(dest,r['parsed']);print('alternatives OK',flush=True)

def select():
    dest=ROOT/'development/selected.json'
    if dest.exists():return
    variants=read(ROOT/'development/alternatives.json')
    p=('Выбери лучший готовый вариант каждого эпизода по брифу. Нужны естественный русский, правдоподобное развитие, польза клиенту, '
       'соблюдение фактов и связь подписи с объектом. Не редактируй и не оценивай баллами. '
       'Верни JSON {"selections":[{"id":"...","selected_label":"1","reason":"точное основание"}]}.\n'+json.dumps({'tasks':tasks(),'drafts':variants},ensure_ascii=False))
    r=call(p,ROOT/'development/raw/select','togetherai/zai-org/GLM-5.3-Flash')
    byid={x['id']:x for x in variants['cases']};a=[]
    for x in r['parsed']['selections']:
        v=next(v for v in byid[x['id']]['variants'] if v['label']==x['selected_label']);a.append({'id':x['id'],**{k:z for k,z in v.items() if k!='label'}})
    validate(a);save(dest,{'arm':'selected','generator':'Gemini 3.8 Flash via n8n; GLM selects one of three unchanged drafts','selections':r['parsed']['selections'],'answers':a});print('selected OK',flush=True)

def kimi():
    dest=ROOT/'development/kimi_writer.json'
    if dest.exists():return
    r=call(COMMON+'\n'+json.dumps(tasks(),ensure_ascii=False),ROOT/'development/raw/kimi_writer',MODELS['kimi'],timeout=420,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];validate(a);save(dest,{'arm':'kimi_writer','generator':MODELS['kimi'],'answers':a});print('kimi_writer OK',flush=True)

def deepseek_writer():
    dest=ROOT/'development/deepseek_writer.json'
    if dest.exists():return
    r=call(COMMON+'\n'+json.dumps(tasks(),ensure_ascii=False),ROOT/'development/raw/deepseek_writer',MODELS['deepseek'],timeout=420,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];validate(a);save(dest,{'arm':'deepseek_writer','generator':MODELS['deepseek'],'answers':a});print('deepseek_writer OK',flush=True)

def spoken_atomic():
    dest=ROOT/'development/spoken_atomic.json'
    if dest.exists():return
    result=[]
    for b in tasks():
        prompt=('Напиши по-русски, как внимательный менеджер рассказывал бы человеку о его будущем вечере. '
          'Обращайся к покупателю на вы, а не рассказывай о нем как о постороннем. '
          'Сначала произнеси реплику про себя, затем оставь на экране сам рассказ: начало, действие, маленькое продолжение. '
          'Представляем возможную жизнь, не обещаем неизвестные свойства квартиры. '
          'Не добавляй мебель и технику, которых нет в брифе. '
          'В клиентских полях title, text и captions не используй слова и формы: пространство, комфорт, удобно, ритм, мешать, сценарий, кадр, сохранить, проверить, вариант. '
          'Эти слова часто подменяют действие. Вместо них назови, что человек сможет сделать и зачем ему это. '
          'Не заканчивай моралью или общим рекламным выводом. '
          'Каждая подпись относится к своему видимому объекту в порядке visible_anchors; это действие с понятным смыслом, а не название предмета. '
          'Реплика manager_cue остается у менеджера и может содержать рабочие слова; она отвечает следующему шагу брифа. '
          'Соблюдай объем. Не используй букву ё и длинное тире. '+OUTPUT+'\n'+json.dumps({'id':b['id'],'brief':b['brief'],'contract':b['contract']},ensure_ascii=False))
        r=generate(prompt,ROOT/f'development/raw/spoken_atomic-{b["id"]}')
        assert len(r['parsed']['answers'])==1 and r['parsed']['answers'][0]['id']==b['id']
        result.extend(r['parsed']['answers'])
        print('spoken atomic',b['id'],'OK',flush=True)
    validate(result);save(dest,{'arm':'spoken_atomic','generator':'Gemini 3.8 Flash via n8n','changes':['one brief per request','spoken second-person narration','lexical constraints'],'answers':result})

def patch_based():
    dest=ROOT/'development/patch_based.json'
    if dest.exists():return
    current=read(OLD/'fresh/candidate.json')['answers']
    payload={'tasks':tasks(),'current':current}
    critique=call('Проверь готовые тексты по брифам как редактор смысла и языка. '
      'Назови только конкретные недостатки, из-за которых сцена теряет пользу или естественность. '
      'Для каждого замечания процитируй ровно тот фрагмент, который нужно заменить, и поясни почему. '
      'Не требуй новых фактов и не навязывай свое предпочтение без основания. '
      'Верни JSON {"issues":[{"id":"...","field":"text","quote":"точная подстрока","problem":"...","brief_evidence":"..."}]}. '
      'Для подписи field имеет вид captions.0, для заголовка title, для реплики manager_cue. Допустим пустой список.\n'+json.dumps(payload,ensure_ascii=False),ROOT/'development/raw/patch-critique',MODELS['deepseek'],timeout=420)['parsed']
    prompt=('Ты русский редактор. Исправь только обоснованные проблемы текущих текстов. '
      'Не переписывай все ради другой интонации. Спорное замечание сверь с брифом и можешь отклонить. '
      'Предложи точечные замены: before должна быть точной уникальной подстрокой текущего поля. '
      'Не добавляй мебель, тишину, удобства или данные о квартире. Сохраняй бытовой рассказ и пользу. '
      'Не используй букву ё и длинное тире. Соблюдай объемы брифов. '
      'Верни только JSON {"patches":[{"id":"...","field":"text","before":"...","after":"...","reason":"..."}],"rejected_comments":["..."]}. '
      'Для подписи field имеет вид captions.0; допустимые остальные поля title, text, manager_cue.\n'+json.dumps({**payload,'critique':critique},ensure_ascii=False))
    proposed=generate(prompt,ROOT/'development/raw/patch-editor')['parsed']
    result=copy.deepcopy(current);byid={a['id']:a for a in result};applied=[]
    for p in proposed['patches']:
        a=byid[p['id']];field=p['field']
        assert field in ['title','text','manager_cue'] or (field.startswith('captions.') and field.split('.')[1].isdigit())
        if field.startswith('captions.'):
            index=int(field.split('.')[1]);old=a['captions'][index]
        else:old=a[field]
        assert p['before'] and old.count(p['before'])==1,'Patch is not unique in current field'
        new=old.replace(p['before'],p['after'],1)
        if field.startswith('captions.'):a['captions'][index]=new
        else:a[field]=new
        applied.append(p)
    validate(result);save(dest,{'arm':'patch_based','generator':'Gemini 3.8 Flash via n8n; DeepSeek critique; exact string patches','applied_patches':applied,'rejected_comments':proposed.get('rejected_comments',[]),'answers':result});print('patch_based OK',flush=True)

def extra_writer(name):
    models={'glm_full_writer':'togetherai/zai-org/GLM-5.3','minimax_writer':'togetherai/MiniMaxAI/MiniMax-M3','qwen_plus_writer':'togetherai/Qwen/Qwen3.6-Plus','gpt_oss_writer':'togetherai/openai/gpt-oss-120b'}
    dest=ROOT/f'development/{name}.json'
    if dest.exists():return
    r=call(COMMON+'\n'+json.dumps(tasks(),ensure_ascii=False),ROOT/f'development/raw/{name}',models[name],timeout=480,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];validate(a);save(dest,{'arm':name,'generator':models[name],'answers':a});print(name,'OK',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('op',choices=['diagnostic','contrast','alternatives','select','kimi','deepseek_writer','spoken_atomic','patch_based','extra_writers','more_writers']);a=p.parse_args()
    if a.op=='diagnostic':
        with ThreadPoolExecutor(max_workers=2) as pool:
            for f in as_completed([pool.submit(diagnostic,name) for name in MODELS]):print(f.result(),flush=True)
    elif a.op=='contrast':contrast()
    elif a.op=='alternatives':alternatives()
    elif a.op=='select':select()
    elif a.op=='kimi':kimi()
    elif a.op=='deepseek_writer':deepseek_writer()
    elif a.op=='spoken_atomic':spoken_atomic()
    elif a.op=='patch_based':patch_based()
    elif a.op=='extra_writers':
        with ThreadPoolExecutor(max_workers=2) as pool:
            for f in as_completed([pool.submit(extra_writer,name) for name in ['glm_full_writer','minimax_writer']]):f.result()
    elif a.op=='more_writers':
        with ThreadPoolExecutor(max_workers=2) as pool:
            for f in as_completed([pool.submit(extra_writer,name) for name in ['qwen_plus_writer','gpt_oss_writer']]):
                try:f.result()
                except Exception as error:print(type(error).__name__,str(error),flush=True)
