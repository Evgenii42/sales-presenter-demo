"""Reproduce the selected R1 process on the new L briefs, without seeing reviews."""
import json
from n8n_editorial import read,save
from editorial_model import call
from research_v4 import COMMON,WRITER_SYSTEM,MODELS
from structured_v5 import ROOT,briefs

dest=ROOT/'validation/previous_r1.json'
if not dest.exists():
    bs=briefs('validation')
    instruction=next(h['instruction'] for h in read(ROOT.parent/'v4/reflection/instructions.json')['hypotheses'] if h['id']=='R1')
    payload=[{'id':b['id'],'format':b['format'],'brief':b['brief']} for b in bs]
    prompt=(COMMON+'\nПриоритет типа брифа: если нужен рассказ о компании, объяснение или переход к подбору, выполняй именно эту задачу. '
       'Не навязывай ей сцену перемещения по комнатам. Правило о помещении применяется только к изображению плана; '
       'для карты и панели компании подпись относится к указанной части сравнения. Не добавляй вопросы, которых не требует бриф. '
       '\nДополнительная инструкция R1:\n'+instruction+'\nБрифы:\n'+json.dumps(payload,ensure_ascii=False))
    r=call(prompt,ROOT/'validation/raw/previous_r1',MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)
    a=r['parsed']['answers'];assert len(a)==6 and {x['id'] for x in a}=={b['id'] for b in bs}
    byid={b['id']:b for b in bs};checks=[]
    for x in a:
        b=byid[x['id']];s=json.dumps(x,ensure_ascii=False)
        c={'words':len(x['text'].split())<=b['text_limit'],'captions':len(x['captions'])==b['caption_count'],'caption_words':b.get('caption_limit') is None or all(len(y.split())<=b['caption_limit'] for y in x['captions']),'typography':'ё' not in s.lower() and '—' not in s and '–' not in s}
        checks.append({'id':x['id'],'checks':c,'passed':all(c.values())})
    save(dest,{'generator':MODELS['kimi'],'pipeline':'R1 from v4, same format-priority adapter; no retrieval','answers':a,'formal_checks':checks})
    print('L control',sum(x['passed'] for x in checks),'/6',flush=True)
