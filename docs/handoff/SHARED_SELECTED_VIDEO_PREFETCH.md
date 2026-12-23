# P03: следующий выбранный ролик и общая загрузка

База приложения: main `b547c1a7cc5d20b66787f018f296ff873662fd39`. Изменен только общий runtime и тесты; authored JSON, видео, графы, baselines, accepted и авторские refs не меняются.

## Поведение

Плеер ищет ближайшее видео в уже выбранном itinerary, просматривая до 12 метаданных кадров. Он использует тот же исходный artwork и точный common-frame key, что и рендер, поэтому архивные версии кадра не делают цель неоднозначной. Неопределенная развилка, персональный визуальный preview или неподтвержденное локальное медиа оставляют обычную загрузку. Старый этап не сканируется после cross-stage Next.

Фоновый файл скачивает менеджер. Завершенный Blob передается клиенту по существующему editor BroadcastChannel; клиент сам не делает speculative fetch. Принятие проверяет workspace/ref/revision/path/from, желаемую цель, тип/размер Blob и лимиты. Дубли не создают новые URLs. Пакеты не меняют DOM или src текущего кадра. Для позднего клиента добавлен одноразовый запрос готового файла на конкретный descriptor+from, без polling.

Текущий файл имеет приоритет: пока он не загружен, новая сеть не запускается. Уже загруженное следующее видео остается в кеше во время вводного статичного слайда. Смена нужной ветки отменяет прежнюю задачу. Известный слишком большой файл не скачивается повторно при колебании готовности. Обычная native-загрузка остается доступной всегда.

Сохранены ограничения: 8 MiB/file, всего 16 MiB и два entries на окно, один запрос, 250 ms debounce и low fetch priority. Save-Data, 3g/2g, редактор и BFCache сохранены. Это лимит удерживаемого пула, не всей памяти браузера: decoder, HTTP cache и временные сообщения/Blob clones считаются отдельно. Несколько самостоятельных менеджерских экземпляров не координируются в одного глобального лидера; штатный сценарий — один менеджер и клиентские окна той же встречи.

## Проверки и реальные ограничения

- Существующие pool unit tests проходят; новый `selected-next-sharing.cjs` покрывает единственного загрузчика, stale/type/size/lease/caps/BFCache/saver, bounded scan и отказ от повторной загрузки слишком большого файла.
- `selected-next-shared-browser.cjs`: 14 проверок реального VP9 в двух окнах, вводный слайд, late warm client, explicit Next, смена маршрута, текущие media/часы, editor suppression и ручная пауза. Соединение в этом функциональном тесте задано как 4g; политика медленных соединений проверяется отдельно.
- `background-recovery.cjs`: 13 protocol checks, включая editor reply before scene, pause/seek/rate, BFCache и popup reuse. Это симуляция visibility, не доказательство захвата перекрытого окна приложением Толк.
- Controlled profile на одинаковом содержимом и искусственной задержке видео 1500 ms: baseline firstPresentedBoth 3487,1 ms → candidate 2482,3 ms; запросы выбранного ролика 4 → 1. В обоих окнах candidate использовал Blob. Это один контрольный замер; общей гарантии ускорения нет.
- Build/mirrors/diff и OpenSpec 129/129 проходят.

Негативные результаты не выдаются за успех. Первый browser run выявил преждевременный sweep при разном порядке scene/editor каналов — введен guard до прикрепления текущего media. Один последующий прогон не дождался eligibility и сохранен отдельно; в следующем диагностическом прогоне смена маршрута прошла. Тест ожидания editor был исправлен: надо дождаться async acquire/`body.editor-on`, а не проверять сразу после клика «Продолжить». Финальный полный прогон проходит. Debug-инструментация существует только в тестовом route при PREFETCH_DEBUG=1 и не входит в production editor.

## Gemma

Три непустых отзыва — `p03-plan.txt`, `p03-code.txt`, `p03-final.txt` в `content/pilot-2026-12-24/gemma/`. Первый — дизайн, второй — полный код, последний — дополнение с late-request и oversized cache. Последний ответ оборван по выходному лимиту (`finish_reason=length`), это частичный отзыв; успешным полным ответом он не называется. Сырые ответы локальны, reasoning не публикуется. Повторных запросов ради получения «одобрения» не делалось.

- Приняты проверки stale identity, low priority, позднего подключения, лимитов и channel order.
- Предположение о 13 удерживаемых видео неверно: сканируются только метаданные, лимит — два entries и суммарные 16 MiB.
- Неготовый speculative Blob не должен задерживать текущую native-загрузку; предложенное ожидание join не добавлено.
- В последнем отзыве перепутано направление: файл передает менеджер клиенту, у клиента requests=0. Пакет с устаревшим from намеренно игнорируется; from для запроса клиент узнает из уже отправленного менеджером descriptor, который устанавливается синхронно.
- Активные leased entries при смене scope сохраняются намеренно, иначе текущий Blob URL был бы отозван. Они учитываются в общем лимите и могут временно запретить новую спекуляцию; это защита, а не превышение cap.
- Сцена и editor канал могут переставляться, но descriptor и Blob отправляются по одному editor каналу. Guard + одноразовый late-request покрывают пропущенный пакет; cold fallback сохраняется.

Ревью модели дополняет реальные проверки, не заменяет их. После публикации нужен `tests/selected-next-shared-public.cjs` без fixtures и подмены connection; он сверяет реальные Git bytes трех runtime модулей, новый client URL и оба окна. Если реальное соединение определено как медленное, фиксируется намеренный skip, а не выдается успешный prefetch.

## Actual Pages verification

main `6020b46`, Pages run `51455868067`: success. Actual HTTPS checks: 8/8 with observed 3g eligibility intentionally skipping speculation; 13/13 with only the eligibility indicator forced to 4g. No document/media fixtures in either public run. Eligible run proves one manager speculative request, Blob adoption in both windows and late client, explicit Next, manual pause and caps. It is not a physical 4g or overall performance benchmark. See outputs/shared-selected-video-prefetch/public-*.json.
