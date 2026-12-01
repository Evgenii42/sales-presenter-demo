from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
p=root/'ui/index.html';s=p.read_text(encoding='utf-8')
if 'src="/app.js"' not in s:
 backup=root/'iterations/v1-ui/index.html';backup.parent.mkdir(parents=True,exist_ok=True);backup.write_text(s,encoding='utf-8')
 s,count=re.subn(r'<script>.*?</script>','<script src="/app.js"></script>',s,flags=re.S);assert count==1
 s=s.replace('.variants{display:grid;grid-template-columns:repeat(4,1fr)','.variants{display:grid;grid-template-columns:repeat(var(--cols,4),1fr)')
 s=s.replace('<select id="brief">','<select id="dataset"><option value="v1">Первый эксперимент</option><option value="v2-development">Версия 2 · исходные брифы</option><option value="v2-validation">Версия 2 · новые брифы</option></select><select id="brief">',1)
 s=s.replace('<option value="method">','<option value="original_demo">Новые учебные примеры</option><option value="source_analysis">Новые разборы источников</option><option value="method">',1)
 s=s.replace('<input id="query"','<select id="search-format"><option value="caption">Подпись к изображению</option><option value="scenario">Жизненная сцена</option><option value="opening">Вступление</option><option value="company">О компании</option><option value="known">Подтверждение запроса</option><option value="explanation">Объяснение</option><option value="objection">Сомнение</option><option value="crossgoal">Будущие планы</option><option value="segmentation">Смена приоритета</option><option value="transition">Переход</option></select><input id="query"',1)
 s=s.replace('в подборке разные источники.','образцы отбираются по назначению и роли. Если подходящих нет, поиск возвращает пустую подборку.')
 s=s.replace('Сравниваем одну модель в четырех режимах.','Сравниваем исходный эксперимент и новые версии текста.')
 s=s.replace('сгенерированных вариантов','вариантов выбранной версии')
 p.write_text(s,encoding='utf-8')
print('UI now supports three versioned datasets and role-aware search')
