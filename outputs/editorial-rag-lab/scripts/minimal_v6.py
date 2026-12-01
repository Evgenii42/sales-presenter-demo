"""R1 draft, external location-specific critique, bounded native-language edits."""
from pathlib import Path
import argparse,copy,json
from n8n_editorial import read,save,generate,LAB
from editorial_model import call
from research_v4 import COMMON,WRITER_SYSTEM,MODELS

ROOT=LAB/'iterations/v6';V4=LAB/'iterations/v4';V5=LAB/'iterations/v5'

def briefs(split):return read(V5/'validation-briefs.json' if split=='development' else ROOT/'validation-briefs.json')['briefs']

def check(a,bs):
    assert len(a)==6 and {x['id'] for x in a}=={b['id'] for b in bs};byid={b['id']:b for b in bs};checks=[]
    for x in a:
        b=byid[x['id']];s=json.dumps(x,ensure_ascii=False)
        c={'words':len(x['text'].split())<=b['text_limit'],'captions':len(x['captions'])==b['caption_count'],'caption_words':b.get('caption_limit') is None or all(len(y.split())<=b['caption_limit'] for y in x['captions']),'typography':'ё' not in s.lower() and '—' not in s and '–' not in s}
        checks.append({'id':x['id'],'checks':c,'passed':all(c.values())})
    return checks

def draft(split):
    dest=ROOT/f'{split}/baseline.json'
    if dest.exists():return read(dest)['answers']
    bs=briefs(split)
    if split=='development':a=read(V5/'validation/previous_r1.json')['answers']
    else:
        instruction=next(h['instruction'] for h in read(V4/'reflection/instructions.json')['hypotheses'] if h['id']=='R1')
        p=(COMMON+'\nПриоритет типа брифа: рассказ о компании, объяснение и переход не превращаются в прогулку по комнатам. '
           'Правило о помещении применяется к плану, для карты и панели компании подпись относится к указанной части сравнения. '
           'Не добавляй вопросы, которых не требует бриф.\nИнструкция R1:\n'+instruction+'\n'+json.dumps([{'id':b['id'],'format':b['format'],'brief':b['brief']} for b in bs],ensure_ascii=False))
        a=call(p,ROOT/f'{split}/raw/baseline',MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)['parsed']['answers']
    save(dest,{'generator':MODELS['kimi'],'pipeline':'R1 before minimal editing','answers':a,'formal_checks':check(a,bs)});return a

def run(split):
    dest=ROOT/f'{split}/candidate.json'
    if dest.exists():return
    bs=briefs(split);current=draft(split);payload={'briefs':[{k:b[k] for k in ['id','format','brief']} for b in bs],'drafts':current}
    critique_prompt=('Ты редактор фактов и русского языка. Проверь готовые эпизоды по брифам. '
       'Сохраняй удачные предметные действия: они важнее гладкого рекламного вывода. '
       'Укажи только реальные проблемы, которые можно исправить точечной заменой: неточная цель, подмена ключевого термина, '
       'неестественная фраза, лишний повтор, лишняя служебная информация клиенту, длинная реплика, нарушение фактов. '
       'Не требуй выдумывать размеры, мебель, время или преимущества. Не объявляй обычную бытовую деталь свойством квартиры. '
       'Не меняй «встречаться поблизости» на «переехать поблизости» и время дороги на километры. '
       'Нельзя считать нарушение дозволенного объема просто тем, что текст близок к лимиту. '
       'Для каждого замечания дай точную подстроку, основание и рекомендуемое направление исправления. Без оценок и без переписывания всего текста. '
       'Верни JSON {"issues":[{"id":"...","field":"text","quote":"точная подстрока","problem":"...","brief_evidence":"...","direction":"..."}]}. '
       'Поля: title, text, captions.0 и так далее, manager_cue. Допустим пустой список.\n'+json.dumps(payload,ensure_ascii=False))
    critique=generate(critique_prompt,ROOT/f'{split}/raw/critique')['parsed']
    learned=('Сохрани термины цели и фактов: адреса, реальные планировки, условия покупки, самостоятельная жизнь, время или расстояние ровно по брифу. '
       'Избавься от фраз вроде «выделим вашу задачу», «опоры для выбора», «видеться рядом», если они звучат неестественно. '
       'Не заменяй живую деталь общим выводом. '
       'Короткая реплика о компании обычно до 12 слов. Для подтверждения известного допустима более полная фраза с одним недостающим вопросом. '
       'Клиенту не рассказывают, как менеджер нажимает элементы и ставит отметки. '
       'В подписях сохраняй единый грамматический прием и связь с заданным изображением.')
    p=('Ты русский литературный редактор. Доработай черновик по точным замечаниям. '
       'Замечание может быть неверным: сверь его с брифом и отклони, если не обосновано. '
       'Нужно несколько минимальных замен, а не полное переписывание. Не удаляй удачные детали и человеческое событие. '
       'Не вводи новые утверждения о квартире. Соблюдай ограничения, не используй букву ё и длинное тире. '
       +learned+'\nПредложи не более пяти замен на эпизод. before точно и уникально встречается в текущем поле. '
       'Обычно замени до 15 слов, а готовую реплику manager_cue при необходимости можно заменить целиком. '
       'Верни только JSON {"patches":[{"id":"...","field":"text","before":"...","after":"...","reason":"..."}],"rejected_comments":["..."]}. '
       'Для подписи field имеет вид captions.0. Остальные поля title, text, manager_cue.\n'+json.dumps({**payload,'critique':critique},ensure_ascii=False))
    r=call(p,ROOT/f'{split}/raw/edits',MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)['parsed']
    a=copy.deepcopy(current);byid={x['id']:x for x in a};applied=[];identifier_repairs=[]
    for patch in r['patches']:
        if patch['id'] not in byid:
            # Some models use a case ID followed by a patch number. Repair only
            # this unambiguous suffix; the exact span is still checked below.
            base,sep,suffix=patch['id'].rpartition('-')
            assert sep and suffix.isdigit() and base in byid,'Unknown case ID'
            identifier_repairs.append({'before':patch['id'],'after':base,'reason':'Numeric patch suffix; exact replacement span still required; raw response retained'})
            patch=copy.deepcopy(patch);patch['id']=base
        x=byid[patch['id']];field=patch['field']
        assert field in ['title','text','manager_cue'] or (field.startswith('captions.') and field.split('.')[1].isdigit())
        old=x['captions'][int(field.split('.')[1])] if field.startswith('captions.') else x[field]
        assert patch['before'] and old.count(patch['before'])==1,'Patch must match one current span'
        new=old.replace(patch['before'],patch['after'],1)
        if field.startswith('captions.'):x['captions'][int(field.split('.')[1])]=new
        else:x[field]=new
        applied.append(patch)
    checks=check(a,bs)
    save(dest,{'generator':'Kimi R1 draft + Gemini critique via n8n + Kimi bounded editing','answers':a,'formal_checks':checks,'applied_patches':applied,'identifier_repairs':identifier_repairs,'rejected_comments':r.get('rejected_comments',[])})
    print(split,'minimal edits',len(applied),'formal',sum(x['passed'] for x in checks),'/6',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--split',default='development');a=p.parse_args();run(a.split)
