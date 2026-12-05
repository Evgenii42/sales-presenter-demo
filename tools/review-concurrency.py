"""Local Gemma review of deployed collaboration code; no external model calls."""
import argparse, json, pathlib, urllib.request, time

parser=argparse.ArgumentParser()
parser.add_argument('scope',choices=['author','merge'])
args=parser.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
source=root/'outputs/eco-bunino-hugo/static'
out=root/'outputs/concurrency-review-2026-12-05'
out.mkdir(exist_ok=True)
editor=(source/'editor.js').read_text(encoding='utf-8')
if args.scope=='author':
    parts=[editor[:editor.index('  function getKey()')],editor[editor.index('  function modal('):editor.index('  function askText(')],editor[editor.index('  async function publishGitHub()'):editor.index('  function replaceImage()')],editor[editor.index('  if(isManager){\n    try{const saved='):]]
    files=['workspaces.js','editor-media-store.js']
else:
    parts=[]
    files=['workspace-merge.js','workspace-dashboard.js','workspace-github.js','editor-model.js']
packet='\n\n'.join(parts+['FILE '+name+'\n'+(source/name).read_text(encoding='utf-8') for name in files])
prompt='''Ты первый ревьюер реальной реализации v0.27. Локальная Gemma. Пользователь просит полное ревью одновременного изменения проекта несколькими людьми. Не рассматривай будущий Actions/ref план как реализованный: сейчас только final/editor-1/editor-2 в main. Найди воспроизводимые дефекты потери правок, слабую изоляцию, гонки публикации, восстановления и логического слияния. Различай дефект и документированное ограничение. API возвращает immutable commits и может отказать при CAS-конфликте. Разные компьютеры имеют разные browser storage, вкладки одного профиля имеют общий localStorage. Выдай JSON findings[{priority,file_or_function,trigger,actual,expected,verification}], limits. Не хвали код баллами без доказательств, не придумывай API-семантику. Ни тесты, ни твое ревью не меняют реальные рабочие документы.\n\n'''+packet
(out/f'gemma-{args.scope}.prompt.txt').write_text(prompt,encoding='utf-8')
request=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps({'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}],'temperature':0.1,'max_tokens':3800}).encode(),headers={'Content-Type':'application/json'})
started=time.time()
try:
    with urllib.request.urlopen(request,timeout=180) as response:
        result=json.load(response)
    (out/f'gemma-{args.scope}.json').write_text(json.dumps({'model':'gemma4-local-review','elapsed_seconds':round(time.time()-started,2),'response':result},ensure_ascii=False,indent=2),encoding='utf-8')
    print(result['choices'][0]['message']['content'])
except Exception as error:
    (out/f'gemma-{args.scope}-error.json').write_text(json.dumps({'error':str(error)},ensure_ascii=False,indent=2),encoding='utf-8')
    raise
