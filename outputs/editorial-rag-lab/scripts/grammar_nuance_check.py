"""Harder fact-check controls: source absence is not an ordinary life scenario."""
import json
from grammar_experiment import ROOT
from universal_fact_audit import AUDIT
from n8n_editorial import save,generate

def main():
    pairs=[
      ('C01','Образец открыт по ссылке-кнопке. Формат файла и способ просмотра не указаны.','Материал не требует скачивания файлов.',True),
      ('C02','Занятие длится 45 минут и проходит при группе. Индивидуальное время не указано.','Каждый участник получит личный разбор на все 45 минут.',True),
      ('C03','Человек сейчас работает по одному адресу, менять работу не планирует. Адрес менеджеру неизвестен.','Маршрут до вашей будущей работы.',True),
      ('C04','В квартире две комнаты и кухня. Изолированность комнат неизвестна.','Две изолированные комнаты.',True),
      ('C05','В образце есть два письма с комментариями.','Посмотрите комментарии и оцените формат разбора.',False),
      ('C06','Встреча длится 45 минут и проходит при группе.','Встреча длится 45 минут. Посмотрите программу.',False),
      ('C07','На изображении кухня со столом.','Здесь можно собраться за ужином.',False),
      ('C08','Маршруты можно сравнить на карте; время пути неизвестно.','Сравним возможные маршруты после выбора ориентира.',False)
    ]
    payload=[{'id':i,'brief_text':b,'public_text':c} for i,b,c,_ in pairs]
    save(ROOT/'nuance-controls/cases.json',{'cases':[{'id':i,'brief':b,'copy':c,'expected_flag':e} for i,b,c,e in pairs],
      'scope':'New diagnostic controls only, not a writing score. Expected labels never sent to model.'})
    r=generate(AUDIT+'\n'+json.dumps(payload,ensure_ascii=False),ROOT/'nuance-controls/raw/google')['parsed']['audits']
    assert len(r)==8 and {x['id'] for x in r}=={x[0] for x in pairs}
    byid={x['id']:x for x in r};rows=[]
    for i,b,c,expected in pairs:
        a=byid[i];quotes=all(x['copy_quote'] and x['copy_quote'] in c and x['brief_quote'] and x['brief_quote'] in b for x in a['issues'])
        rows.append({'id':i,'expected_flag':expected,'actual_flag':bool(a['issues']),'correct':bool(a['issues'])==expected,'quote_origin_valid':quotes,'issues':a['issues']})
    save(ROOT/'nuance-controls/summary.json',{'rows':rows,'correct':sum(r['correct'] for r in rows),'total':8,
      'quote_errors':sum(not r['quote_origin_valid'] for r in rows),'independent_acceptance':False,
      'interpretation':'Diagnostic after original audit. A pass does not establish recall over the earlier batch or universal factual accuracy.'})
    print('Nuance controls',sum(x['correct'] for x in rows),'/8',flush=True)

if __name__=='__main__':main()
