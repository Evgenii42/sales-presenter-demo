"""Retain edits, findings, figures and deck provenance without model calls."""
import copy,json,hashlib
from grammar_experiment import ROOT,freeze,EXAMPLES
from universal_runner import client_package
from n8n_editorial import read,save

FILE='https://www.figma.com/slides/uGnkwl34FTYyOY29dHPHaF'
def main():
    dev,w=freeze();dg=read(ROOT/'development/review/summary.json')['groups'];fg=read(ROOT/'fresh/review/summary.json')['groups']
    audit=read(ROOT/'fact-audit/summary.json');local=read(ROOT/'portability-tlite-corrected/review/summary.json')
    nuance=read(ROOT/'nuance-controls/summary.json');selected=read(ROOT/'selection.json')['selected']
    notes=[];fixed={}
    repairs={
      'full_phrase':('Сейчас образец открыт по ссылке-кнопке, поэтому изучить пример можно сразу в браузере без ожидания дополнительных файлов.',
                     'Образец открыт по ссылке-кнопке. Посмотрите его, чтобы оценить подход редактора.'),
      'atomic_example':('Материал не требует скачивания файлов: образец открыт по ссылке-кнопке ниже.',
                        'Образец открыт по ссылке-кнопке.')}
    for arm,(before,after) in repairs.items():
        data=copy.deepcopy(read(ROOT/f'fresh/{arm}.json'));a=next(a for a in data['answers'] if a['id']=='W06')
        assert a['body'].count(before)==1
        a['body']=a['body'].replace(before,after);fixed[arm]=data
        notes.append({'id':'W06','arm':arm,'field':'body','before':before,'after':after,
          'brief_fact':'образец открыт по ссылке-кнопке','reason':'Link availability does not establish file format or absence of downloading.',
          'reviewer':'Codex editorial inspection, not human team approval'})
        save(ROOT/f'fresh/{arm}-fact-repaired.json',{'answers':data['answers'],'repair':notes[-1],
          'scores':'Original scores belong to original outputs; this repaired version was not re-scored',
          'checks':'Requires renewed formal/semantic review before any publication','release_acceptance':False})
    save(ROOT/'manual-findings.json',{'issues':notes,'automatic_audit_flagged':False,
       'meaning':'Zero flags in a batch audit did not prove complete factual correctness; subtle unsupported claims remained.'})
    lines=['# Новые примеры после опыта V15','',
      'Искусственные предложения для исследования, не готовые офферы. В W06 удалено неподтвержденное обещание отсутствия скачивания. '
      'Оценка 94,88 относится к исходным текстам, а не к этой правке. Выпуск и командная приемка не выполнены.','']
    for c in w:
        a=next(a for a in fixed[selected]['answers'] if a['id']==c['id'])
        lines += [f'## {c["id"]} · {c["channel"]}', '',f'Задача: {c["decision"]}','',f'**{a["title"]}**','',a['body'],'',f'Действие: {a["cta"]}','']
        if a['captions']:
            lines += ['| Объект | Подпись |','| --- | --- |']
            om={o['id']:o['visible'] for o in c['visual_objects']}
            lines += [f'| {om[x["object_id"]]} | {x["text"]} |' for x in a['captions']]+['']
        if a['manager_cue']:lines += [f'Только менеджеру: {a["manager_cue"]}','']
    (ROOT/'EXAMPLES.md').write_text('\n'.join(lines),encoding='utf8')
    save(ROOT/'draft-packages.json',{'method':selected,'client':[client_package(a) for a in fixed[selected]['answers']],
      'release_status':'manual_review_required','independent_acceptance':False,'team_approval':False,'model_scores_after_repair':None})
    save(ROOT/'figma/file.json',{'url':FILE,'file_key':'uGnkwl34FTYyOY29dHPHaF','plan':'Evgenii · Pro',
      'slides':['5:2','5:21','5:37','5:58','6:5','6:39','6:54','6:66','7:6','7:16','7:34','8:5','8:19','8:33','8:46'],
      'format':'Native editable Figma Slides, Golos Text, research palette derived from existing prototype; not an official brand-book claim',
      'changes':'4 sections; source hyperlinks; matched T-lite result on slide8; manual factual caveat on slide12; Russian editorial practice on slide4',
      'publication':'Figma file created as requested. Main sales prototype/Draw.io/GitHub unchanged.'})
    table=['| Способ | Разработка U: среднее / минимум | Формально | Новый W: среднее / минимум | Формально |',
       '| --- | --- | --- | --- | --- |']
    names={'full_phrase':'A: целые фразы','atomic':'B: только значения','atomic_example':'C: значения + пример'}
    for g in dg:
        f=next((f for f in fg if f['arm']==g['arm']),None)
        table.append(f'| {names[g["arm"]]} | {g["mean"]:.2f} / {g["min"]} | {g["formal_pass"]}/12 | '+(f'{f["mean"]:.2f} / {f["min"]} | {f["formal_pass"]}/8 |' if f else 'не проверялся | - |'))
    lines=['# V15: грамматика фактов, примеры и переносимость', '',
      f'[Презентация в Figma Slides: 15 слайдов]({FILE})', '',
      '18 ноября 2026. Новый исследовательский инкремент. Общая цель независимых 90/100 на разных моделях остается открытой.', '',
      '## Вывод', '',
      'На первом тесте восьми новых случаев Gemini лучше справился с числовыми значениями и одним примером под формат: 94,88 против 89,88, минимум 92 против 79. '
      'При переносе того же пакета на T-lite результат ухудшился: 59,00 против 73,75. Поэтому общий процесс возможен, но профиль написания нужно проверять для каждой модели. '
      'Универсальный успешный промпт для всех моделей не получен.', '',
      '## Как с этим работают', '',
      '| Первичный источник | Практика | Что берем в процесс |',
      '| --- | --- | --- |',
      '| [Tilda Education](https://tilda.education/courses/landing-page/etapy-sozdaniya-landing-page/) | Аудитория и целевое действие задают страницу | Бриф начинается с решения читателя, а не с пожелания сделать текст красивее |',
      '| [Сделаем](https://sdelaem.agency/about) | Автор пишет под руководством редактора; редактор отвечает за качество материала и производство | Авторская генерация и допуск к выпуску остаются разными стадиями |',
      '| [TexTerra: редполитика](https://texterra.ru/blog/redpolitika/) | Публикация ориентируется на свою аудиторию и опыт автора либо эксперта | У факта должен быть ответственный источник; общего знания модели недостаточно |',
      '| [Главред](https://glvrd.ru/) | Инструмент проверяет соответствие информационному стилю | Стилевая оценка не подменяет проверку фактов, смысла и результата встречи |',
      '| [Google Prompt Design](https://aistudio.google.com/docs/prompting-strategies) | Конкретные инструкции и примеры задают форму ответа | Проверили один специально размеченный образец на канал |',
      '| [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | Простые составные процессы для определенных задач | Используем предсказуемые стадии и журнал, без бесконечного переписывания ради балла |',
      '| [Anthropic: Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) | Контекст фрагмента помогает его извлечению | Не объявляем любой few-shot опыт улучшением RAG. В этом опыте поиска в базе не было |',
      '| [Anthropic: Demystifying Evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Несколько проверок, исходные трассы, повторяемые задания | Сохраняем тексты и ошибки, отдельно измеряем формат, язык и факты |',
      '| [Style Arithmetic, ACL 2025](https://aclanthology.org/2025.acl-long.767/) | Управление стилем через изменения параметров модели | Изучено, не реализовано: это не прием, который можно просто включить в произвольном API |', '',
      'Эти практики служат основанием для гипотез. Статьи об инструментах и процессы агентств не доказывают результат нашего материала. '
      'Копирования глав книг или корпуса чужих полных статей не выполнялось.', '',
      '## Что изменили и как сравнивали', '',
      'A сохраняет целые формулировки фактов. B закрепляет только числовые значения, а слова вокруг разрешает склонять и переформулировать. '
      'C добавляет к B один авторский образец подходящего формата с явным запретом переносить из него свойства продукта. '
      'Образцы искусственные, не приняты командой и не являются доказанно успешной рекламой. Они сохранены в protocol.json; база из 67 карточек не менялась.', '',
      'U: 12 уже использованных случаев разработки. Для A взяты сохраненные исходные тексты, а не специально заново написанный слабый контроль. '
      'W: восемь новых случаев в четырех форматах; они и правило выбора зафиксированы до начала авторских вызовов. '
      'Метод C выбран по U до генерации W: сначала число формальных проходов, затем критические флаги, затем средний балл. '
      'Температура Google провайдерская, не контролировалась. Это один авторский ответ на способ и один рецензент, не статистически устойчивый эффект.', '',
      *table, '',
      'Оценивал Gemini тексты Gemini. В W новый вариант предпочтен в 6 случаях из 8. Независимая приемка не выполнена. '
      'A менялся по оценке без изменения текста: 94,67 в прежнем сравнении и 90,50 в новом контексте трех вариантов. '
      'Причину нельзя приписать одному фактору: менялись состав сравнения и запрос, есть случайность модели. Это запрещает читать все баллы как одну абсолютную шкалу.', '',
      'A против B меняет одновременно инструкцию и представление фактов. B против C добавляет один образец, но без повторов и контролируемой генерации причинный вывод ограничен. '
      'В трехстороннем U шаблон поля preferred перечислял A/B/tie, хотя содержал и C. Все три варианта получили оценки; выбор способа делался по баллам, не по предпочтениям. '
      'Счетчик предпочтений U поэтому не используем как доказательство. В двухстороннем W этой неоднозначности нет.', '',
      '## Проверка фактов не закончилась нулем флагов', '',
      f'Отдельный автоматический фактчек не отметил нарушений в {sum(g["n"] for g in audit["groups"])} проверенных текстах и прошел положительный и отрицательный контроль. '
      'Затем редакторская проверка Codex нашла неподтвержденное допущение в обоих W06: открытая ссылка не доказывает, что материал не нужно скачивать или что он просматривается в браузере. '
      'Это не человеческая командная приемка. Оба фрагмента исправлены отдельно; исходные тексты и их баллы сохранены. 94,88 относится к исходнику, исправленной версии новый балл не присваивался.', '',
      f'Дополнительная диагностика на восьми более тонких случаях дала {nuance["correct"]}/8 правильных решений и {nuance["quote_errors"]} ошибок происхождения цитат. '
      'В ней есть обещание отсутствия скачивания, неизвестный адрес работы, групповое время и изолированность комнат. '
      'Это отдельная диагностика после исходного аудита, а не подтверждение его полноты задним числом.', '',
      '## Переносимость на T-lite', '',
      'На четырех уже использованных W зафиксированы одинаковые модель Q6_K, схема, один случай на запрос, seed 11, температура 0,6 и presence penalty 1,0. '
      'Сравнивался весь пакет A против C; вывод об отдельной причине невозможен.', '',
      '| Способ на T-lite | Среднее | Минимум | Формально | Критические флаги |',
      '| --- | --- | --- | --- | --- |']
    for g in local['groups']:lines.append(f'| {names[g["arm"]]} | {g["mean"]:.2f} | {g["min"]} | {g["formal_pass"]}/4 | {g["critical"]} |')
    lines += ['',
      'Рецензент Google другого семейства, но только один. Новый вариант получил критические флаги за выдуманный выбор писем из списка и за обещание дороги «короче на 12 минут» без пробок. '
      'Это существенные ошибки, а не только оценки стилистики. Новый прием не включается для T-lite.', '',
      'Первая инженерная попытка исключена: регулярное выражение строгой схемы не допускало `_` для новых токенов. '
      'Она полностью сохранена в portability-tlite/EXCLUDED.md и не отправлялась на внешнюю оценку. '
      'После подтвержденного исправления оба способа повторены в portability-tlite-corrected с одной схемой. Это не повтор ради лучшего балла.', '',
      '## Что готово', '',
      '- [Figma Slides](%s): 15 редактируемых слайдов, четыре раздела, диаграммы, исходные источники и оговорки.'%FILE,
      '- EXAMPLES.md: восемь примеров выбранного способа с отдельной правкой W06.',
      '- universal_runner.py: добавлены --method full_phrase / atomic / atomic_example; старый способ остается по умолчанию, новый доступен явно для исследовательского черновика.',
      '- Код подставляет числовые значения с уникальным ID случая и формирует журнал. Журнал чисел не выдается за доказательство всех смысловых утверждений.',
      '- Подготовлен отдельный запуск одного брифа и клиентские пакеты без подсказок менеджера. Публикация требует ручной проверки.', '',
      '## Следующий цикл', '',
      '1. Получить квалифицированные независимые отзывы DeepSeek и GLM по сохраненным материалам после восстановления квот. Целевой балл не включать в запрос.',
      '2. Бренду и методологу принять небольшой набор примеров по каждому каналу. Перед индексированием подтвердить источник, роль, ограничения и пригодность карточки.',
      '3. Сравнить текущий способ и C на новом заранее зафиксированном наборе. W после этого разбора уже материал разработки.',
      '4. Представителю продаж провести качественный проход встречи с менеджером, который не знает ЖК; дизайнеру проверить реальные картинки и координаты подписей.',
      '5. По итогам решать о профиле для конкретной модели и о переносе в прототип. Рост конверсии проверять отдельно от литературного балла.', '',
      'Together по-прежнему ограничен 402, бесплатные маршруты OpenCode ожидают сброса квот. Их окно повторного вызова не обходилось. '
      'Дополнительный маршрут Weave не подключен к аккаунту Figma; платных запусков и новых регистраций не выполняли. '
      'Основной прототип продаж, Draw.io и GitHub этим инкрементом не менялись.', '']
    (ROOT/'REPORT.md').write_text('\n'.join(lines),encoding='utf8')
    save(ROOT/'status.json',{'target_achieved':False,'selected_for_google_development':selected,'development':dg,'fresh':fg,
      'local_matched':local['groups'],'automatic_fact_audit':audit['groups'],'manual_source_gap':'W06 in both arms, exact repairs retained; no new score',
      'nuance_controls':{'correct':nuance['correct'],'total':8,'quote_errors':nuance['quote_errors']},'presentation':FILE,
      'independent_review':'Pending qualified DeepSeek/GLM access; own-family Google result is exploratory','human_approval':False})
    save(ROOT/'CONTINUE.json',{'date':'2026-11-18','entry':'REPORT.md','presentation':FILE,
      'completed':'V15 U12 full/atomic/example, frozen W8 first test, matched T-lite 4-case negative result, separate fact audit, subtle controls8/8, manual W06 repair,15 native Slides',
      'result':'Google W94.88 min92 vs89.88 min79; T-lite C59 vsA73.75 with2critical. Not universal/model-independent90.',
      'access':'Google n8n account2 works. Together402/OpenCode429 retry windows must be honored. Weave not linked, no paid run.',
      'next':'Independent qualified family reviews of saved originals and repaired variants, team acceptance of examples, genuinely new cases. U/W/N/F now development.',
      'cautions':'Never attribute original score to repaired W06. Local first underscore-incompatible run excluded, corrected run canonical. U preference template omittedC; selection used scores, not preference count.',
      'generic_runner':'--method atomic_example available explicitly for research drafts; full_phrase remains default. Main prototype/Draw.io unchanged.'})
    print('Research report, examples, repairs, status and Figma provenance saved')

if __name__=='__main__':main()
