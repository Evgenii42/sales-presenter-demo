"""An explicitly editor-authored arm, polished by Gemini. Not a raw RAG arm."""
from n8n_editorial import generate,read,save,LAB,ROOT
import json

def run(split,batch):
    dest=ROOT/f'refined/{split}-{batch}.json'
    if dest.exists():return
    seed=read(ROOT/'editorial-seed.json')[split][batch*6:(batch+1)*6]
    path=LAB/'data/briefs.json' if split=='development' else LAB/'iterations/v2/data/validation-briefs.json'
    bs={b['id']:b for b in read(path)['briefs']}
    tasks=[{'id':a['id'],'brief':bs[a['id']]['brief'],'draft':a} for a in seed]
    prompt=('Ты литературный редактор русской клиентской презентации о покупке жилья. '
        'Перед тобой законченная редакторская версия, а не сырой материал для полного переписывания. '
        'Сохрани человеческую сцену и удачные формулировки. Исправь реальную грамматическую ошибку, неясность, '
        'нарушение брифа или лишнее обещание. Не заменяй живые фразы деловыми штампами. '
        'Клиент видит title, text, captions; manager_cue остается у менеджера. '
        'Фразы про видимые объекты не должны становиться гарантией свойств квартиры. '
        'Не превращай рассказ о жизни в список проверок. Не добавляй мебель, помещения, удобства, тишину или экономию времени. '
        'Если подписей несколько, каждая соответствует своему объекту или заданной зоне сравнения. '
        'Не используй букву ё и длинное тире. Соблюдай число слов и подписей. '
        'B01 основан на явно одобренном пользователем вступлении: сохрани три цели покупки и обращение «Представьте». '
        'Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}. '
        'Все ID ровно один раз.\n'+json.dumps(tasks,ensure_ascii=False))
    r=generate(prompt,ROOT/f'refined/raw/{split}-{batch}')
    answers=r['parsed']['answers'];assert len(answers)==len(seed) and {x['id'] for x in answers}=={x['id'] for x in seed}
    save(dest,{'authorship':'Codex editorial rewrite + Gemini 3.8 Flash language edit via n8n account 2','answers':answers})
    print(split,batch,'refined OK',flush=True)

if __name__=='__main__':
    for split in ['development','validation']:
        for batch in range(2):run(split,batch)
        save(ROOT/f'refined/{split}.json',{'authorship':'Codex editorial rewrite + Gemini 3.8 Flash language edit via n8n account 2','not_raw_rag':True,
            'answers':[a for i in range(2) for a in read(ROOT/f'refined/{split}-{i}.json')['answers']]})
