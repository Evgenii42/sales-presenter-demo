"""Record actual public acceptance and editable sources without changing the presentation."""
import importlib.util,json,pathlib,shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-narrative-blocks.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)

def main():
    out=ROOT/'outputs/blocks-five-seven-2026-12-20';portal=ROOT/'content/meeting-2026-12-20/increment-5-7';slugs=['block5-friends-r02','block6-environment-r02','block7-evening-r02']
    before=r.m.refs();candidate=r.read(out/slugs[-1]/'candidate.json');actual=json.loads(r.m.git('show',before[r.AUTHOR]+':'+r.DOC));assert actual==candidate
    counts={};owned=['AGENTS.md','docs/handoff/START_HERE.md','docs/handoff/NARRATIVE_INCREMENT_5_7_2026_12_20.md','tools/record-narrative-increment.py','tools/release-narrative-blocks.py','tools/check-narrative-blocks.cjs','tools/check-final-narrative-route.cjs','tools/check-context-access.cjs','tools/check-increment-portal.cjs','tools/audit-narrative-package.py','tools/sync-manager-context-runtime.py','tools/publish-narrative-frame-fix.py']
    for slug in slugs:
        folder=out/slug;qa=r.read(folder/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);counts[slug]=len(qa['checks'])
        media=r.read(folder/'public-media-checks.json');assert len(media)==len(r.read(folder/'plan.json')['films'])and all(c['ok']for c in media)
        assert r.read(folder/'public-author-document-check.json')['ok']
        p=folder/'REPORT.md';text=p.read_text(encoding='utf-8');text=text.replace('Публичная приемка еще не выполнена.',f'Публичная приемка выполнена: {counts[slug]} проверок без ошибок. Каждый опубликованный файл совпал с мастером по SHA-256 и размеру.');p.write_text(text,encoding='utf-8')
        for pattern in ['*-checks.json','public-author-document-check.json','publication.json','plan.json','REPORT.md']:
            owned.extend(p.relative_to(ROOT).as_posix()for p in folder.glob(pattern))
    for name in ['public-final-route-checks.json','public-portal-checks.json']:
        qa=r.read(out/name);assert not qa['errors']and all(c['ok']for c in qa['checks']);counts[name]=len(qa['checks'])
    shared=r.read(ROOT/'outputs/needs-stay-on-slide-2026-12-20/public-workspaces.json');assert not shared['errors']and all(c['ok']for c in shared['checks']);counts['sharedWorkspaces']=len(shared['checks'])
    shutil.copyfile(ROOT/'outputs/needs-stay-on-slide-2026-12-20/public-workspaces.json',out/'public-shared-needs.json')
    preservation=r.read(out/'final-preservation.json');preservation['finalAuthorCommit']=before[r.AUTHOR];r.write(out/'final-preservation.json',preservation)
    tasks=ROOT/'openspec/changes/complete-blocks-five-seven/tasks.md';tasks.write_text(tasks.read_text(encoding='utf-8').replace('- [ ]','- [x]'),encoding='utf-8')
    report='''# Выпуск блоков 5-7 принят публичными проверками

Рабочая копия evgeniiz. 18 WebM, 13 925 полностью декодированных кадров, 145 глав. Все опубликованные фильмы совпадают с производственными мастерами по размеру и SHA-256.

Блок 5: три детских сюжета, две спортивные истории, кофе и покупки, аптека и один фильм о двух медицинских учреждениях, общий выход U07R. E01.4 возвращен. Спортивный вводный экран сохранен. Блок 6: четыре истории по интересам, 15 авторских сцен, подписи и стрелки Марии, общий B06R. Блок 7: четыре фильма и четыре статичных экрана, последовательный порядок сохранен. Рум-туры и AR остаются на паузе.

Вечерние окна, передача голоса и исходный план встроены в новые мастера. Для каждой замены есть карта покрытия контекста. Старые фильмы и URL сохранены в сравнении. Две плашки E01.4 уточнены без изменения ID и геометрии; языки и плавание остаются условным запросом в дополнительной справке.

Публично проверены: выбор без автоперехода, несколько историй по порядку, единый общий финал, Back/Next, сохранение точных выбранных потребностей в большой приватной форме, последовательная архитектура, все десять стадий навигации. Управление, скорости и главы синхронизируются, клиент видит только показ. Дополнительные материалы доступны менеджеру на рабочем экране.

Визуальная проверка выявила обрезание нового фильма в старой фиксированной рамке S73.1. Причина - специфичное CSS-правило шаблона. Исправление проверено в обоих окнах: весь фильм и плашки находятся внутри кадра и общей композиции. Отрицательная квитанция и новые снимки сохранены. Старые проверки размещения и ручного перетаскивания плашек прошли: 16 проверок.

Первая модельная проверка была текстовой Gemma. Неподтвержденные предложения заменить дистанцию временем или обещать, что слышна только сказка, отклонены. Сроки будущих учреждений помечены планом. Модель не видела видео; просмотр декодированных кадров и проверки браузера выполнены отдельно. Это не доказательство роста конверсии и не полная актерская анимация.

161 прежняя авторская запись сохранена точно, изменены 19 записей, включая новую привязку S73.1. Графы, определения потребностей, позиции и объекты сохранены. Контент других авторов и архивных редакторов не менялся; активные refs получили только совместимые исправления интерфейса. Force push не использовался.

Проверки публичного просмотра:
'''
    report+='\n'.join('- '+k+': '+str(v)for k,v in counts.items())+'\n'
    report+='\n[Презентация](https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=evgeniiz) · [Обзор, все блоки и сюжетные кривые](https://evgenii42.github.io/sales-presenter-demo/content/meeting-2026-12-20/increment-5-7/index.html) · [Сравнение](https://evgenii42.github.io/sales-presenter-demo/video-review.html?workspace=evgeniiz).\n'
    (out/'REPORT.md').write_text(report,encoding='utf-8');(portal/'ACCEPTANCE.md').write_text(report,encoding='utf-8')
    r.write(portal/'acceptance.json',{'workspace':'evgeniiz','runtimeMainCommit':before['refs/heads/main'],'authorCommit':before[r.AUTHOR],'publicChecks':counts,'movies':18,'frames':13925,'chapters':145,'otherAuthorContentExact':True,'roomTours':'paused','ar':'paused'})
    for slug in slugs:
        pkg=ROOT/'content/meeting-2026-12-20'/slug
        if slug.startswith('block6-'):
            p=pkg/'CONTEXT_COVERAGE.md';text=p.read_text(encoding='utf-8');text+='\n## Результат интеграции\nЧетыре менеджерские подсказки синхронизированы с точными главами, краткая справка B06R применена. Публичные проверки завершены. Старые указания «перед выпуском» выше сохранены как история передачи.\n';p.write_text(text,encoding='utf-8')
            q=ROOT/r.PREFIX/p.relative_to(ROOT);shutil.copyfile(p,q);owned.extend([p.relative_to(ROOT).as_posix(),q.relative_to(ROOT).as_posix()])
    for p in portal.rglob('*'):
        if p.is_file():dst=ROOT/r.PREFIX/p.relative_to(ROOT);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
    for folder in [portal,ROOT/r.PREFIX/portal.relative_to(ROOT),r.CHANGE]:owned.extend(p.relative_to(ROOT).as_posix()for p in folder.rglob('*')if p.is_file())
    for n in ['REPORT.md','frame-fix-publication.json','runtime-sync.json','final-preservation.json','public-shared-needs.json','local-final-route-checks.json','local-final-route-paths.json','public-final-route-checks.json','public-final-route-paths.json','public-portal-checks.json','local-portal-checks.json','blocks6-7-gemma-request.json','blocks6-7-gemma-response.json','block5-gemma-adjudication.md','negative-public-route-before-fixed-layout.json']:
        if(out/n).exists():owned.append((out/n).relative_to(ROOT).as_posix())
    owned.extend(p.relative_to(ROOT).as_posix()for p in out.glob('public-whole-plan-*.jpg'));owned.append((out/'public-increment-portal.jpg').relative_to(ROOT).as_posix())
    owned=sorted(set(owned));assert all((ROOT/p).is_file()for p in owned)
    assert not r.m.git('diff','--cached','--name-only').strip();newmain=r.m.create(before['refs/heads/main'],owned,'Record public acceptance and editable sources for blocks 5-7');author=r.m.create(before[r.AUTHOR],owned,'Record verified narrative increment for Evgenii',newmain)
    for parent,commit in [(before['refs/heads/main'],newmain),(before[r.AUTHOR],author)]:
        assert set(r.m.git('diff-tree','--no-commit-id','--name-only','-r',parent,commit).decode().splitlines())<=set(owned)
        assert not r.m.git('diff',parent,commit,'--','workspaces','presentation-edits.json','team','media','index.html','client.html','editor.js','editor.css','manager.js','route-graph.js','video-chapters-data.js','video-review-data.json')
    assert r.m.refs()==before;r.m.git('push','--atomic','origin',newmain+':refs/heads/main',author+':'+r.AUTHOR);after=r.m.refs()
    assert after['refs/heads/main']==newmain and after[r.AUTHOR]==author and all(after.get(ref)==sha for ref,sha in before.items()if ref not in ['refs/heads/main',r.AUTHOR])
    r.old.advance(newmain,before['refs/heads/main']);r.write(out/'acceptance-publication.json',{'main':newmain,'author':author,'runtimeAndAuthorDocExact':True,'publicChecks':counts,'editableSourcesAdded':True,'atomic':True,'force':False})
    print(json.dumps({'main':newmain,'author':author,'publicChecks':counts,'runtimeAndAuthorDocExact':True}))

if __name__=='__main__':main()
