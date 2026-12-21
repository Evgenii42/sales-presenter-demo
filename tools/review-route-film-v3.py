"""Text-only first review through the user's local Gemma service."""
import json,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3'
OUT=ROOT/'outputs/route-film-v3-2026-12-18'
story=json.loads((SRC/'storyboard.json').read_text(encoding='utf-8'))
prompt='Проведи строгое ревью сценария клиентского ролика о дорогах из Эко Бунино. Это текстовое ревью, изображения и готовое видео ты не видишь. Пользователь просит ускорить прежний 60-секундный ролик, добавить фотографии узнаваемых зданий, Кремль, ВДНХ, вокзалы и все четыре основных аэропорта Москвы. Новый вариант 44 секунды, пять глав, время на карточке только между станциями метро; у аэропортов отдельно назван дальнейший транспорт. Менеджер может поставить на паузу в своем окне, у клиента никаких органов управления. Оцени ясность, честность обещаний и читаемость по количеству текста. Дай блокеры и конкретные правки, без юридических выводов и без выдуманной проверки фактов. Укажи, что потребует визуальной проверки. Не требуй показать всю транспортную сеть или еще десятки мест. Числа и источники проверены отдельно. Сценарий:\n'+json.dumps(story,ensure_ascii=False)
body={'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}],'temperature':0.2,'max_tokens':2200}
(OUT/'gemma-film-request.json').write_text(json.dumps(body,ensure_ascii=False,indent=2),encoding='utf-8')
req=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
with urllib.request.urlopen(req,timeout=240) as r:data=json.load(r)
(OUT/'gemma-film-response.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
text=data['choices'][0]['message']['content']
(OUT/'gemma-film-review.md').write_text('# Gemma: текстовое ревью\n\n'+text+'\n',encoding='utf-8')
print(text)
