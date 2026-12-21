"""Reproject four Maria arrows onto the same image in the latest main layout."""
import argparse,copy,datetime,importlib.util,json,pathlib,subprocess,urllib.request,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('release',ROOT/'tools/publish-video-review-increment.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
OUT=ROOT/'outputs/restore-maria-arrows-2026-12-21';P=m.PREFIX;CHANGE=ROOT/'openspec/changes/restore-maria-image-arrows'
def owned():
    paths=['presentation-edits.json',P+'presentation-edits.json','tools/restore-maria-arrows.py','tools/inspect-maria-arrows.cjs','tools/check-maria-arrows.cjs']
    paths.extend(p.relative_to(ROOT).as_posix() for folder in [OUT,CHANGE] for p in folder.rglob('*')if p.is_file()and not p.name.startswith('publication'))
    return sorted(set(paths))
def prepare():
    refs=m.refs();head=m.git('rev-parse','HEAD').decode().strip()
    assert m.read(ROOT/'presentation-edits.json')==json.loads(m.git('show',head+':presentation-edits.json')),'Unpublished local edits need reconciliation'
    before=json.loads(m.git('show',refs['refs/heads/main']+':presentation-edits.json'))
    maria=json.loads(m.git('show',refs['refs/heads/codex/edit/marial']+':workspaces/marial/presentation-edits.json'))
    assert before==m.read(OUT/'before.json')and maria==m.read(OUT/'maria.json'),'Snapshots changed: recapture reference geometry'
    rows=m.read(OUT/'reference-geometry.json');a=next(x for x in rows if x['name']=='maria');b=next(x for x in rows if x['name']=='before')
    assert a['src']==b['src']and a['natural']==b['natural']and a['fit']==b['fit']=='cover'
    def image_box(row):
        im=row['image'];w,h=row['natural'];scale=max(im['w']/w,im['h']/h)
        return {'x':im['x']+(im['w']-w*scale)/2,'y':im['y']+(im['h']-h*scale)/2,'w':w*scale,'h':h*scale}
    ia,ib=image_box(a),image_box(b)
    key=next(k for k in before['scenes']if k.startswith('[')and json.loads(k)[1]=='U01'and json.loads(k)[4]==0)
    assert key in maria['scenes']
    def point(x,y):
        cx=a['canvas']['x']+x*a['canvas']['w']/1000;cy=a['canvas']['y']+y*a['canvas']['h']/1000
        u=(cx-ia['x'])/ia['w'];v=(cy-ia['y'])/ia['h']
        return (ib['x']+u*ib['w']-b['canvas']['x'])/b['canvas']['w']*1000,(ib['y']+v*ib['h']-b['canvas']['y'])/b['canvas']['h']*1000
    doc=copy.deepcopy(before);source={o['id']:o for o in maria['scenes'][key]['objects']if o['kind']=='arrow'};changed=[]
    for obj in doc['scenes'][key]['objects']:
        if obj['id']not in source:continue
        original=source[obj['id']];assert obj==original,'Arrow edited since source: reconcile explicitly'
        x,y=point(original['x'],original['y']);x2,y2=point(original['x']+original['w'],original['y']+original['h'])
        obj.update(x=x,y=y,w=x2-x,h=y2-y);changed.append(obj['id'])
    assert len(changed)==4
    doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    m.write(OUT/'candidate.json',doc);m.write(OUT/'plan.json',{'refs':refs,'localHead':head,'key':key,'ids':changed,'sourceImage':a['src'],'sourceImageBox':ia,'targetImageBox':ib,'sourceCanvas':a['canvas'],'targetCanvas':b['canvas'],'scope':'Only x/y/w/h of four existing arrows in U01 variant0; all other content preserved'})
    m.write(OUT/'local-before-remote-sync.json',m.read(ROOT/'presentation-edits.json'))
    for p in ['presentation-edits.json',P+'presentation-edits.json']:m.write(ROOT/p,doc)
    print('Four arrows reprojected from Maria image pixels; current main text and all other records preserved')
def review():
    prompt='''Первое локальное ревью Gemma. Только текстовая проверка, без баллов. Задача: пользователь сейчас в main и просит вернуть стрелки одного слайда к исходному расположению Марии. Удалили intro над фото, поэтому фото сдвинулось вверх, а 4 SVG стрелки в координатах всего canvas1200x1000 остались прежними. Maria/final используют один и тот же image src, natural1440x1080 и object-fit:cover/center. Скрипт переводит обе точки каждой исходной стрелки через фактические crop+rendered image pixels в текущий canvas, не меняет подписи/текст/фото/прочие объекты/граф/другие авторы. Фото в обоих состояниях имеет ту же ширину, поэтому фактически получается dy≈-87.75 в нормированных координатах canvas. Сверка в браузере выполнится по UV фактических наконечников и начал в raw image на двух размерах и обоих окнах. Проверь формулу/риски потери ручных правок/границы. До3 конкретных замечаний либо нет блокеров.\n'''+(ROOT/'tools/restore-maria-arrows.py').read_text('utf-8')[:7000]
    body={'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}], 'temperature':.1,'max_tokens':1200};m.write(OUT/'gemma-request.json',body)
    req=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=300)as response:raw=response.read()
        (OUT/'gemma-response.json').write_bytes(raw);print(json.loads(raw)['choices'][0]['message']['content'])
    except Exception as e:(OUT/'gemma-error.txt').write_text(str(e),'utf-8');raise
def verify():
    plan=m.read(OUT/'plan.json');assert m.refs()==plan['refs'],'Remote edited: reconcile before push'
    assert m.git('rev-parse',plan['refs']['refs/heads/main']+':'+plan['sourceImage'])==m.git('rev-parse',plan['refs']['refs/heads/codex/edit/marial']+':'+plan['sourceImage']),'Photo blob differs between refs'
    before=m.read(OUT/'before.json');d=m.read(OUT/'candidate.json');restored=copy.deepcopy(d);restored['revision']=before['revision'];restored['updatedAt']=before['updatedAt']
    old={o['id']:o for o in before['scenes'][plan['key']]['objects']}
    for o in restored['scenes'][plan['key']]['objects']:
        if o['id']in plan['ids']:
            for f in ['x','y','w','h']:o[f]=old[o['id']][f]
    assert restored==before,'Unrelated content changed'
    assert m.read(ROOT/'presentation-edits.json')==m.read(ROOT/P/'presentation-edits.json')==d
    qa=m.read(OUT/'local-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks'])
    assert m.read(OUT/'gemma-response.json')['choices'][0]['message']['content'].strip()
    assert not m.git('diff','--cached','--name-only').strip()
def publish():
    verify();plan=m.read(OUT/'plan.json');refs=plan['refs'];paths=owned()
    main=m.create(refs['refs/heads/main'],paths,'Restore Maria arrow targets on the main project overview')
    assert set(m.git('diff-tree','--no-commit-id','--name-only','-r',refs['refs/heads/main'],main).decode().splitlines())<=set(paths)
    for p in ['workspaces','media','team','workspace-registry.json','manager.js','editor.js']:assert not m.git('diff',refs['refs/heads/main'],main,'--',p)
    assert m.refs()==refs
    m.git('push','origin',main+':refs/heads/main');after=m.refs();assert after['refs/heads/main']==main and all(v==after.get(k)for k,v in refs.items()if k!='refs/heads/main')
    branch=m.git('symbolic-ref','-q','HEAD').decode().strip();assert branch.startswith('refs/heads/codex/')
    m.git('update-ref',branch,main,plan['localHead']);m.git('reset','--mixed',main)
    m.write(OUT/'publication.json',{'main':main,'before':refs,'after':after,'otherAuthorsUnchanged':True,'force':False})
    print(json.dumps({'main':main,'onlyFourArrowsChanged':True,'otherAuthorsUnchanged':True}))
def record():
    release=m.read(OUT/'publication.json');refs=m.refs();assert refs==release['after']
    qa=m.read(OUT/'public-checks.json');assert not qa['errors']and all(c['ok']for c in qa['checks']);assert m.read(OUT/'public-document.json')['exact']
    paths=['tools/restore-maria-arrows.py','openspec/changes/restore-maria-image-arrows/tasks.md']+[(OUT/n).relative_to(ROOT).as_posix()for n in ['REPORT.md','publication.json','public-checks.json','public-document.json','public-deploy-attempts.json','public-manager.jpg','public-client.jpg']]
    main=m.create(refs['refs/heads/main'],paths,'Record public acceptance of the restored Maria arrows')
    for p in ['presentation-edits.json','workspaces','media','team',P+'presentation-edits.json']:assert not m.git('diff',refs['refs/heads/main'],main,'--',p)
    assert m.refs()==refs
    m.git('push','origin',main+':refs/heads/main');after=m.refs();assert after['refs/heads/main']==main and all(v==after.get(k)for k,v in refs.items()if k!='refs/heads/main')
    branch=m.git('symbolic-ref','-q','HEAD').decode().strip();m.git('update-ref',branch,main,refs['refs/heads/main']);m.git('reset','--mixed',main)
    m.write(OUT/'publication-acceptance.json',{'main':main,'metadataOnly':True,'publicChecks':len(qa['checks']),'otherAuthorsUnchanged':True})
    print(json.dumps({'main':main,'metadataOnly':True}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','review','verify','publish','record']);globals()[p.parse_args().mode]()
