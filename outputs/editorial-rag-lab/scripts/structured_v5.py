"""Separate customer copy, scene anchors, and manager notes. Preserve raw responses."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import argparse,copy,json,re
from n8n_editorial import generate,read,save,LAB
from editorial_model import call
from research_v4 import COMMON,WRITER_SYSTEM,MODELS

ROOT=LAB/'iterations/v5';V4=LAB/'iterations/v4'
ANCHORS={'K01':['self_life','relative_life','tenant_arrival'],'K02':['teen_room','adult_room','kitchen_table'],'K03':['weekday_transport','weekend_car'],'K04':['empty_home','furnished_example'],'K05':['map','floorplan','purchase_steps'],'K06':['bike_place','passage']}
PREFERRED=next(c for c in read(LAB/'data/corpus.json')['cards'] if c['id']=='PR13')

def briefs(split):
    bs=read(V4/'validation-briefs.json' if split=='development' else ROOT/'validation-briefs.json')['briefs']
    return [{**b,'anchors':b.get('anchors') or ANCHORS[b['id']],
             'goal_status':b.get('goal_status') or ('unknown' if b['id']=='K01' else 'known_or_not_opening')} for b in bs]

def preferred_matches(b):
    return b['format']=='opening' and b.get('goal_status')=='unknown' and b['text_limit']>=len(PREFERRED['example'].split())

def clean(s):return s.replace('ё','е').replace('Ё','Е')

INSTRUCTION='''Ты русский автор сцен встречи о покупке жилья. Помоги человеку представить свою жизнь и сделать следующий выбор.
Пиши по его задаче: начало, компания, подтверждение известного, жизненная сцена или переход. Не превращай все типы в прогулку по комнатам.
Раздели содержание:
1. client: только то, что человек читает. Никаких описаний менеджера, анкеты, кнопок, плашек, переключения режима и служебных заметок. Названия сегментов не выводятся. Обращение на вы подходит покупателю для себя; для близкого или сдачи показывай того, кто будет жить.
2. captions: сначала определи предмет, действие, пользу и основание; затем напиши клиентскую подпись. В тексте подписи не повторяй имя предмета как техническую метку «Комната: ...». Используй действие и человеческий смысл. anchor_id остается в данных и не попадает в надпись.
3. manager.say: готовая короткая реплика для произнесения. Вопросы только здесь. Не повторяй анкету. manager.notes: отдельные рабочие проверки, не часть реплики и не клиентский текст.
Для пользы назови механизм: что именно позволяет сделать указанная вещь или план. Не заменяй его словами «комфорт», «пространство», «все удобно» и «не мешают».
Пример приема: отдельное показанное место для уроков позволяет не освобождать обеденный стол к ужину. Это пример логики, а не факт для переноса в другой бриф.
Сохраняй правдоподобную сцену с действием и маленьким продолжением. Без рекламного вывода в конце. Если назначение комнаты не выбрано, не назначай его окончательно. Не обещай тишину, близкий адрес, сроки, мебель, доход и готовность квартиры без факта. Изображение не подтверждает комплектацию лота.
Соблюдай объем и количество подписей каждого брифа. Не используй букву ё и длинное тире.
Верни только JSON {"scenes":[{"id":"...","client":{"title":"...","text":"...","captions":[{"anchor_id":"...","action":"...","value":"...","support":"короткая точная цитата брифа","text":"готовая подпись"}]},"manager":{"say":"готовая реплика","notes":["рабочая проверка"]}}]}.
Все ID один раз. У каждой подписи один разрешенный anchor_id, по одному на каждый якорь в заданном порядке. Не выдумывай координаты. Поле support цитирует сам бриф, а не внешние знания.
'''

def normalize(raw,bs):
    byid={b['id']:b for b in bs};assert len(raw['scenes'])==len(bs) and {x['id'] for x in raw['scenes']}==set(byid)
    answers=[];checks=[];reuse=[]
    for s in raw['scenes']:
        b=byid[s['id']];c=s['client'];caps=c['captions']
        assert [x['anchor_id'] for x in caps]==b['anchors']
        a={'id':s['id'],'title':clean(c['title']),'text':clean(c['text']),'captions':[clean(x['text']) for x in caps],'manager_cue':clean(s['manager']['say'])}
        if preferred_matches(b):
            a['text']=PREFERRED['example'];reuse.append({'id':s['id'],'source':'PR13','field':'text','status':'user_preferred_not_final','why':'Unknown goal; same three purposes; word limit permits exact preferred passage'})
        public=' '.join([a['title'],a['text'],*a['captions']]);alltext=public+' '+a['manager_cue']
        field_checks={'words':len(a['text'].split())<=b['text_limit'],'captions':len(a['captions'])==b['caption_count'],
            'caption_words':b.get('caption_limit') is None or all(len(x.split())<=b['caption_limit'] for x in a['captions']),
            'typography':'ё' not in alltext.lower() and '—' not in alltext and '–' not in alltext,
            'no_service_words':re.search(r'анкета|плашк|сегмент|менеджер|интерфейс|кадр',public,re.I) is None,
            'evidence_quotes':all(x['support'].strip() and x['support'].strip() in b['brief'] for x in caps),
            'no_questions_in_public':'?' not in public}
        checks.append({'id':a['id'],'checks':field_checks,'passed':all(field_checks.values())});answers.append(a)
    return answers,checks,reuse

def run(split,writer):
    dest=ROOT/f'{split}/{writer}.json'
    if dest.exists():return
    bs=briefs(split);payload=[{'id':b['id'],'format':b['format'],'brief':b['brief'],'allowed_anchor_ids':b['anchors']} for b in bs]
    prompt=INSTRUCTION+'\n'+json.dumps(payload,ensure_ascii=False)
    stem=ROOT/f'{split}/raw/{writer}'
    r=generate(prompt,stem) if writer=='gemini' else call(prompt,stem,MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)
    raw=r['parsed'];answers,checks,reuse=normalize(raw,bs)
    if not all(x['passed'] for x in checks):
        # One structural repair, using deterministic diagnostics rather than scores.
        repair=INSTRUCTION+'\nИсправь только нарушения структуры и ограничений, указанные ниже. Поле support должно дословно присутствовать в брифе. Не меняй правильный смысл.\n'+json.dumps({'tasks':payload,'drafts':raw,'diagnostics':checks},ensure_ascii=False)
        repaired=generate(repair,stem.with_name(stem.name+'-structural-repair')) if writer=='gemini' else call(repair,stem.with_name(stem.name+'-structural-repair'),MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)
        raw=repaired['parsed'];answers,checks,reuse=normalize(raw,bs)
    save(dest,{'writer':writer,'pipeline':'structured client/anchors/manager; conditional preferred-copy reuse; deterministic normalization','answers':answers,'formal_checks':checks,'reused_preferred_copy':reuse,'structured_scenes':raw['scenes'],'coordinates_verified':False})
    print(split,writer,sum(x['passed'] for x in checks),'/',len(checks),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--split',default='development');p.add_argument('--writer',choices=['gemini','kimi','both'],default='both');a=p.parse_args()
    if a.writer=='both':
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(run,a.split,'kimi');run(a.split,'gemini');future.result()
    else:run(a.split,a.writer)
