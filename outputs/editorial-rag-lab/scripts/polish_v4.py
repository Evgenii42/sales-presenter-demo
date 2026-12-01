import json
from n8n_editorial import generate,read,save
from research_v4 import ROOT,tasks,OUTPUT,validate

def run():
    dest=ROOT/'development/kimi_polished.json'
    if dest.exists():return
    current=read(ROOT/'development/kimi_writer.json')['answers'];comments={a['id']:[] for a in current}
    # Only development comments; held-out briefs never enter this editing stage.
    for p in (ROOT/'development/wave2').glob('*.json'):
        if p.name=='summary.json':continue
        d=read(p);mp={(x['brief_id'],x['label']):x['arm'] for x in d['mapping']}
        for row in d['reviews']:
            for v in row['variants']:
                if mp[row['id'],v['label']]=='kimi_writer':comments[row['id']].append(v['reason'])
    payload={'tasks':tasks(),'drafts':current,'editor_comments':comments}
    instruction=(ROOT/'compact-edit.txt').read_text('utf8')
    prompt=('Ты русский редактор. Сохрани удачные сцены, исправь реальные замечания и сократи избыточное. '
       'Замечание рецензента не считается истиной: проверь его по брифу. Нельзя потерять важный факт или изменить цель покупки. '
       'Не добавляй мебель и свойства квартиры. Не используй букву ё и длинное тире. '+OUTPUT+'\nПравила:\n'+instruction+'\n'+json.dumps(payload,ensure_ascii=False))
    r=generate(prompt,ROOT/'development/raw/kimi_polished');a=r['parsed']['answers'];validate(a)
    save(dest,{'arm':'kimi_polished','generator':'Kimi K3.1 Pro draft; Gemini 3.8 Flash compact edit via n8n','recipe':'compact-edit.txt','development_feedback_used':True,'answers':a})
    print('kimi_polished OK',flush=True)

if __name__=='__main__':run()
