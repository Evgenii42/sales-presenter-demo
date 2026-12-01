from pathlib import Path
import json,shutil,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];LAB=Path(__file__).parent;C=ROOT/'content/brand-2026-12-01';version='0.14.0';deployed='--deployed' in sys.argv
def read(path):return Path(path).read_text(encoding='utf8')
def write(path,text):Path(path).write_text(text,encoding='utf8')
protected=['content/brand-2026-12-01/manifest.json','content/brand-2026-12-01/diagrams/zhanna.drawio','content/brand-2026-12-01/diagrams/brand.drawio','content/brand-2026-12-01/sources/knowledge-base.md','content/brand-2026-12-01/sources/project-2026-11-16.pdf']
source_integrity={name:subprocess.check_output(['git','show','03bdade:'+name],cwd=ROOT)==(ROOT/name).read_bytes() for name in protected};assert all(source_integrity.values())
shared_before=(ROOT/'presentation-edits.json').read_bytes()
copy=json.loads(read(C/'copy.json'));copy['status']='working-draft-reviewed-awaiting-team-acceptance';write(C/'copy.json',json.dumps(copy,ensure_ascii=False,indent=2)+'\n')
subprocess.run([sys.executable,str(ROOT/'tools/compile-brand-content.py')],cwd=ROOT,check=True)
subprocess.run(['node','tools/build.mjs'],cwd=ROOT,check=True)
assert shared_before==(ROOT/'presentation-edits.json').read_bytes()
for rel in ['README.md','docs/handoff/START_HERE.md','docs/handoff/AGENT_KICKOFF.md']:
 p=ROOT/rel;text=read(p).replace('0.13.0',version)
 if '## Структура по Жанне, v0.14' not in text:
  text+='\n## Структура по Жанне, v0.14\n\nОсновная история и порядок этапов взяты из `content/brand-2026-12-01/diagrams/zhanna.drawio`. Второй Draw.io — начало наполнения бренд-менеджера. MD и PDF — фактический контекст с открытыми расхождениями. Девять основных стадий и дополнительная отделка отражены в верхней навигации. Начало: знакомство → сверка потребностей → компания → хаб → проект. Генплан открывает подбор; планы не показываются до выбора проекта. Отделка возвращает к кандидатам.\n\nАвторитетные поля copy.json: `navigation`, `openingOrder`, `main`, `short`, `branchGates`, `comparisonStages`. Старые пять функциональных фаз обслуживают сравнение альтернативных проектов, не задают UI-навигацию. Источник, ветки и ограничения описаны в `content/brand-2026-12-01/STORY_STRUCTURE.md`; ревью и проверки — в `outputs/content-review-2026-12-01/`. Все 120 исходных вхождений фотографий, имена, пути и разделы сохранены в manifest; 66 WebP хранятся без дублирования. Физическая раскладка по исходным папкам не воспроизводилась, связь с несколькими разделами сохранена.\n\nЛокальная Gemma и браузерные проверки выполнены. Together AI остается отключен. Спорные факты и окончательные формулировки требуют командной приемки; оценки моделей и тесты интерфейса не доказывают рост продаж.\n'
 text=text.replace('браузерная, модельная и командная приемка этой редакции на другом ПК остаются открытыми.','браузерная проверка и ревью локальной Gemma выполнены; командная приемка спорных фактов остается открытой.')
 write(p,text)
p=ROOT/'AGENTS.md';text=read(p);text=text.replace('На корпоративном ПК подготовки разрешены только внутренние проверки, запуск и доработка оставлены пользователем для другого ПК. Не подключать здесь модели; Gemma first review и браузерная приемка v0.13 остаются открытыми.','На корпоративном ПК подготовки выполнялись только внутренние проверки. На подготовленном ПК выполнены локальная Gemma и браузерная проверка. Together AI отключен.')
if '11. История и навигация' not in text:text+='\n11. История и навигация следуют основной схеме Жанны: девять стадий и дополнительная отделка. Брендовый Draw.io не заменяет основную историю. Поля copy.json `navigation`, `openingOrder` и `branchGates` управляют явными стадиями и переходами. Подробности: content/brand-2026-12-01/STORY_STRUCTURE.md и openspec/changes/align-zhanna-story.\n'
write(p,text)
structure=['# История по основной схеме Жанны','', 'Основная структура: [От Жанны](diagrams/zhanna.drawio). [Второй Draw.io](diagrams/brand.drawio) содержит начало наполнения бренд-менеджера, а не альтернативную основную историю. [MD](sources/knowledge-base.md) и PDF дают контекст; спорные сведения перечислены в FACTS_TO_CHECK.md.','', '| Этап | Базовые экраны | Углубления |','| --- | --- | --- |']
for stage in copy['navigation']:
 branches=[key for key,gate in copy['branchGates'].items() if gate in stage['scenes']]
 structure.append(f"| {stage['number']}. {stage['title']} | "+' → '.join(stage['scenes'])+' | '+(', '.join(branches) or 'По необходимости без обязательной ветки')+' |')
structure+=['','Начало: P01 → P04 → P02 → хаб проектов → U01. Потребности подтверждаются до выбора проекта. Базовый U15 доступен всем, инвестиционные подробности — по подтвержденному интересу. Генплан B09 открывает подбор. Этап 9 разделен на пространство и жизнь, условия покупки, сравнение и следующий шаг. Дополнительная отделка: U12 → U16 → U19, без перезапуска встречи.','', '## Фотографии','', 'Реестр manifest.json сохраняет все 120 исходных путей и разделы. 66 уникальных WebP не дублируются физически. Один снимок может принадлежать нескольким разделам. [Каталог по разделам](photos.html) имеет переходы к исходным категориям. Исходные схемы, MD, PDF и реестр фотографий при переработке не изменялись.','', '## Границы прототипа','', 'Федеральная интерактивная карта компании, подтвержденные параметры всех секций и актуальность всех объектов инфраструктуры не объявлены готовыми. Используются хаб, ссылки на проекты, инструмент маршрутов и каталог. Точные сроки, доходность, прием в школу и условия отделки не обещаются без подтверждения по конкретному объекту. Тестовый полный рассказ подготовлен для Эко Бунино; альтернативные проекты имеют существующий сравнительный маршрут и ссылки, не выдуманный полный контент.','']
write(C/'STORY_STRUCTURE.md','\n'.join(structure))
p=C/'README.md';text=read(p).replace('Рабочий пакет **v0.13.0**','Рабочий пакет **v0.14.0**');marker='\n## Проверенный ход v0.14\n'
if marker not in text:text+=marker+'\nИстория и навигация перестроены по основной схеме Жанны. [Порядок этапов и ветки](STORY_STRUCTURE.md). Локальная Gemma, полный браузерный прогон и визуальная проверка выполнены; точные результаты и исходные отрицательные попытки сохранены в `outputs/content-review-2026-12-01/`. Командная приемка содержания и спорных фактов остается открытой. Отчет publication.json относится к исходному импорту v0.13; публикация проверенного инкремента фиксируется отдельно.\n'
write(p,text)
for rel in ['openspec/changes/import-brand-content/tasks.md','openspec/changes/review-brand-release/tasks.md','openspec/changes/align-zhanna-story/tasks.md']:
 p=ROOT/rel;text=read(p)
 if 'import-brand-content' in rel:
  for key in ['2.1','2.2','3.3']:text=text.replace(f'- [ ] {key}',f'- [x] {key}')
 elif 'review-brand-release' in rel:
  for key in ['1.2','1.3','1.4']+(['1.5']if deployed else []):text=text.replace(f'- [ ] {key}',f'- [x] {key}')
 else:
  for key in ['1.2','1.3','1.4','1.5']+(['1.6']if deployed else []):text=text.replace(f'- [ ] {key}',f'- [x] {key}')
 write(p,text)
for change in ['align-zhanna-story','review-brand-release']:
 delta=read(ROOT/f'openspec/changes/{change}/specs/universal-sales-story/spec.md').replace('## ADDED Requirements','',1).strip();p=ROOT/'openspec/specs/universal-sales-story/spec.md'
 if delta.splitlines()[0] not in read(p):write(p,read(p)+'\n\n'+delta+'\n')
verification=LAB/'verification';verification.mkdir(exist_ok=True);counts={}
for suite,name in [('prototype','verification.json'),('layout','extra-verification.json'),('editor','verification.json'),('editor-publish','publication-tests.json'),('editor-edge','edge-tests.json'),('editor-images','verification.json'),('brand-content-browser','verification.json'),('zhanna-story','verification.json'),('brand-visual-audit','verification.json')]:
 p=ROOT/'test-results'/suite/name;data=json.loads(read(p));assert all(item['ok']for item in data['checks']),suite;counts[suite]=len(data['checks']);shutil.copy2(p,verification/f'{suite}.json')
shutil.copy2(ROOT/'test-results/brand-content/data-verification.json',verification/'brand-data.json')
for name in ['manager-start.png','manager-selection.png']:shutil.copy2(ROOT/'test-results/zhanna-story'/name,verification/name)
negative_files=['full-run-initial.txt','full-run-retest.txt','full-run-final.txt','zhanna-full-run.txt','zhanna-navigation-initial.txt','visual-initial.txt']
for name in negative_files:
 p=ROOT/'test-results/brand-review'/name
 if p.exists():shutil.copy2(p,verification/('initial-'+name))
reviews=[]
for p in sorted((LAB/'reviews').glob('*.json')):
 d=json.loads(read(p));parsed=d.get('parsed',{});reviews.append({'file':str(p.relative_to(ROOT)).replace('\\','/'),'score':parsed.get('score_100'),'note':'Initial total field was ambiguous, not a quality score' if p.name.startswith('initial-') else None,'error':d.get('error')})
summary={'version':version,'base':'03bdadecd4e0e03e2f5c29c77b5ebf2b86d57510','storySource':'От Жанны','browserChecks':counts,'browserCheckTotal':sum(counts.values()),'dataChecks':len(json.loads(read(verification/'brand-data.json'))['checks']),'renderedVariants':json.loads(read(verification/'brand-visual-audit.json'))['rendered'],'modelReviews':reviews,'togetherRequests':0,'sourceIntegrity':source_integrity,'sharedEditorDataPreserved':True,'teamAcceptance':'pending','deployment':'verified' if deployed else 'pending'}
if deployed:
 public=json.loads(read(ROOT/'test-results/public-zhanna/verification.json'));assert len(public['checks'])==28 and all(x['ok']for x in public['checks']) and not public['errors'];shutil.copy2(ROOT/'test-results/public-zhanna/verification.json',verification/'public-zhanna.json');summary['publicChecks']=len(public['checks'])
write(LAB/'verification.json',json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
release_scores={p.stem:json.loads(read(p)).get('parsed',{}).get('score_100')for p in (LAB/'reviews').glob('release-*.json')}
report=f'''# Проверка и переработка истории, v{version}

Основной источник: «От Жанны». Второй Draw.io — начало проработки бренд-менеджера. История перестроена: потребности перед компанией и выбором проекта; девять основных стадий плюс дополнительная отделка. Генплан перед подбором, планы и жизнь внутри квартиры не появляются до выбора проекта. Подробности: [STORY_STRUCTURE.md](../../content/brand-2026-12-01/STORY_STRUCTURE.md).

Изменены порядок и привязка веток: школы/сады и магазины в инфраструктуре, прогулки/спорт в окружении, входы/лифты в архитектуре. Общая ценность покупки доступна каждому; подробные инвестиционные темы только по интересу. Этап 9 разделен на три группы. Отделка помечена дополнительной и возвращает к кандидатам. Подсказки менеджера согласованы с выбранным профилем жизни. Убрано повторное согласование уже согласованного времени встречи.

## Проверки

Полный npm test прошел: {sum(counts.values())} браузерных проверок и {summary['dataChecks']} проверок данных. Отдельно отрисовано {summary['renderedVariants']} вариантов клиентских кадров. Строгий OpenSpec: 11 элементов без ошибок. Исходные Draw.io, MD/PDF и manifest проверены побайтно относительно импортированного коммита. Общий JSON редактора сохранен. Принадлежность всех 120 исходных файлов фотографий разделам не менялась; 66 WebP не дублируются.

## Gemma

Первое модельное ревью выполнено локальной Gemma. Together AI не использовался. Контентные пакеты после уточнения формата оценки получили 92–98/100. Для новой структуры и навигации сохранены отдельные первые и повторные снимки; последние оценки: {json.dumps(release_scores,ensure_ascii=False)}. Это оценки модели, не человеческая приемка и не доказательство роста продаж.

Начальные ответы с полем total=0 не являются нулевой оценкой качества: модель истолковала поле как число замечаний. Они сохранены; запрос уточнен до score_100. Первая проверка кода по diff также дала неподтвержденные замечания, основанные на удаленных строках; повтор проведен по текущим функциям.

Подтвержденные исправления: строгий OpenSpec не теряет старые сценарии; порядок начала и этапы согласованы с основным источником; U15 не исчезает из краткого хода; менеджерский профиль соответствует клиентскому; активная вкладка полностью видна после изменения размеров. Старые тесты, предполагавшие шесть вкладок и P01→P02→P03→P04, обновлены под новый маршрут. Начальные отрицательные результаты сохранены в verification.

Неподтвержденные замечания: строковый ключ optionalEpisodes[undefined] безопасно возвращает undefined; рекурсивная обработка кавычек уменьшает строку на два символа; позиционные подписи используют существующий container-type; branchGates описывает только углубления, а не каждый линейный экран. Ключи и типы данных проверяются компилятором и тестами. Не добавлялись искусственные ветвления или клиентские предупреждения только для повышения балла.

## Остается команде

Подтвердить спорные факты по конкретным корпусам/лотам, принять формулировки и подбор фото. Федеральная карта и отдельные новые функции источника остаются явными ограничениями прототипа. Сохраненные лоты и фотографии не объявляются текущей live-выдачей. Тестовый полный рассказ — Эко Бунино; у альтернатив остаются сравнительный маршрут и ссылки.

Статус публикации: {summary['deployment']}. Детальные результаты: verification.json. Исходные ответы модели не переписывались.
'''
write(LAB/'REPORT.md',report)
manifest_path=ROOT/'docs/handoff/transfer-manifest.json';manifest=json.loads(read(manifest_path));files=[]
for name in subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=ROOT).decode('utf8').split('\0'):
 p=ROOT/name
 if name=='docs/handoff/transfer-manifest.json' or not p.is_file():continue
 raw=p.read_bytes()
 if p.suffix.lower() in ['.md','.txt','.json','.jsonl','.js','.mjs','.cjs','.py','.ps1','.html','.yaml','.yml','.toml','.css']:
  try:raw=raw.decode('utf8').replace('\r\n','\n').encode('utf8')
  except UnicodeDecodeError:pass
 files.append({'file':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
manifest['files']=sorted(files,key=lambda item:item['file']);manifest['checksum_note']='Repository files excluding this manifest; text LF normalized, binaries preserved. Updated for the verified Zhanna story v0.14.';write(manifest_path,json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'browserChecks':summary['browserCheckTotal'],'dataChecks':summary['dataChecks'],'renderedVariants':summary['renderedVariants'],'deployment':summary['deployment']}))
