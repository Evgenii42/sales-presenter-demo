# Перенос контентного обновления на другой ПК

Полный пакет v0.13.0 уже загружен в `main` и `codex/import-npm-content-2026-12-01`. GitHub Pages успешно собрал и опубликовал содержимое. После предоставления доступа отправка выполнена; локальная проблема входа больше не мешает получить материалы из репозитория.

Основной способ получения — клонировать репозиторий или обновить существующую копию:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
```

Новый агент начинает с `AGENTS.md`, `docs/handoff/START_HERE.md`, этого пакета и OpenSpec `import-brand-content`. Здесь есть обе схемы, извлеченные тексты и связи, база знаний, PDF, все фотографии в WebP и соответствие исходным папкам. `.DS_Store` исключены, большой ZIP не дублирует уже загруженные фотографии.

Для резервного переноса подготовлен файл `sales-presenter-content-v0.13.0.bundle` рядом с папкой репозитория. Он содержит новые коммиты и файлы, включая все WebP и пакет источников. Исходная история берется из публичного GitHub-репозитория. Нужный базовый коммит: `f6eaa71c382317dfb5455e48291e129affdadfe2`.

## Резервный импорт bundle

Скопируйте bundle. В существующей копии sales-presenter-demo выполните, подставив свой путь:

```powershell
git fetch origin
git bundle verify 'C:\путь\sales-presenter-content-v0.13.0.bundle'
git fetch 'C:\путь\sales-presenter-content-v0.13.0.bundle' 'refs/heads/codex/import-npm-content-2026-12-01:refs/heads/codex/import-npm-content-2026-12-01'
git switch codex/import-npm-content-2026-12-01
```

Если копии проекта еще нет, сначала клонируйте `https://github.com/Evgenii42/sales-presenter-demo.git`. Существующие незакоммиченные правки сохраняйте отдельно; не применяйте reset или force для импорта.

После переключения:

```powershell
npm ci
npm run build
npm run test:content
npm run spec:validate
npm run dev
```

Во втором терминале — `npm test`. Прогон приложения, браузерные тесты, OpenSpec CLI и Gemma first review на ПК подготовки не выполнялись. Внутренние проверки и их ограничения описаны в [README](README.md).

Для отправки последующих изменений с ПК, на котором настроен GitHub:

```powershell
git push -u origin codex/import-npm-content-2026-12-01
```

Объединение с main и публикацию Pages выполнять после проверки на подготовленном ПК, сохраняя актуальные общие `presentation-edits.json` и `media/editor/`. Together AI остается отключен.
