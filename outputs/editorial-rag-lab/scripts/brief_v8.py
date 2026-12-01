"""V8: separate working instructions from the material for a client-facing writer."""
import copy,json
from concurrent.futures import ThreadPoolExecutor
from n8n_editorial import LAB,read,save,generate
from editorial_model import call
from research_v4 import OUTPUT,WRITER_SYSTEM,MODELS
from minimal_v6 import check

ROOT=LAB/'iterations/v8'
COMPILE=('Преобразуй рабочие брифы в краткий материал для автора клиентского рассказа. Не пиши сам рассказ. '
 'Ничего не придумывай и не меняй цель. Раздели факты, неизвестные условия, изображение и требуемое продолжение разговора. '
 'Каждый подтвержденный факт сопроводь точной цитатой support из исходного брифа. '
 'Служебные установки не должны становиться фразами клиента: например, самостоятельность показывается действием и сохранением решения за человеком, '
 'а не назидательным объяснением, что он самостоятелен. Сохрани все существенные ограничения в отдельном поле boundaries. '
 'Не требуй выдумывать сюжет для темы условий покупки или маршрута. В scene_material только возможные действия, которые следуют из брифа. '
 'Сохрани порядок изображений, количество подписей, точные пределы слов и задачу реплики менеджера. '
 'Верни JSON {"briefs":[{"id":"...","customer_role":"...","reader_task":"...","facts":[{"fact":"...","support":"..."}],'
 '"unknowns":["..."],"visual_anchors":["..."],"scene_material":"...","next_spoken_step":"...",'
 '"boundaries":["..."],"text_limit":50,"caption_count":2,"caption_limit":10}]}.' )
WRITE=('Перед тобой материал к короткому клиентскому рассказу на встрече о жилье. Напиши его по-русски так, чтобы можно было сразу показать и прочитать вслух. '
 'Обращайся к покупателю на вы с учетом его роли. Представляем возможную жизнь, не обещаем неизвестных свойств. '
 'Если это бытовая сцена, пусть действие развивается и помогает человеку узнать свою задачу. Для компании и карты достаточно ясного объяснения пользы и следующего шага. '
 'Рабочие указания, границы и неизвестные условия определяют точность, но не должны превращаться в декларацию о правилах встречи. '
 'Назови неизвестное лишь там, где без него смысл станет ложным. Подпись связывает конкретный объект с действием и смыслом. '
 'manager_cue содержит только готовую реплику менеджера, а не инструкцию "спросите" или "скажите". '
 'Вопросы оставь в manager_cue. Сохрани порядок визуальных точек и ограничения объема. Без буквы ё и длинного тире. '+OUTPUT)

def main():
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs']
    dest=ROOT/'development/compiled.json'
    if dest.exists():compiled=read(dest)
    else:
        compiled=generate(COMPILE+'\n'+json.dumps(bs,ensure_ascii=False),ROOT/'development/raw/compiler')['parsed']
        assert {b['id'] for b in compiled['briefs']}=={b['id'] for b in bs}
        source={b['id']:b for b in bs}
        for b in compiled['briefs']:
            s=source[b['id']]
            assert b['text_limit']==s['text_limit'] and b['caption_count']==s['caption_count'] and b['caption_limit']==s['caption_limit']
            assert len(b['visual_anchors'])==s['caption_count']
            assert all(f['support'].strip() and f['support'] in s['brief'] for f in b['facts'])
        save(dest,compiled)
    payload=copy.deepcopy(compiled)
    # Quotations are retained for audit, but not needed by the prose writer.
    for b in payload['briefs']:b['facts']=[x['fact'] for x in b['facts']]
    prompt=WRITE+'\n'+json.dumps(payload,ensure_ascii=False)
    def write(name):
        dest=ROOT/f'development/{name}.json'
        if dest.exists():return
        r=generate(prompt,ROOT/f'development/raw/{name}') if name=='gemini' else call(prompt,ROOT/f'development/raw/{name}',MODELS['kimi'],timeout=540,system=WRITER_SYSTEM)
        answers=copy.deepcopy(r['parsed']['answers']);normalizations=[]
        for a in answers:
            for f in ['title','text','manager_cue']:
                if 'ё' in a[f].lower():normalizations.append({'id':a['id'],'field':f,'operation':'yo to e only'})
                a[f]=a[f].replace('ё','е').replace('Ё','Е')
            a['captions']=[c.replace('ё','е').replace('Ё','Е') for c in a['captions']]
        checks=check(answers,bs)
        save(dest,{'generator':name,'pipeline':'Gemini brief compiler, then independent prose pass; no acceptance feedback','answers':answers,'formal_checks':checks,'normalizations':normalizations})
        print(name,'formal',sum(x['passed'] for x in checks),'/6',flush=True)
    with ThreadPoolExecutor(max_workers=1) as pool:
        future=pool.submit(write,'kimi');write('gemini');future.result()

if __name__=='__main__':main()
