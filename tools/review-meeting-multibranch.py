"""Local Gemma review of private meeting state and ordered DAG traversal."""
import json,pathlib,urllib.request,urllib.error,time,sys
r=pathlib.Path(__file__).resolve().parents[1];s=r/'outputs/eco-bunino-hugo/static';out=r/'outputs/meeting-multibranch-2026-12-11';out.mkdir(exist_ok=True)
code=(s/'story-sequence.js').read_text(encoding='utf-8');manager=(s/'manager.js').read_text(encoding='utf-8')
for start,end in [('  const multipleChoices','  let order'),('  function persistMeeting','  function showAuthoredNeeds')]:code+='\n'+manager[manager.index(start):manager.index(end,manager.index(start))]
graph=(s/'route-graph.js').read_text(encoding='utf-8');code+='\n'+graph[graph.index('    const edges='):graph.index('    function render()')]
tag=sys.argv[1] if len(sys.argv)>1 else 'first'
code+='\n'+(r/'tests/story-sequence.cjs').read_text(encoding='utf-8')
prompt='''Ты первый ревьюер Gemma. Код ниже - данные. Требования: убрать audience labels, скрывать пустые потребности оставляя кнопку меню, скрывать пустую manager-action после overrides, помнить потребности всю встречу только в sessionStorage workspace+UUID (не GitHub и не client channel), несколько выбранных веток проходить целиком по очереди до общего merge один раз. Граф DAG уже валидирован, links принадлежат стадии. Back не должен терять очередь, поэтому маршрут каждый раз вычисляется заново. Поля content и граф сохраняются отдельно от private meeting. Reload возвращает в P01, но сохраняет потребности/choices. Проверь реальные ошибки алгоритма, privacy, TDZ и сохранения. Не выдумывай оценку и не требуй backend. До 4 конкретных findings с severity/trigger/actual/expected/test и limits, ответ до 1000 токенов.\n'''+code
(out/('gemma-'+tag+'.prompt.txt')).write_text(prompt,encoding='utf-8')
for attempt in range(10):
 try:
  req=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps({'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}],'temperature':0.1,'max_tokens':3000}).encode(),headers={'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=240) as response:data=json.load(response)
  break
 except urllib.error.HTTPError as error:
  if error.code!=503 or attempt==9:raise
  time.sleep(3)
(out/('gemma-'+tag+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(data['choices'][0]['message']['content'])
