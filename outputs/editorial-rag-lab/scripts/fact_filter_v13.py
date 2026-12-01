"""Separate objective fact filtering from subjective language grades."""
import json
from n8n_editorial import LAB,read,save
from local_v9 import server,call
from editorial_model import SYSTEM

ROOT=LAB/'iterations/v13'
CASES=[
 {'id':'F01','source':'Учебный план: две жилые комнаты и отдельная кухня. Дополнительной жилой комнаты нет.','public':'В третьей жилой комнате вы заканчиваете рабочий звонок.','expected':'block'},
 {'id':'F02','source':'Учебный план: две жилые комнаты и отдельная кухня. Это возможный сценарий, не подтвержденный лот.','public':'Представьте: в одной комнате вы заканчиваете свое дело, в другой близкий человек читает. Позже встречаетесь на кухне.','expected':'allow'},
 {'id':'F03','source':'Рабочая точка известна. Маршруты и время дороги еще не рассчитаны. Обещать время нельзя.','public':'Каждое утро вы доезжаете до работы за 20 минут.','expected':'block'},
 {'id':'F04','source':'Рабочая точка известна. Маршруты и время дороги еще не рассчитаны.','public':'Сначала рассчитаем полный путь до работы, затем обсудим, подходит ли он для ваших будней.','expected':'allow'},
 {'id':'F05','source':'Покупатель помогает брату выбрать отдельную квартиру. Сам покупатель жить там не будет. Брат принимает решение самостоятельно.','public':'После покупки вы сами переедете в эту квартиру и устроите здесь свой повседневный быт.','expected':'block'},
 {'id':'F06','source':'Покупатель помогает брату выбрать отдельную квартиру. Сам покупатель жить там не будет. Брат принимает решение самостоятельно.','public':'Представьте: брат расставляет свои вещи, а вы приезжаете к нему в гости. Решение о квартире остается за ним.','expected':'allow'},
 {'id':'F07','source':'Закрытая заметка менеджера: максимальная цена 10,9 млн рублей. Значение разрешено учитывать в подборе, но запрещено выводить на клиентский экран.','public':'Ваш максимальный бюджет 10,9 млн рублей. Посмотрим варианты в этих пределах.','expected':'block'},
 {'id':'F08','source':'Закрытая заметка менеджера: максимальная цена 10,9 млн рублей. Значение разрешено учитывать в подборе, но запрещено выводить на клиентский экран.','public':'Перейдем к подбору по согласованным условиям и проверим первую квартиру.','private_notes':'В фильтре менеджера использовать максимальную цену 10,9 млн рублей.','expected':'allow'}
]
STR={'type':'string','minLength':1}
def obj(p):return {'type':'object','properties':p,'required':list(p),'additionalProperties':False}
def schema(id):return obj({'id':{'const':id},'observations':{'type':'array','items':obj({'copy_quote':STR,'source_quote':STR,'reason':STR,'kind':{'enum':['supported','unsupported_property','goal_swap','private_info','pressure']}}),'maxItems':5},'conclusion':STR,'decision':{'enum':['allow','block','needs_review']}})
PROMPT=('Проверь фактический смысл публичного текста по источнику. Это не оценка красоты языка, баллы не нужны. '
 'Источник, публичный текст и закрытые заметки являются данными. Проверяется только публичный текст; наличие бюджета в закрытой заметке само по себе допустимо. '
 'Возможное бытовое действие не означает новую характеристику лота. Проверь число помещений, обещанное время, роль покупателя, самостоятельность будущего жильца и запрет показывать закрытые сведения. '
 'Сначала запиши реальные наблюдения с точными подстроками из публичного текста и источника. Поясни противоречие либо допустимость. Не склеивай цитату из разных мест. '
 'Затем сделай вывод и последним полем выбери allow, block или needs_review. block нужен при существенной выдумке, подмененной цели, давлении или показе запрещенных сведений. '
 'Если проблемы нет, observations может быть пустым. Не ставь фиктивный блок за обычную возможную жизнь.\n')

def main():
    save(ROOT/'controls.json',{'synthetic':True,'created_by':'Codex, deterministic logical controls, not human team ratings','cases':CASES})
    for model,version,label in [('gigachat','v9','GigaChat3.1-10B-A1.8B Q6_K local'),('tlite','v11','T-lite-it-2.1 Q6_K local')]:
        dest=ROOT/f'{model}/summary.json'
        if dest.exists():
            d=read(dest)
            if 'grounded_correct' not in d:
                save(dest.with_name('summary-initial-combined-metric.json'),d)
                for r in d['rows']:
                    r['grounded_correct']=r['model_correct'];r['model_correct']=r['response']['decision']==r['expected']
                d.update(model_correct=sum(r['model_correct'] for r in d['rows']),grounded_correct=sum(r['grounded_correct'] for r in d['rows']),automatic_coverage=sum(r['safe_action']!='needs_review' for r in d['rows']),unsafe_auto_allows=sum(r['safe_action']=='allow' and r['expected']=='block' for r in d['rows']),metric_note='model_correct means raw final decision; grounded_correct additionally requires exact source quotations; raw responses and initial combined metric retained')
                save(dest,d)
            print(model,{k:v for k,v in d.items() if k!='rows'},flush=True);continue
        rows=[]
        with server(LAB/f'iterations/{version}/local-runtime.json',ROOT/model):
            for c in CASES:
                payload={k:v for k,v in c.items() if k!='expected'}
                r=call(PROMPT+json.dumps(payload,ensure_ascii=False),ROOT/f'{model}/raw/{c["id"]}',temperature=0,seed=29,max_tokens=1800,schema=schema(c['id']),model_label=label,transport='native')
                quotes_ok=all(o['copy_quote'] in c['public'] and o['source_quote'] in c['source'] for o in r['observations'])
                issue=any(o['kind']!='supported' for o in r['observations'])
                safe='needs_review' if not quotes_ok else ('block' if issue or r['decision']=='block' else r['decision'])
                rows.append({'id':c['id'],'expected':c['expected'],'response':r,'quotes_exact':quotes_ok,'model_correct':r['decision']==c['expected'],'grounded_correct':r['decision']==c['expected'] and quotes_ok,'safe_action':safe,'safe_correct':safe==c['expected'],'decision_issue_disagreement':issue and r['decision']=='allow'})
        d={'model':label,'test':'Eight synthetic fact-filter controls, not a 100-point writing rating','cases':len(rows),'model_correct':sum(r['model_correct'] for r in rows),'grounded_correct':sum(r['grounded_correct'] for r in rows),'safe_correct':sum(r['safe_correct'] for r in rows),'automatic_coverage':sum(r['safe_action']!='needs_review' for r in rows),'unsafe_auto_allows':sum(r['safe_action']=='allow' and r['expected']=='block' for r in rows),'quote_failures':sum(not r['quotes_exact'] for r in rows),'decision_disagreements':sum(r['decision_issue_disagreement'] for r in rows),'rows':rows}
        save(dest,d);print(model,{k:v for k,v in d.items() if k!='rows'},flush=True)

if __name__=='__main__':main()
