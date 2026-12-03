"""Local Gemma review, no API credentials or external model calls."""
import argparse, json, pathlib, urllib.request, time

parser = argparse.ArgumentParser()
parser.add_argument('scope', choices=['workspace', 'media'])
parser.add_argument('--endpoint', default='http://127.0.0.1:8094/v1/chat/completions')
parser.add_argument('--followup', action='store_true')
parser.add_argument('--name', default='')
args = parser.parse_args()
root = pathlib.Path(__file__).resolve().parents[1]
source = root / 'outputs/eco-bunino-hugo/static'
dest = root / 'outputs/workspaces-video-2026-12-03'
dest.mkdir(exist_ok=True)
files = {
    'workspace': ['workspaces.js', 'workspace-merge.js', 'workspace-github.js', 'workspace-dashboard.js'],
    'media': ['editor-media-store.js', 'editor-images.js', 'media-playback.js'],
}[args.scope]
editor = (source / 'editor.js').read_text(encoding='utf-8')
if args.scope == 'workspace':
    extract = editor[editor.index('  async function publishGitHub()'):editor.index('  function ', editor.index('  async function publishGitHub()'))]
else:
    extract = editor[editor.index('  function connectPreview()'):editor.index('  function getKey()')]
packet = '\n\n'.join('FILE '+file+'\n'+(source/file).read_text(encoding='utf-8') for file in files)
packet += '\nEDITOR INTEGRATION\n'+extract
packet += '\nDESIGN\n'+(root/'openspec/changes/editor-workspaces-and-video/design.md').read_text(encoding='utf-8')
prompt = '''Проведи строгое ревью реального кода статического прототипа. Не оценивай намерения вместо кода.
Выдай JSON: score_100, findings[{severity,function,problem,fix,test}], limits.
Ищи реальные потери правок, неправильное слияние, гонки, нарушения изоляции, неработающее видео.
Не придумывай проблемы, различай ограничения браузера и дефекты. Не считай тесты доказательством безошибочности.
Графы после слияния проверяет общий validateDoc и RouteGraphModel, рабочие ссылки пока не опубликованы.
IndexedDB и BroadcastChannel находятся в том же origin/профиле браузера; удаленный видеострим между ПК не обещан.
Участники имеют собственный доступ Contents read/write в одном репозитории. PIN только переключает интерфейс.
Известные проверки: изоляция A/B/final, конфликт текста, запрет устаревшей публикации и ref, атомарность 8 файлов,
WebM >1 МБ, IndexedDB после reload, пауза/seek/play в клиенте. APIs в QA замоканы, живая синхронизация пока не выполнялась.
''' + packet
suffix='-'+args.name if args.name else '-followup' if args.followup else ''
if args.followup:
    prior=json.loads((dest/f'{args.scope}-code-gemma.json').read_text(encoding='utf-8'))['response']['choices'][0]['message']['content']
    evidence='''
Проверяем прошлое ревью, не принимай его выводы на веру. Изменения: decode дает понятную ошибку;
ingest копирует вход; новая IMG/VIDEO получает собственный fallback-listener; второй ролик отправляет свой target.
Факты, которые нужно перепроверить по приведенному коду:
1. maps[0] сформирован именно из base array. Test base=[{id:x,text:До}], A=[], B=[{id:x,text:После}] уже проходит и дает конфликт.
2. Коммит имеет parent=snapshot.head, PATCH ref force:false. Изменение любого файла после snapshot.head
делает этот коммит не fast-forward. Тест 422 оставляет все документы неизменными. base_tree сохраняет остальные файлы текущего snapshot.
3. equal([1],["1"]) === false, тесты проходят. Строки canonical кодирует JSON.stringify, кавычки сохраняются.
4. Внешние документы проходят JSON.parse и validateDoc до merge, циклических ссылок там не бывает.
5. Медиа не перезаписывается PUT без sha. На 409/422 идет GET с проверкой SHA/контента и без повторного PUT.
6. transaction.onerror=transaction.onabort уже были в первоначальном коде, сохранение файла awaited до commit черновика.
7. GitHub Contents: ограничение 1MB касается inline content при ЧТЕНИИ, а не общего запрета PUT >1MB.
Реальный WebM >1MB в браузерном QA воспроизводится, сохраняется после reload, pause/seek/play клиентом повторяются.
Ограничения: JSON API в QA замокан; автозвук может блокироваться; тяжелое декодирование выполняется в основном потоке.
Дай самостоятельную оценку обновленного кода и только воспроизводимые дефекты. Если прошлое замечание ошибочно, явно отзови его.
'''
    prompt+='\nПРЕЖНЕЕ РЕВЬЮ\n'+prior+'\nПРОВЕРКА ЗАМЕЧАНИЙ\n'+evidence
    perf=dest/'media-decode-benchmark.json'
    if args.scope=='media' and perf.exists():
        prompt+='\nНОВОЕ ИЗМЕРЕНИЕ\n'+perf.read_text(encoding='utf-8')+'\nВ текущем коде decodeBase64 использует native Uint8Array.fromBase64, fallback - простой цикл вместо callback для каждого байта. Это не worker, остаточная блокировка основного потока указана как ограничение. Не обещаем кадровую точность синхронизации, порог 350 мс - допустимое ограничение демонстрации. Оцени оставшиеся дефекты с учетом реального измерения, не добавляй выдуманных.'
(dest/f'{args.scope}-code{suffix}.prompt.txt').write_text(prompt, encoding='utf-8')
payload={'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}], 'temperature':0.15,'max_tokens':4000}
started=time.time()
request=urllib.request.Request(args.endpoint,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
try:
    with urllib.request.urlopen(request,timeout=240) as response:
        result=json.load(response)
    (dest/f'{args.scope}-code{suffix}-gemma.json').write_text(json.dumps({'model':'gemma4-local-review','elapsed_seconds':round(time.time()-started,2),'response':result},ensure_ascii=False,indent=2),encoding='utf-8')
    print(result['choices'][0]['message']['content'])
except Exception as error:
    (dest/f'{args.scope}-code-error.json').write_text(json.dumps({'error':str(error)},ensure_ascii=False,indent=2),encoding='utf-8')
    raise
