"""Frozen paired generation: Gemini guide vs the same process plus retrieved examples."""
from pathlib import Path
import argparse,json
from n8n_editorial import generate, read, save, LAB, ROOT

GUIDE=(LAB/'iterations/v2/data/writing-guide.txt').read_text(encoding='utf8')+'''

Задача рассказа: покупатель представляет действие в будущей жизни и понимает, почему стоит продолжить выбор. Даже в сцене проверки нужен узнаваемый эпизод, а не перечень проверок. Не превращайте весь рассказ в аудит и не обещайте, что проверяемый результат уже достигнут.
Разделяйте три вещи: бытовое действие, заданное изображением; подтвержденное свойство квартиры; гипотезу, которую еще проверят. Сесть на видимую скамью можно. Обещать колясочную, звукоизоляцию или экономию времени без фактов нельзя. Домашняя сцена не требует выдумывать новый предмет мебели.
Подпись привязана к предмету или зоне, указанным в брифе. Она продолжает историю: действие и его человеческий смысл. Подпись «Здесь гости не мешают работе» не годится без данных о планировке и звукоизоляции. Не назначайте занятия и обязанности по полу.
На общем экране нет служебных инструкций, внутренних меток, суммы бюджета и анкетных ответов. Не повторяйте один вопрос в text и manager_cue. Все вопросы остаются менеджеру, если бриф явно не требует вопроса на экране. Не используйте слово «планы» вместо «планировки», когда смысл неоднозначен.
'''

def tasks(split,mode,batch):
    path=LAB/'data/briefs.json' if split=='development' else LAB/'iterations/v2/data/validation-briefs.json'
    subset=read(path)['briefs'][batch*6:(batch+1)*6]
    contexts={x['brief_id']:x for x in read(LAB/f'iterations/v2/data/{split}-contexts.json')['results']}
    result=[];audit=[]
    for b in subset:
        row={'id':b['id'],'brief':b['brief']}
        chosen=contexts[b['id']]['selected'] if mode=='rag' else []
        if chosen:row['language_examples']=[{'id':x['id'],'sample':x['card']['copy']} for x in chosen]
        audit.append({'brief_id':b['id'],'context_ids':[x['id'] for x in chosen]});result.append(row)
    return result,audit

def run(split,mode,batch):
    target=ROOT/f'{split}/{mode}__1__{batch}.json'
    if target.exists():return print(target.name,'EXISTS',flush=True)
    payload,audit=tasks(split,mode,batch)
    common=('Ты русскоязычный редактор и сценарист личной продажи жилья. Напиши тексты независимых эпизодов по брифам. '
        'Это готовая клиентская презентация с отдельной подсказкой менеджеру. Не рассуждай о процессе написания. '
        'Используй только факты каждого брифа. Примеры нужны для языка и приема, их факты и готовые фразы не копируются. '
        'Пиши по-русски естественно, тепло и конкретно. Встреча уже идет. Не используй букву ё, длинное тире и рекламные клише. '
        'Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}. '
        'Каждый ID ровно один раз; соблюдай ограничения брифа.\nРуководство:\n'+GUIDE+'\nБрифы:\n'+json.dumps(payload,ensure_ascii=False))
    first=generate(common+'\nНапиши законченную первую редакцию.',ROOT/f'{split}/raw/{mode}__1__{batch}_writer')
    final=generate(common+'\nОтредактируй черновики ниже. Сохрани удачное и исправь только реальные слабости. '
        'Проверь бытовую логику, видимые объекты, число комнат, естественность фраз и причинную связь пользы с действием. '
        'Не суши историю. Не добавляй оговорки к каждой фразе. Верни окончательный JSON той же структуры.\nЧерновики:\n'+json.dumps(first['parsed'],ensure_ascii=False),ROOT/f'{split}/raw/{mode}__1__{batch}_editor')
    answers=final['parsed']['answers']
    assert len(answers)==len(payload) and {x['id'] for x in answers}=={x['id'] for x in payload}
    save(target,{'split':split,'mode':mode,'rep':1,'batch':batch,'generator':'Gemini 3.8 Flash via n8n account 2','pipeline':'writer_then_editor','context_audit':audit,'answers':answers})
    print(split,mode,batch,'OK',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--split',default='development');p.add_argument('--modes',default='guide,rag');p.add_argument('--batches',default='0,1');a=p.parse_args()
    for mode in a.modes.split(','):
        for batch in map(int,a.batches.split(',')):run(a.split,mode,batch)
