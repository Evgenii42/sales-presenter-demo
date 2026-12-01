"""One further semantic edit using both critics' reasons, without their scores."""
from n8n_editorial import generate,read,save,LAB,ROOT
import json

def run(split,batch):
    dest=ROOT/f'acceptance/{split}-{batch}.json'
    if dest.exists():return
    seed=read(ROOT/f'refined/{split}.json')['answers'][batch*6:(batch+1)*6]
    path=LAB/'data/briefs.json' if split=='development' else LAB/'iterations/v2/data/validation-briefs.json'
    bs={b['id']:b for b in read(path)['briefs']};comments={b['id']:[] for b in seed}
    for p in (ROOT/'refined/reviews').glob(f'{split}-*.json'):
        d=read(p);mapping={(x['brief_id'],x['label']):x['mode'] for x in d['mapping']}
        for row in d['reviews']:
            if row['id'] not in comments:continue
            for v in row['variants']:
                if mapping[row['id'],v['label']]=='refined':comments[row['id']].append(v['reason'])
    assert all(len(v)==2 for v in comments.values()),'Wait for both independent reviews'
    payload=[{'brief':bs[a['id']]['brief'],'copy':a,'editor_comments':comments[a['id']]} for a in seed]
    prompt=('Ты старший русский редактор и сценарист. Доработай готовые эпизоды после двух редакторских разборов. '
        'Сначала проверь, справедливо ли замечание: редактор тоже может ошибиться или требовать не предусмотренного брифом. '
        'Исправляй реальные недостатки. Сохраняй разговорный русский, бытовую сцену и уважение к покупателю. '
        'Не отвечай редакторам и не добавляй объяснение правок. '
        'Начало приглашает представить жизнь, а не обещает преимущества недвижимости. '
        'Если запрос уже известен, в реплике менеджера мягко проверь понимание и уточни только разрешенный параметр. '
        'При сомнении сначала коротко ответь на само сомнение, затем предложи конкретное действие. '
        'Если нужен сценарий жизни, дай действие и небольшое развитие, а не перечень зон. '
        'Подписи привязаны к указанным предметам: из них понятно, что человек делает и зачем. '
        'На реальном плане не объявляй гипотезу уже подтвержденной. Не выдумывай бытовую технику, мебель или характеристики квартиры. '
        'Убирай канцеляризмы вроде «сохраним остальные условия», «данный вариант», «на одной основе», если можно сказать проще. '
        'Клиент видит title, text, captions. Менеджер видит manager_cue. Реплика готова к произнесению, действие готово к выполнению, по брифу. '
        'B01 сохраняет одобренный пользователем смысл: «Представьте, что квартира уже выбрана» и три цели покупки: для себя, близких, сдачи. '
        'По B02 коротко покажи, что общая часть не станет длинной стандартной рекламой. '
        'Соблюдай объемы и число подписей. Не используй букву ё, длинное тире и вопросы в клиентских полях. '
        'Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}.\n'+json.dumps(payload,ensure_ascii=False))
    r=generate(prompt,ROOT/f'acceptance/raw/{split}-{batch}')
    a=r['parsed']['answers'];assert len(a)==len(seed) and {x['id'] for x in a}=={x['id'] for x in seed}
    save(dest,{'authorship':'Codex editorial structure + Gemini edit + two model critiques + Gemini revision','answers':a})
    print('acceptance',split,batch,'OK',flush=True)

if __name__=='__main__':
    for split in ['development','validation']:
        for batch in range(2):run(split,batch)
        save(ROOT/f'acceptance/{split}.json',{'authorship':'Codex editorial structure + Gemini edit + two model critiques + Gemini revision','not_raw_rag':True,
            'answers':[a for i in range(2) for a in read(ROOT/f'acceptance/{split}-{i}.json')['answers']]})
