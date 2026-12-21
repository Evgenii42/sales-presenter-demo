# 10. Как собирать файлы по правилам

## Общие принципы

1. Не рисовать фирменные элементы заново, если есть официальный файл: логотип, плашка, иконка, шаблон.
2. Сначала каркас и текст, потом цвет и декор.
3. Любой файл проверять рендером: открыть и посмотреть глазами, а не доверять коду.
4. Имена файлов — латиницей, без «final_final».

## Имена файлов

`Samolet_<тип>_<тема>_<ГГГГ-ММ-ДД>_v<N>.<ext>`

Примеры:

- `Samolet_Deck_Online_Sales_2026-11-17_v1.pptx`
- `Samolet_Post_Launch_2026-11-20_v2.png`
- `Samolet_UI_Dashboard_2026-11-17_v1.html`
- `Samolet_Doc_Brand_Rules_2026-11-17_v3.pdf`

Тема — 2–4 слова латиницей, без пробелов. Версия — целое число.

## HTML

База:

```html
<link rel="stylesheet" href="../tokens/tokens.css">
<body class="smlt">
  <h1>Заголовок</h1>
  <p>Текст</p>
</body>
```

Правила:

- Только системные шрифты и локальные файлы. Внешние библиотеки и CDN не подключать.
- Цвета — через CSS-переменные `--smlt-*`, не хардкодить.
- Кегли, отступы и радиусы — из токенов.
- Для трапециевидной плашки использовать SVG из `assets/plates/` или `.smlt-keystone` для упрощенной версии.
- Адаптив: 1440 / 834 / 390. Проверять на 390 px.
- Светлый фон, черный текст, один синий акцент.

Печать в PDF:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=out.pdf showcase/index.html
```

Скриншот для проверки:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --window-size=1440,2400 \
  --screenshot=out.png showcase/index.html
```

## PPTX

Основа — официальный шаблон. Два варианта: `templates/samolet_template.pptx` (2025, 92 макета) и `templates/SAMOLET_presTemplate_2020_cofoFont.pptx` (2020, 62 слайда, холст 2×). Не создавать презентацию с пустого файла.

Как работать:

1. Открыть шаблон, выбрать подходящий макет, скопировать слайд.
2. Заменить текст, сохраняя начертание и кегль.
3. Плашки и фото — из шаблона, тянуть пропорционально.
4. Новые элементы ставить по направляющим, поля 0,48 дюйма.

Через python-pptx:

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

BLUE = RGBColor(0x00, 0x7B, 0xFC)
BLACK = RGBColor(0x00, 0x00, 0x00)
FONT = "CoFo Sans"

prs = Presentation("templates/samolet_template.pptx")

def style_run(run, size, medium=False, accent=False, color=BLACK):
    run.font.name = "CoFo Robert" if accent else FONT
    run.font.size = Pt(size)
    run.font.bold = False
    run.font.italic = accent
    run.font.color.rgb = color
```

Правила:

- `run.font.bold = False` и `italic = False` для CoFo Sans всегда.
- Для Robert — `italic = True`, только одно слово.
- Не задавать размеры меньше 12 pt, кроме футера 8 pt.
- Не добавлять тени, свечения и градиенты.
- Таблицы — без внешних границ, шапка `#F4F6FC`.
- Графики — нативные PowerPoint, без 3D.

Проверка: открыть в PowerPoint, пролистать, посмотреть, что шрифты не заменились. На машине без CoFo будет Arial — это нормально только для черновика, финал собирается с установленными шрифтами.

## DOCX

- Поля 2 см.
- Основной текст CoFo Sans 10–12 pt, межстрочный 1,3.
- Заголовки CoFo Sans Medium, без жирного.
- Один акцент Robert на обложке.
- Таблицы: шапка `#F4F6FC`, без внешних границ, текст 9–10 pt.
- Логотип на первой странице, охранное поле.
- Нумерация страниц в футере, 8 pt.
- Стили оформлять через `styles`, а не вручную в каждом абзаце.

## Проверка перед сдачей

- [ ] Файл открывается на другом устройстве.
- [ ] Шрифты не заменились на Arial.
- [ ] Рендер совпадает с макетом.
- [ ] Нет обрезанного текста и вылезающих элементов.
- [ ] Имя файла по шаблону.
- [ ] Версия и дата в имени.
- [ ] Внутри нет комментариев и служебных пометок.
