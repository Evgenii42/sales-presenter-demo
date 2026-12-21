"""Record actual public acceptance only; never change presentation or author refs."""
import datetime, importlib.util, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/release-apartment-r03.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
OUT=ROOT/'outputs/main-photo-closing-release-2026-12-21'
def read(name):return json.loads((OUT/name).read_bytes())
def main():
    release=read('publication.json');media=read('public-media-hashes.json')
    first=read('public-initial-media-timeout.json');remainder=read('public-remainder-checks.json')
    assert len(first['checks'])==70 and all(x['ok']for x in first['checks'])
    assert not remainder['errors'] and all(x['ok']for x in remainder['checks'])
    combined={x['name']:x for run in [first,remainder]for x in run['checks']}
    qa={'checks':list(combined.values()),'errors':[],'execution':'Two actual public browser contexts: first70successful assertions, then continuation fromE02.3 with repeated closing setup. No fixtures.','resolvedTransientFailure':{'firstErrors':first['errors'],'resolution':'E02.3 metadata passes in new context; remaining movies/author regression pass with90second network metadata allowance. Media bytes independently match exact publicSHA.'}}
    (OUT/'public-checks.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n','utf8')
    assert len(qa['checks'])>=129 and not qa['errors'] and all(x['ok']for x in qa['checks'])
    assert media['passed'] and len(media['checks'])==28 and all(x['ok']for x in media['checks'])
    refs=m.fresh();assert refs==release['after'],'Concurrent change: reconcile, never force'
    tasks=ROOT/'openspec/changes/main-photo-meeting-closing/tasks.md'
    tasks.write_text(tasks.read_text('utf8').replace('- [ ] Publish main only','- [x] Publish main only').replace('- [ ] Verify real Pages','- [x] Verify real Pages'),'utf8')
    acceptance={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'contentCommit':release['main'],'publicBrowserChecks':len(qa['checks']),'publicMediaHashes':28,'authorRefsUnchanged':True,'mainUrl':'https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.40-photo-closing1','ecotrailNewPhotos':0,'externalCatalogFiltersApplied':'not independently verified; official site401/403','plans':'official archived examples, not current available offers'}
    (OUT/'acceptance.json').write_text(json.dumps(acceptance,ensure_ascii=False,indent=2)+'\n','utf8')
    text='\n\nActual public acceptance complete: '+str(len(qa['checks']))+' unique browser assertions passed across two public contexts, covering both windows, all reachable film sources, exact chapters/durations/seek, client without controls, saved needs and stage8→closing. First run stopped after70successful checks on a45second E02.3metadata wait; a fresh context passed that film and all remaining tests with90second network allowance. Both initial failures retained, not counted as passed runs. All28 public WebM downloads match exact master SHA256 and length. Evgenii still selects and plays r03 family film through the new main runtime. Main content88f7c57cfd61984d02f607a23af6e02a491dccf6; all author refs unchanged. Ecotrail research obtained0new verified photos; no unrelated trail substituted.\n'
    for path in [OUT/'REPORT.md',ROOT/'docs/handoff/MAIN_PHOTO_CLOSING_2026_12_21.md',ROOT/'outputs/current-main-increment-2026-12-21/STATE.md']:
        path.write_text(path.read_text('utf8')+text,'utf8')
    owned=['tools/check-main-photo-closing.cjs','tools/check-main-photo-public-hashes.cjs','tools/record-main-photo-acceptance.py','openspec/changes/main-photo-meeting-closing/tasks.md','docs/handoff/MAIN_PHOTO_CLOSING_2026_12_21.md','outputs/current-main-increment-2026-12-21/STATE.md']
    owned += ['outputs/main-photo-closing-release-2026-12-21/'+x for x in ['publication.json','acceptance.json','public-checks.json','public-initial-deploy-checks.json','public-initial-media-timeout.json','public-remainder-checks.json','public-media-hashes.json','REPORT.md']]
    owned += ['outputs/ecotrail-context-2026-12-21/'+x for x in ['SOURCE_RECEIPT.json','README.md','yandex-photo-access.json']]
    commit=m.create(refs['refs/heads/main'],owned,{},'Record public main video and closing acceptance; retain ecotrail research')
    changed=set(m.m.git('diff-tree','--no-commit-id','--name-only','-r',refs['refs/heads/main'],commit).decode().splitlines());assert changed<=set(owned)
    for path in ['presentation-edits.json',m.P,'workspaces','team','media','content','index.html','client.html','manager.js','show.js','meeting-closing.js','meeting-closing.css','video-chapters-data.js','workspace-registry.json','team-state.json']:
        assert not m.m.git('diff',refs['refs/heads/main'],commit,'--',path),path
    assert m.fresh()==refs
    m.m.git('push','origin',commit+':refs/heads/main')
    after=m.fresh();assert after['refs/heads/main']==commit and all(after.get(k)==v for k,v in refs.items()if k!='refs/heads/main')
    (OUT/'acceptance-publication.json').write_text(json.dumps({'main':commit,'before':refs,'after':after,'contentUnchanged':True,'authorRefsUnchanged':True},indent=2)+'\n','utf8')
    m.m.git('update-ref','refs/heads/codex/main-photo-closing-2026-12-21',commit)
    print(json.dumps({'main':commit,'checks':len(qa['checks']),'media':28,'authorRefsUnchanged':True}))
if __name__=='__main__':main()
