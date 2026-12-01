"""V10: separate possible life from manipulating its picture at a meeting."""
import argparse,copy,json
from n8n_editorial import LAB,read,save,generate
from voice_v7 import DIRECT
from research_v4 import WRITER_SYSTEM
from minimal_v6 import check

ROOT=LAB/'iterations/v10'
WORLD=('Различай жизнь, которую человек может устроить в квартире, и действия людей на самой встрече. '
 'В бытовом эпизоде персонаж живет в возможной квартире; план на экране лишь помогает понять место этого действия. '
 'Не подменяй занятия в квартире взаимодействием с ее изображением: например, поставить модель на чертеж не означает заниматься моделированием. '
 'Сохраняй возможный характер сцены и все границы подтвержденных фактов. Нельзя добавлять помещение или гарантировать вместимость. '
 'Если нужен переход к каталогу, жизненная задача ведет к проверке, а сама проверка остается понятным следующим шагом. '
 'Для карты и объяснения компании не придумывай физический сюжет ради сюжета.')

def run(model,arm):
    dest=ROOT/f'development/{model}_{arm}.json'
    if dest.exists():return
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs']
    extra='\n'+WORLD if arm in ['world','r1_world'] else ''
    if arm=='r1_world':
        r1=read(LAB/'iterations/v4/reflection/instructions.json')['hypotheses'][0]['instruction']
        extra='\n'+r1+extra+'\nКонкретная задача и следующий шаг брифа приоритетнее общей схемы.'
    prompt=DIRECT+extra+'\nЗадания:\n'+json.dumps([{'id':b['id'],'brief':b['brief']} for b in bs],ensure_ascii=False)
    if model=='gemini':parsed=generate(prompt,ROOT/f'development/raw/{model}_{arm}')['parsed']
    else:
        from local_v9 import call
        parsed=call(prompt,ROOT/f'development/raw/{model}_{arm}',system=WRITER_SYSTEM,temperature=0.7,seed=11)
    answers=copy.deepcopy(parsed['answers']);normalizations=[]
    for a in answers:
        for f in ['title','text','manager_cue']:
            if 'ё' in a[f].lower():normalizations.append({'id':a['id'],'field':f,'operation':'yo to e only'})
            a[f]=a[f].replace('ё','е').replace('Ё','Е')
        a['captions']=[c.replace('ё','е').replace('Ё','Е') for c in a['captions']]
    checks=check(answers,bs)
    save(dest,{'generator':model,'arm':arm,'answers':answers,'formal_checks':checks,'normalizations':normalizations,'acceptance':False})
    print(model,arm,'formal',sum(c['passed'] for c in checks),'/6',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--model',default='gemini');p.add_argument('--arms',default='baseline,world');a=p.parse_args()
    if a.model=='gigachat':
        from local_v9 import server
        with server():
            for arm in a.arms.split(','):run('gigachat',arm)
    else:
        for arm in a.arms.split(','):run('gemini',arm)
