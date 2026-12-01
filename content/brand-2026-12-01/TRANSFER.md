# Перенос контентного обновления на другой ПК

Рабочая ветка: `codex/import-npm-content-2026-12-01`, версия 0.13.0. Отправка ветки из корпоративного ПК не выполнена: Git не получил учетные данные GitHub. Опубликованный main остается прежней версией 0.12.0.

Для переноса подготовлен файл `sales-presenter-content-v0.13.0.bundle` рядом с папкой репозитория. Он содержит только новые коммиты и файлы, включая все WebP и пакет источников. Исходная история берется из публичного GitHub-репозитория. Нужный базовый коммит: `f6eaa71c382317dfb5455e48291e129affdadfe2`.

## На другом ПК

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

Для отправки с ПК, на котором настроен GitHub:

```powershell
git push -u origin codex/import-npm-content-2026-12-01
```

Объединение с main и публикацию Pages выполнять после проверки на подготовленном ПК, сохраняя актуальные общие `presentation-edits.json` и `media/editor/`. Together AI остается отключен.
