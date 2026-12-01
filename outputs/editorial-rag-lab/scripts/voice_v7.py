"""V7: isolate customer address, then test a lighter writing brief and authors.

Development L has already been reviewed. No acceptance claim on this set.
"""
import argparse,copy,json
from concurrent.futures import ThreadPoolExecutor,as_completed
from n8n_editorial import LAB,read,save
from editorial_model import call
from research_v4 import COMMON,OUTPUT,WRITER_SYSTEM,MODELS
from minimal_v6 import check

ROOT=LAB/'iterations/v7'
AUTHORS={'kimi':'togetherai/moonshotai/Kimi-K3.1-Pro',
 'muse':'togetherai/meta-models/Muse-Spark-Open-816B-A42B',
 'beam':'togetherai/reflection/Beam-1.0-501B-A23B'}
ADDRESS=('Обращайся к клиенту на вы там, где он участник события. '
 'Если покупают близкому или для сдачи, сохраняй именно его роль и самостоятельность будущего жильца. '
 'Не заставляй покупателя жить в квартире арендатора. Человеку не рассказывают о нем в третьем лице.')
DIRECT=('Напиши короткий русский текст, который внимательный менеджер покажет и произнесет человеку на встрече о жилье. '
 'Начинай с понятной человеку ситуации, доведи ее до следующего действия. '
 'Жизненный эпизод расскажи через действия людей. Если тема карта, компания или выбор квартиры, объясни смысл для человека прямо, без выдуманного бытового эпизода. '
 'Обращайся на вы, соблюдая роль покупателя и самостоятельность будущего жильца. '
 'Подпись связывает видимый объект, действие и его смысл. Пиши естественно, как говорят вслух. '
 'Используй все существенные факты и ограничения задания. Вопросы и служебные действия остаются в manager_cue. '
 'Не используй букву ё и длинное тире. '+OUTPUT)

def briefs(split):
    p=LAB/'iterations/v5/validation-briefs.json' if split=='development' else ROOT/'validation-briefs.json'
    return read(p)['briefs']

def prompt(arm,bs):
    payload=[{'id':b['id'],'brief':b['brief']} for b in bs]
    if arm=='address_isolated':
        r1=read(LAB/'iterations/v4/reflection/instructions.json')['hypotheses'][0]['instruction']
        payload=[{'id':b['id'],'format':b['format'],'brief':b['brief']} for b in bs]
        body=(COMMON+'\nПриоритет типа брифа: если нужен рассказ о компании, объяснение или переход к подбору, выполняй именно эту задачу. '
          'Не навязывай ей сцену перемещения по комнатам. Правило о помещении применяется только к изображению плана; '
          'для карты и панели компании подпись относится к указанной части сравнения. Не добавляй вопросы, которых не требует бриф. '
          '\nДополнительная инструкция R1:\n'+r1+'\nБрифы:\n'+json.dumps(payload,ensure_ascii=False))
        return body+'\n'+ADDRESS
    if arm=='address_only':
        r1=read(LAB/'iterations/v4/reflection/instructions.json')['hypotheses'][0]['instruction']
        body=COMMON+'\n'+r1+'\nТип брифа и его следующий шаг имеют приоритет над общей схемой. Не надо строить семейную сцену для карты или компании.\n'+ADDRESS
    else:body=DIRECT
    return body+'\nЗадания:\n'+json.dumps(payload,ensure_ascii=False)

def run(arm,split):
    dest=ROOT/f'{split}/{arm}.json'
    if dest.exists():return arm+' EXISTS'
    model=AUTHORS['kimi' if arm in ['address_only','address_isolated','direct_kimi'] else arm.replace('direct_','')]
    bs=briefs(split)
    try:
        raw=call(prompt(arm,bs),ROOT/f'{split}/raw/{arm}',model,timeout=540,system=WRITER_SYSTEM)
    except Exception as e:
        save(ROOT/f'{split}/{arm}-failure.json',{'model':model,'error':str(e),'quality_result':False})
        return arm+' UNAVAILABLE/INVALID (raw retained)'
    answers=copy.deepcopy(raw['parsed']['answers']);normalizations=[]
    for a in answers:
        for f in ['title','text','manager_cue']:
            if 'ё' in a[f].lower():normalizations.append({'id':a['id'],'field':f,'operation':'yo to e only'})
            a[f]=a[f].replace('ё','е').replace('Ё','Е')
        a['captions']=[c.replace('ё','е').replace('Ё','Е') for c in a['captions']]
    checks=check(answers,bs)
    save(dest,{'generator':model,'arm':arm,'answers':answers,'formal_checks':checks,'normalizations':normalizations})
    return arm+' formal '+str(sum(c['passed'] for c in checks))+'/'+str(len(bs))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--arms',default='address_only,direct_kimi,direct_muse,direct_beam');p.add_argument('--split',default='development');a=p.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for f in as_completed([pool.submit(run,x,a.split) for x in a.arms.split(',')]):print(f.result(),flush=True)
