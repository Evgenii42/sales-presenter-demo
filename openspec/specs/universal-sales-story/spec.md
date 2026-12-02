# Universal sales story

## Purpose

Сохранить базовые требования универсальной истории и ее ветвлений.

## Requirements

### Requirement: Compare narrative editions on the same presentation state
The presenter SHALL compare baseline, Kimi, revised, Gemini, DeepSeek and brand copy on the same presentation state. Brand SHALL be the default and include customer copy, captions and private manager guidance. Edition changes SHALL preserve project, scene, visual variant, branch, layout and catalog filters. Earlier editions and existing functional scene and gate identifiers SHALL remain available.

#### Scenario: Compare after confirming a need
- **WHEN** the presenter has confirmed a need and switches editions or opens the comparison
- **THEN** the active scene and its visual remain tied to the same need
- **AND** all six editions are available and Gemini and DeepSeek highlight changes against the working revision
- **AND** private answers and first-lot verification stay in the presenter view

#### Scenario: Carry a confirmed need into the catalog
- **WHEN** the presenter reaches the catalog handoff in the revised, Gemini, DeepSeek or brand edition
- **THEN** the presenter sees an action to verify the confirmed need on the first suitable apartment
- **AND** only agreed room count and maximum price become catalog filters
- **AND** the presenter checks a route against the building of the apartment being considered

#### Scenario: Open the working brand edition
- **WHEN** the presenter selects the brand edition
- **THEN** the complete working copy and supplied photographs are displayed on the current presentation state
- **AND** private guidance remains in the manager interface and existing shared editor overrides remain available

#### Scenario: Follow the expanded main narrative
- **WHEN** the presenter follows the main brand route
- **THEN** dedicated environment, architecture and masterplan frames appear before the catalog

### Requirement: Confirm incoming preferences

Панель SHALL разделять черновые сведения заявки и подтверждённые значения. Данные влияют на выбор ветки или фильтр после сверки с клиентом.

#### Scenario: Incoming answer is present or missing

- **WHEN** менеджер открывает U02 или U03 с частично заполненной заявкой
- **THEN** он видит черновик для подтверждения, исправления или пропуска и уточняет только недостающее
- **AND** неподтверждённое значение остаётся неизвестным для маршрута и каталога

#### Scenario: Possible relocation

- **WHEN** покупатель для себя допускает переезд и подтверждает интерес к продаже или аренде
- **THEN** вторая задача сохраняется отдельно и разрешает соответствующую ветку I01 или I02 при выполнении условий

### Requirement: Show a ready-made decision route

Панель SHALL вести менеджера по U01–U20 и открывать готовые ветки только по подтверждённой задаче, с явным действием менеджера и возвратом к следующему основному экрану.

#### Scenario: Customer chooses an eligible branch

- **WHEN** после U08 клиент подтвердил важность ожидания лифта и доступен нужный материал
- **THEN** менеджер может открыть H01.1–H01.4 и вернуться в U09

#### Scenario: School or daycare is irrelevant or unconfirmed

- **WHEN** при сверке заявки клиент указал, что задача школы или сада для этого подбора отсутствует, либо оставил её неизвестной
- **THEN** U06 остаётся сценой про его обычный утренний маршрут и ведёт в U07 без школьной ветки

#### Scenario: Stakeholder rehearsal loads sample preferences

- **WHEN** менеджер загружает учебные вводные для прогона
- **THEN** показ начинается в P01, а учебные значения влияют на ветки только после подтверждения в P04, U02 или U03

#### Scenario: Skip or limit branches

- **WHEN** потребность неизвестна, материал недоступен или подробный разбор может выйти за время встречи
- **THEN** основной ход остаётся доступен без вставки
- **AND** при нехватке времени панель предлагает пропустить менее важный эпизод и сохраняет доступ к применимой ветке

#### Scenario: Short meeting

- **WHEN** для показа в Hugo доступно от 5:55 до 9:59
- **THEN** панель предлагает вступление P01–P04 и маршрут U01 → U02 → U03 → U04 → U05 → U09 → U13 → U17 → U19 → U20 с возможностью открыть применимую ветку
- **AND** при нехватке остатка менеджер может перейти к U19–U20 при наличии 60 с либо устно согласовать один следующий шаг

#### Scenario: Customer is ready early

- **WHEN** клиент уже готов перейти к подбору, просмотру или согласованному ответу
- **THEN** менеджер может перейти к U19 и U20 из текущего экрана и завершить согласованным действием

### Requirement: Tie evidence to the customer decision

Панель SHALL показывать клиенту утверждение и контекст кадра, а менеджеру давать короткую реплику, действие и результат для подбора. Проверяемое утверждение имеет источник, дату и область применимости.

#### Scenario: Elevator waiting data is missing

- **WHEN** для нужной секции и времени нет сопоставимого замера ожидания
- **THEN** менеджер видит количество лифтов только в его заявленной области, без обещания скорости
- **AND** может предложить сравнение этажей или проверку на очном показе

#### Scenario: Lot comparison

- **WHEN** менеджер сравнивает доступные квартиры
- **THEN** панель показывает до двух вариантов на одинаковых полях, выделяя критерий покупателя и компромисс
- **AND** при недостатке данных предлагает предметную проверку или согласование следующего шага

### Requirement: Present the story through annotated frames

В демо «Эко Бунино» клиентский экран SHALL вести непрерывную историю о жизни в квартире, переезде и выборе. Сцена показывает утверждение над крупным изображением или схемой, а подписи со стрелками на кадре связывают детали с действием или проверкой.

#### Scenario: Audience moves from an ordinary day to selection

- **WHEN** менеджер проходит основной маршрут или открывает готовую ветку
- **THEN** клиент видит фразу истории и визуальные подписи текущей сцены, а в финале может перейти к подбору
- **AND** условные планы и схемы подписаны как примеры для проверки на реальной квартире, секции или карте

#### Scenario: Caption communicates a benefit that can be verified

- **WHEN** клиент видит подпись на визуализации «Эко Бунино»
- **THEN** подпись объясняет, что станет проще в обычной жизни или что поможет принять решение
- **AND** адресные, временные и объектные утверждения опираются на реестр контекста и проверяются на нужном корпусе, маршруте или лоте

#### Scenario: Adapt the everyday route to the customer's mode of travel

- **WHEN** менеджер выбирает «Без машины» или «На машине» в блоке «Сегмент и потребность» на U05
- **THEN** оба экрана сразу показывают соответствующий заголовок, изображение, подписи и контекст без перехода на дополнительную ветку
- **AND** выбор доступен на коротком маршруте и при исчерпанном времени для T01 или T02
- **AND** в полном маршруте U06 продолжает выбранный способ поездки, а поля выбора остаются у менеджера

#### Scenario: Present returning home through an everyday situation

- **WHEN** на U08 менеджер показывает путь с коляской или покупками
- **THEN** клиент видит бытовую сцену, а менеджер сверяет вход и место хранения по выбранной секции

#### Scenario: Show client-facing story with distinct imagery

- **WHEN** клиент проходит основную историю или подробную ветку
- **THEN** основной кадр показывает историю без названий рабочих разделов, а визуал соответствует конкретному моменту
- **AND** материалы исходной презентации отделены от условных планов и иллюстраций

#### Scenario: Check a real route in Yandex Maps

- **WHEN** менеджер на U05, U06 или X02 выбирает городской ориентир либо вводит свой адрес назначения
- **THEN** панель открывает Яндекс Карты в новой вкладке с точками и выбранным видом поездки. Если точка найдена неоднозначно, менеджер уточняет её в Картах
- **AND** введённые адреса остаются в рабочей панели до открытия Карт и не входят в состояние клиентского показа
- **AND** менеджер может показать вкладку Карт клиенту и вернуться к сцене

#### Scenario: Connect an actual floor plan to a future-life scene

- **WHEN** подтверждены цель покупки и, для покупки для себя, состав жильцов
- **THEN** U09 показывает исходный план лота из каталога «Эко Бунино», а U10 показывает один бытовой эпизод по тому же плану
- **AND** менеджер может выбрать другую цель показа. Изображение U10 обозначено как возможный сценарий обустройства
- **AND** на U19 рекомендованная комнатность переносится в фильтры по действию менеджера. Предел цены сверяется с запросом клиента
- **AND** на U20 менеджер может перейти к просмотру, уточнению условий брони или пересмотру одного условия

#### Scenario: Inspect the floor-plan library

- **WHEN** менеджер открывает библиотеку на U09 или U19
- **THEN** он может открыть каждую сохранённую исходную схему по каталожному типу и перейти к карточке
- **AND** схемы с неподтверждённой комнатностью вынесены отдельно

### Requirement: Introduce the company and confirm the minimum context

Демо SHALL начинаться с истории о потребностях клиента и роли «Самолёта». Блок P01–P04 предшествует представлению «Эко Бунино». Клиент видит иллюстрации и контекст. Менеджер видит черновик и рабочие вопросы в P04.

#### Scenario: Customer sees why the meeting is useful before seeing a project

- **WHEN** менеджер начинает показ и проходит P01–P03
- **THEN** клиент представляет обычный день после переезда, узнаёт, что может проверить с «Самолётом», и видит пример сравнения двух условных квартир по одной бытовой задаче
- **AND** имя и материалы конкретного проекта появляются на клиентском экране при переходе к U01

#### Scenario: Request is clear before the meeting

- **WHEN** в черновике известны цель и конкретный приоритет
- **THEN** менеджер видит сводку и реплику для устного подтверждения с возможностью исправить вводные
- **AND** после подтверждения тема доступна в сценарии без повторного вопроса о том же

#### Scenario: Request is incomplete or unclear

- **WHEN** цель или приоритет ещё неизвестны
- **THEN** менеджер видит вопросы только по недостающим полям и может продолжить с общим кадром

#### Scenario: Intake answer changes the illustration in place

- **WHEN** менеджер меняет цель или приоритет в P04
- **THEN** большой кадр P04 обновляет изображение и подписи в обоих окнах. Приоритет определяет иллюстрацию, при его отсутствии используется цель, а при пустых ответах — общий кадр
- **AND** клиентское окно получает идентификатор готовой иллюстрации, а поля ответов и заметки остаются в панели менеджера
- **AND** миниатюра в рабочей панели показывает следующий кадр U01 отдельно от текущей иллюстрации

#### Scenario: Audience sees a relevant project benefit

- **WHEN** менеджер переходит из P04 к проекту после подтверждения приоритета
- **THEN** первый кадр проекта показывает соответствующий визуал и подписи или общий вид по выбору менеджера
- **AND** клиентское окно получает идентификатор кадра и готового акцента без значений заявки, ответов или заметок

### Requirement: Synchronize presenter and audience views

Панель SHALL открывать отдельное клиентское окно и передавать в него только состояние общего кадра. Управление показом остаётся у менеджера.

#### Scenario: Presenter moves within the shared view

- **WHEN** менеджер открывает сцену или ветку, прокручивает общий кадр, перемещает указатель над ним либо меняет положение или масштаб интерактивного плана
- **THEN** клиентское окно показывает ту же сцену, тот же смысловой участок кадра и ту же точку указателя с учётом размеров своего окна
- **AND** при уходе мыши из общего кадра указатель клиента скрывается

#### Scenario: Presenter works with private controls

- **WHEN** менеджер прокручивает подсказки, вводит заметку или подтверждает поле заявки в рабочей панели
- **THEN** клиентский кадр остаётся на том же месте, а содержимое и события рабочей панели отсутствуют в данных клиентского окна

#### Scenario: Presenter changes an accent during the conversation

- **WHEN** менеджер выбирает акцент для текущей сцены в демо «Эко Бунино»
- **THEN** на обоих экранах сразу меняются подписи и подсветка на схеме или метка на изображении и пояснение к нему
- **AND** клиентское окно получает только номер готового акцента и сохраняет текущую сцену
- **AND** кнопка «Общий вид» снимает акцент, а при возврате к сцене или обновлении клиентского окна актуальный кадр восстанавливается

#### Scenario: Audience window opens or reloads

- **WHEN** менеджер открывает клиентское окно посреди встречи или окно обновляется
- **THEN** оно восстанавливает актуальную сцену и положение общего кадра для этой встречи

#### Scenario: Presenter opens selection

- **WHEN** менеджер переходит из U20 к подбору в режиме показа
- **THEN** клиентское окно показывает карточки лотов или согласованную ссылку на каталог, а рабочие поля и заметки остаются в рабочем окне

### Requirement: Isolate simultaneous presentations

В командном режиме система SHALL разрешать управление показом только менеджеру из списка команды, который открыл этот показ. Ссылка даёт доступ только на чтение публичного кадра конкретного показа.

#### Scenario: Two presenters work concurrently

- **WHEN** два менеджера входят под разными учётными записями и каждый открывает свой показ
- **THEN** переходы одного видны только по ссылке его показа, а сервер отклоняет попытку изменить чужой кадр

#### Scenario: Viewer opens a presentation

- **WHEN** клиент открывает действующую ссылку без входа
- **THEN** он видит общий кадр этого показа и не может менять его или получить список других показов
- **AND** после завершения менеджером ссылка закрывается

### Requirement: Handoff on the agreed next step

Панель SHALL завершать основной рассказ переходом к подбору в U20 после сверки условий в U19. Каталог получает только подтверждённые фильтры. Менеджер сохраняет одну личную проверку для выбранного лота.

#### Scenario: Open selection with or without filters

- **WHEN** клиент согласен открыть подбор
- **THEN** каталог получает ЖК и доступные подтверждённые фильтры или только ЖК
- **AND** повторный клик не дублирует переход

#### Scenario: Open the public catalog from the browser demo

- **WHEN** менеджер согласовал комнатность или верхнюю границу цены и открыл U20
- **THEN** обе стороны получают ссылки на официальный каталог Москвы и области и на его карту с согласованными фильтрами
- **AND** пустые поля, заметки и данные заявки отсутствуют в URL
- **AND** каждая ссылка открывается в отдельной вкладке, сохраняя текущий показ

#### Scenario: Eco Bunino rehearsal opens the catalog

- **WHEN** менеджер открывает список или карту из U20 показа «Эко Бунино»
- **THEN** выдача ограничена этим проектом, а согласованные комнатность и верхняя цена передаются одинаково для списка и карты

#### Scenario: Show the catalog tab to the local audience

- **WHEN** менеджер находится в U20, запускает показ вкладки и выбирает каталог в диалоге Chrome или Edge
- **THEN** открытое в том же профиле клиентское окно показывает видео выбранной вкладки без звука
- **AND** после завершения захвата или выхода менеджера из U20 окно возвращается к общему кадру

#### Scenario: Capture starts without a displayable frame

- **WHEN** менеджер выбрал вкладку, но клиентское окно ещё не получило кадр
- **THEN** клиент продолжает видеть сцену подбора и ссылку на каталог
- **AND** прямой показ открывается после получения и отрисовки первого кадра

#### Scenario: No listings meet the filters

- **WHEN** менеджер видит пустую выдачу
- **THEN** он может вернуться в U19 после согласования одного изменения с клиентом

#### Scenario: Catalog fails to load

- **WHEN** сайт не загрузился
- **THEN** менеджер сохраняет согласованные параметры и назначает повторную проверку

### Requirement: Match and switch projects during a hub presentation

После P04 панель SHALL показывать менеджеру проекты Москвы и Московской области, отсортированные по применимости к ответам. В прототипе «Эко Бунино» закреплён как основной показ. У альтернатив есть официальная страница и причина для сравнения.

#### Scenario: Choose a project after intake

- **WHEN** менеджер подтверждает или пропускает вопросы P04
- **THEN** только у менеджера открывается хаб с основным показом и альтернативами, а клиент продолжает видеть P04
- **AND** после начала показа клиент переходит к U01 «Эко Бунино»

#### Scenario: Compare another project during the presentation

- **WHEN** менеджер уточняет школу, сад, работу из дома или планы на переезд либо выбирает тематический акцент
- **THEN** список альтернатив пересчитывается, а текущий проект остаётся в показе до выбора менеджера
- **AND** «Продолжить с этой темы» открывает соответствующую фазу и применимый акцент выбранного проекта, а «С начала проекта» открывает его первый кадр
- **AND** ответы, согласованные параметры и рабочие заметки сохраняются в рамках встречи, а клиент видит кадр, название и ссылки выбранного проекта

#### Scenario: Open the catalog after comparing projects

- **WHEN** менеджер доходит до подбора в истории проекта
- **THEN** подбор ведёт к выбранному проекту и использует только известные для него ссылки и фильтры

### Requirement: Attach image callouts to visible details

Выноска SHALL указывать на видимую деталь выбранного варианта кадра. Критерии и действия без такой детали отображаются под изображением.

#### Scenario: Change the topic in the horizon scene

- **WHEN** менеджер меняет вариант U03 между жизнью сейчас, продажей и арендой
- **THEN** оба экрана показывают соответствующее изображение и подписи, а каждая стрелка использует координаты своего кадра

### Requirement: Preview a living scenario from the layout library

В U09 и U19 менеджер SHALL иметь возможность открыть сцену жизни для выбранного плана или явно помеченный пример той же комнатности.

#### Scenario: Preview and return from a living scene

- **WHEN** менеджер открывает сцену из библиотеки
- **THEN** оба экрана показывают U10 и явно отмечают, если использован другой план
- **AND** кнопка возврата восстанавливает выбранный план, вариант кадра и фильтры

#### Scenario: The layout has an unconfirmed room count

- **WHEN** менеджер выбирает план с неизвестной комнатностью
- **THEN** панель предлагает сверить карточку и не открывает похожий пример

### Requirement: Carry verification through the meeting

Панель SHALL сохранять уточнённый запрос и результаты проверок в рабочем окне в рамках встречи.

#### Scenario: Verify school access for a concrete address

- **WHEN** менеджер фиксирует время по карте и адрес корпуса в школьной ветке
- **THEN** результат остаётся видимым после перехода к следующей сцене
- **AND** вывод по пределу времени доступен после подтверждения адреса и сохраняет отдельный статус приёма
- **AND** изменение маршрута помечает предыдущий результат как исторический

#### Scenario: Compare a real candidate and a story illustration

- **WHEN** менеджер добавляет ссылку на квартиру после показа плана и сцены жизни
- **THEN** иллюстрация остаётся примером, а кандидат хранит отдельно цену по способу покупки, ключи, отделку и результаты проверок
- **AND** два кандидата и следующий шаг с датой доступны после возврата в подбор
- **AND** результаты и адреса остаются в рабочем окне

### Requirement: Record observations from pilot meetings

Команда SHALL вести одну обезличенную карточку на встречу с кодом встречи и менеджера, версией показа, длительностью, открытыми ветками, главным условием, переходом в каталог, результатом проверки квартиры, следующим шагом и затруднениями. Для качественного пилота карточку можно заполнить вручную. Текст реплик в карточку не входит.

#### Scenario: Return and reopen selection

- **WHEN** в рамках одной встречи менеджер возвращается и открывает каталог повторно
- **THEN** повторное открытие отмечается в той же карточке, если оно помогло понять ход встречи

#### Scenario: No candidate meets the main criterion

- **WHEN** менеджер дошел до подбора, но подходящей квартиры нет
- **THEN** наблюдатель записывает причину и следующий согласованный шаг. Отсутствие лота и препятствие в интерфейсе учитываются как разные причины.

### Requirement: Preserve evidence when editing Russian narrative copy

Редакторский процесс SHALL сохранять исходный текст, бриф, фактические подборки образцов, промежуточные планы, ответы моделей и внешнее ревью раздельно. Авторская редакторская версия не называется необработанным результатом RAG. Опубликованные фрагменты и учебные авторские примеры имеют разные статусы.

#### Scenario: Compare a revised scene with the current version

- **WHEN** модель предлагает новую редакцию сцены
- **THEN** текущий вариант остается доступным для слепого сравнения
- **AND** рецензент не получает имя генератора, способ подготовки и желаемый балл
- **AND** формальные проверки, фактические замечания, предпочтения и баллы сохраняются отдельно

#### Scenario: A higher score is not sufficient for acceptance

- **WHEN** одна модель оценила набор выше 90 из 100, а второй приемочный рецензент ниже
- **THEN** общий порог двух рецензентов остается непройденным
- **AND** оценка не объявляется подтверждением роста конверсии или решением проектной команды

### Requirement: Bind a visual caption to a known object

Сцена SHALL содержать потребность, место в истории, видимые объекты, действия, пользу и границы обещаний. Пространственная метка требует проверенной привязки к конкретному изображению. Сведения менеджера и вопросы анкеты не переходят на клиентский экран.

#### Scenario: No verified position for a caption

- **WHEN** у подписи нет подтвержденного объекта и координаты на текущем изображении
- **THEN** текст может быть показан отдельной подписью без пространственного указателя
- **AND** смена изображения не переносит старую координату автоматически

#### Scenario: A prior need is already known

- **WHEN** потребность пришла до встречи
- **THEN** менеджер подтверждает понимание и уточняет только недостающий параметр
- **AND** клиентский рассказ не превращается в повторную анкету



### Requirement: Follow the primary Zhanna story
The presentation SHALL follow the primary Zhanna diagram, using brand materials as draft content within that structure. It SHALL expose numbered navigation for its ten stages with literal source titles. Intake SHALL precede project selection, the general purchase-value frame SHALL remain available to every client, and the masterplan SHALL precede layout selection. Detailed branches SHALL return to the appropriate main stage. Photo source sections SHALL remain traceable.

#### Scenario: Begin a meeting
- **WHEN** a manager starts the presentation
- **THEN** the flow presents an introduction, confirms or completes needs, introduces the company and opens project selection
- **AND** a layout teaser does not interrupt intake before project selection

#### Scenario: Open a detail and return
- **WHEN** the manager opens a school, leisure or architecture detail
- **THEN** the active navigation identifies its corresponding stage
- **AND** completing it returns to that stage's main continuation

#### Scenario: Inspect finish after selecting a candidate
- **WHEN** the manager opens finish stage 10
- **THEN** the manager can review finish details and return to candidate selection without restarting the story


### Requirement: Reviewed brand release
A reviewed brand release SHALL retain source provenance, obtain its first model review from local Gemma, and pass content and browser checks before being reported as verified. Together AI SHALL remain disabled until the user resumes it. Shared editor data SHALL survive publication.

#### Scenario: Correct an imported content issue
- **WHEN** model or browser review finds a reproducible defect in the imported brand edition
- **THEN** the defect and correction are recorded with the original negative evidence
- **AND** the relevant checks pass before the corrected release is published


### Requirement: Preserve literal Zhanna stage labels
The presenter SHALL expose all ten numbered stages with titles copied literally from the detailed primary Zhanna diagram, preserving source cell references. Finish SHALL remain stage 10 with a direct transition from selection and a return to candidates. The compiler SHALL reject renamed stage titles.

#### Scenario: Check source labels
- **WHEN** content is compiled
- **THEN** each of the ten stage titles matches its referenced source cell
- **AND** the stage is not relabeled as an additional stage



### Requirement: Compact manager reference layout
The manager SHALL see three primary cards: a conversation cue and action, optional collapsible knowledge with source links, and current needs. Scene links SHALL be available in a header disclosure. Notes and alternate projects SHALL be available on disclosure without multiplying primary cards. Controls SHALL remain usable by keyboard. Private fields SHALL not be sent to the client.

#### Scenario: Change a need while presenting
- **WHEN** the manager changes a current need
- **THEN** the underlying request and relevant visual update without restarting the presentation
- **AND** the client receives the visual state without the answer controls or notes

#### Scenario: Open complete needs
- **WHEN** the manager opens the complete request from a later stage
- **THEN** the existing intake opens and returns to the previous scene after saving

#### Scenario: No knowledge exists
- **WHEN** a scene has no knowledge text or source
- **THEN** the knowledge card is hidden without an empty placeholder

#### Scenario: Collapse knowledge
- **WHEN** the manager collapses available knowledge and changes scene
- **THEN** the available knowledge stays collapsed and can be reopened by keyboard


### Requirement: Common authored first-stage content
The brand opening SHALL show the common authored text and four cards from the brand stage-1 document before intake, with the company card first and the three presentation steps following. Purpose selection SHALL not replace this common introduction. Stage 2 SHALL retain the company and project-selection narrative. Historical editions SHALL remain available for comparison.

#### Scenario: Start for any purpose
- **WHEN** a meeting starts in the brand edition
- **THEN** the common opening uses the source text and four cards before needs intake
- **AND** an extra hero does not duplicate those cards
