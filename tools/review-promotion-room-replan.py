"""Local text review of the exact promotion tool and technical room-tour recovery plan."""
import json, pathlib, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/promote-evgenii-2026-12-20'; OUT.mkdir(parents=True,exist_ok=True)
studio=ROOT.parent/'Самолет - видеостудия/12-one-room-life'
prompt='''Ты первый текстовый ревьюер Gemma. Не оценивай визуальное качество и не давай баллы.
Два независимых решения root. A: пользователь прямо разрешил копировать полный актуальный evgeniiz в main. Требуется точная копия source JSON из frozen ref, сохранить все media, графы, baseline и чужие refs, без force. Скрипт ниже. Найди блокирующие ошибки потери данных и race.
B: пользователь вновь прямо поручил закончить однокомнатный пилот. Две прошлые попытки завершились технически до MRQ: shell/path escaping и импорт Paper2D без Slate. Никаких нативных кадров еще нет. Новый технический replan не меняет сценарий/рисунок/риск и сохраняет старый ledger. Предлагается ordinary Editor + ExecutePythonScript по доказанному рабочему r4, чистая копия проекта, точные хэши, один импорт+reload+61-frame MRQ check, без новых генераций. После проверки контакта root решит про полный пилот. Не предлагай заново гонять художественное ревью или скрывать прошлые попытки.
Назови конкретные блокеры отдельно A/B, либо напиши блокеров по тексту не найдено. Все заявления проверяет root отдельными тестами.
PROMOTION CODE:\n'''+(ROOT/'tools/promote-evgenii-main.py').read_text('utf-8')+'\nTECHNICAL REPLAN:\n'+(studio/'REPLAN_FOR_FULL_FILM.md').read_text('utf-8-sig')
payload={'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}], 'temperature':0.1,'max_tokens':2200}
(OUT/'gemma-request.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),'utf-8')
req=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
try:
    with urllib.request.urlopen(req,timeout=240) as r: response=r.read()
    (OUT/'gemma-response.json').write_bytes(response)
    print(json.loads(response)['choices'][0]['message']['content'])
except Exception as e:
    (OUT/'gemma-error.txt').write_text(str(e),'utf-8'); raise
