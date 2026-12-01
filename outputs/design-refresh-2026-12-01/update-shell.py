from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
STATIC=ROOT/'outputs/eco-bunino-hugo/static'
for name in ['index.html','client.html']:
    p=STATIC/name
    s=p.read_text(encoding='utf-8-sig').replace('v=0.9.1','v=0.10.0')
    s=s.replace('<link rel="stylesheet" href="show.css?v=0.10.0">','<link rel="stylesheet" href="show.css?v=0.10.0">\n  <link rel="stylesheet" href="design.css?v=0.10.0">')
    s=s.replace('</head>','  <script src="design.js?v=0.10.0" defer></script>\n</head>')
    if name=='index.html':
        s=s.replace('<span class="app-mark" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg></span>','<img class="brand-symbol" src="media/ui/brand.svg" alt="Самолет" width="48" height="48">')
        s=s.replace('<b>Панель менеджера</b>','<div class="history-identity"><b>История</b><p id="run-progress" class="rail-progress"></p></div>')
        s=s.replace('<span id="manager-mode" class="mode">','<span id="manager-mode" class="mode sr-only">')
        s=s.replace('      <div class="rail-title">История v0.9.1</div>\n      <p id="run-progress" class="rail-progress"></p>\n','')
        s=s.replace('      <ol id="chapters" class="steps"></ol>\n','')
        s=s.replace('    <div class="connection" id="show-actions" hidden>','    <nav class="top-navigation" aria-label="Этапы истории"><ol id="chapters" class="steps"></ol></nav>\n    <div class="connection" id="show-actions" hidden>')
        # Keep existing event targets, move their container to a compact native disclosure.
        actionstart=s.index('      <span id="status"')
        actionend=s.index('    </div>\n  </header>',actionstart)
        oldactions=s[actionstart:actionend]
        client=re.search(r'      <a id="client-link".*?</a>',oldactions)[0]
        hub=re.search(r'      <button id="open-hub".*?</button>',oldactions)[0]
        oldactions=oldactions.replace(client,'').replace(hub,'')
        hub=hub.replace('Проекты ↔','<img src="media/ui/projects.svg" alt="" width="16" height="16">').replace('class="secondary"','class="icon-button" title="Проекты под запрос клиента" aria-label="Проекты под запрос клиента"')
        client=client.replace('Открыть клиентский экран ↗','<img src="media/ui/presentation.svg" alt="" width="16" height="16">').replace('class="button secondary"','class="button icon-button" title="Открыть клиентский экран" aria-label="Открыть клиентский экран"')
        s=s[:actionstart]+'      <details id="presentation-menu" class="presentation-menu"><summary>Репетиция <img src="media/ui/chevron.svg" alt="" width="16" height="16"></summary><div class="menu-content">'+oldactions+'<div id="rehearsal-slot"></div></div></details>\n'+hub+'\n'+client+'\n'+s[actionend:]
        s=s.replace('<section id="stage" class="stage" aria-label="Общий кадр"></section>','<section class="client-preview" aria-label="Предпросмотр клиентского экрана"><span class="audience-label">Видит клиент</span><section id="stage" class="stage" aria-label="Общий кадр"></section></section>')
        # The actual stage can contain whitespace/newline in this version.
        if 'class="client-preview"' not in s:
            s=re.sub(r'(<section id="stage".*?</section>)',r'<section class="client-preview" aria-label="Предпросмотр клиентского экрана"><span class="audience-label">Видит клиент</span>\1</section>',s,count=1,flags=re.S)
        proof=re.search(r'            <p id="cue-proof".*?</p>\n            <div id="cue-sources".*?</div>',s)[0]
        s=s.replace(proof,'')
        s=s.replace('          <details id="meeting-summary"','          <section class="knowledge-card" aria-labelledby="knowledge-title"><h2 id="knowledge-title">Справка по текущему слайду</h2>'+proof+'<p class="knowledge-empty">Источники и условия проверки появятся здесь по ходу истории.</p></section>\n          <details id="meeting-summary"')
        s=s.replace('      </aside>\n    </main>','      </aside>\n      <div id="pane-divider" class="pane-divider" role="separator" tabindex="0" aria-label="Ширина панели менеджера" aria-orientation="vertical" aria-valuemin="33" aria-valuemax="67" aria-valuenow="50" aria-controls="stage" title="Перетащите или используйте стрелки влево и вправо"></div>\n    </main>')
    else:
        s=re.sub(r'<div class="app-identity">.*?</div>', '<div class="app-identity"><img class="client-brand" src="media/ui/brand-full.svg" alt="Самолет" width="310" height="48"><span id="client-mode" class="mode" hidden></span></div>',s,count=1,flags=re.S)
    p.write_text(s,encoding='utf8')
print('Updated HTML shells; scenario data unchanged')
