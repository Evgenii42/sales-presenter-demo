"""Generate the frozen held-out control and selected writer before reading acceptance feedback."""
import argparse,json,urllib.parse,urllib.request
from n8n_editorial import generate,read,save,LAB
from editorial_model import call
from research_v4 import ROOT,COMMON,OUTPUT,WRITER_SYSTEM,MODELS
from gemini_increment import GUIDE

BS=read(ROOT/'validation-briefs.json')['briefs'];F=ROOT/'validation'

def check(a):
    assert len(a)==6 and {x['id'] for x in a}=={b['id'] for b in BS}
    byid={b['id']:b for b in BS};rows=[]
    for x in a:
        b=byid[x['id']];s=json.dumps(x,ensure_ascii=False)
        c={'words':len(x['text'].split())<=b['text_limit'],'captions':len(x['captions'])==b['caption_count'],
          'caption_words':b.get('caption_limit') is None or all(len(y.split())<=b['caption_limit'] for y in x['captions']),
          'typography':'ё' not in s.lower() and '—' not in s and '–' not in s,'encoding':'\ufffd' not in s}
        rows.append({'id':x['id'],'words':len(x['text'].split()),'checks':c,'passed':all(c.values())})
    return rows

def baseline():
    dest=F/'baseline.json'
    if dest.exists():return
    payload=[{'id':b['id'],'brief':b['brief']} for b in BS]
    p=('Ты пишешь русские клиентские тексты встречи о выборе жилья. Используй только факты каждого брифа. '
       'Клиент читает title, text, captions; manager_cue только у менеджера. Встреча уже идет. '
       'Не используй букву ё и длинное тире. Соблюдай ограничения. '+OUTPUT+'\nРуководство:\n'+GUIDE+'\n'+json.dumps(payload,ensure_ascii=False))
    first=generate(p,F/'raw/baseline-writer')
    r=generate(p+'\nОтредактируй черновики: убери неточный смысл, грамматические ошибки, неподтвержденные свойства, бытовые несуразности и подписи без пользы. Не суши историю.\n'+json.dumps(first['parsed'],ensure_ascii=False),F/'raw/baseline-editor')
    a=r['parsed']['answers'];checks=check(a);save(dest,{'generator':'Gemini 3.8 Flash via n8n','pipeline':'previous writer/editor process','answers':a,'formal_checks':checks});print('Validation control',sum(x['passed'] for x in checks),'/6',flush=True)

def candidate():
    dest=F/'candidate.json'
    if dest.exists():return
    instruction=next(h['instruction'] for h in read(ROOT/'reflection/instructions.json')['hypotheses'] if h['id']=='R1')
    payload=[{'id':b['id'],'format':b['format'],'brief':b['brief']} for b in BS]
    p=(COMMON+'\nПриоритет типа брифа: если нужен рассказ о компании, объяснение или переход к подбору, выполняй именно эту задачу. '
       'Не навязывай ей сцену перемещения по комнатам. Правило о помещении применяется только к изображению плана; '
       'для карты и панели компании подпись относится к указанной части сравнения. Не добавляй вопросы, которых не требует бриф. '
       '\nДополнительная инструкция R1:\n'+instruction+'\nБрифы:\n'+json.dumps(payload,ensure_ascii=False))
    r=call(p,F/'raw/candidate',MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];checks=check(a);save(dest,{'generator':MODELS['kimi'],'pipeline':'reflect_r1_kimi; format priority; no retrieval','answers':a,'formal_checks':checks});print('Validation candidate',sum(x['passed'] for x in checks),'/6',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['baseline','candidate']);a=p.parse_args();baseline() if a.operation=='baseline' else candidate()
