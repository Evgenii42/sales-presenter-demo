"""Copy Maria's frozen stage six into current final, without editing author refs."""
import argparse,copy,datetime,hashlib,json,pathlib,re,subprocess,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/maria-to-final-stage-six-2026-12-18'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def text(*args):return git(*args).decode().strip()
def save(name,v):(OUT/name).write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def sid(k):
    if k.startswith(('$slide:','$node:','$screen:','$label:')):return k.split(':',1)[1]
    if k.startswith('['):return json.loads(k)[1]
    return None
def plan():
    OUT.mkdir(exist_ok=True,parents=True);assert not (OUT/'plan.json').exists(),'Inspect the frozen plan before repeating'
    sourceRef='codex/edit/marial';sourcePath='workspaces/marial/presentation-edits.json'
    sourceSha=text('rev-parse','origin/'+sourceRef);targetSha=text('rev-parse','origin/main')
    source=json.loads(git('show',sourceSha+':'+sourcePath));before=json.loads(git('show',targetSha+':presentation-edits.json'))
    assert json.loads((ROOT/'presentation-edits.json').read_bytes())==before,'Local unpublished final changes exist'
    raw=(ROOT/'brand-public.js').read_text(encoding='utf-8');brand=json.loads(raw[raw.index('{'):raw.index('\n};')+2]);stage=brand['experiences']['6'];ids=set(stage['scenes'])
    for prefix in stage['legacyBranches']:ids.update(f'{prefix}.{i+1}' for i in range(brand['branchLengths'][prefix]))
    for doc in [source,before]:ids.update(k.split(':',1)[1] for k,r in doc['scenes'].items() if k.startswith(('$slide:','$node:')) and str(r['fields'].get('stage'))=='6')
    scoped=lambda k:sid(k) in ids
    selected={k:copy.deepcopy(v) for k,v in source['scenes'].items() if scoped(k)};candidate=copy.deepcopy(before)
    candidate['scenes']={k:v for k,v in candidate['scenes'].items() if not scoped(k)};candidate['scenes'].update(selected)
    navkeys={p+i for i in ids for p in ['nav-title-','nav-detail-']};g=candidate['scenes'].setdefault('$global',{'fields':{},'objects':[],'images':{}})
    g['fields']={k:v for k,v in g['fields'].items() if k not in navkeys};g['fields'].update({k:v for k,v in source['scenes'].get('$global',{}).get('fields',{}).items() if k in navkeys})
    graph='story-links-six'
    if graph in source['layout']:candidate['layout'][graph]=copy.deepcopy(source['layout'][graph])
    else:candidate['layout'].pop(graph,None)
    for k in ['hidden-slides','skipped-slides']:
        values=[i for i in before['layout'].get(k,[]) if i not in ids]+[i for i in source['layout'].get(k,[]) if i in ids]
        if values or k in before['layout'] or k in source['layout']:candidate['layout'][k]=list(dict.fromkeys(values))
        else:candidate['layout'].pop(k,None)
    for k in set(before['scenes'])|set(candidate['scenes']):
        if not scoped(k) and k!='$global':assert before['scenes'].get(k)==candidate['scenes'].get(k),k
    assert {k:v for k,v in before['scenes'].get('$global',{}).get('fields',{}).items() if k not in navkeys}=={k:v for k,v in g['fields'].items() if k not in navkeys}
    for k in set(before['layout'])|set(candidate['layout']):
        if k not in [graph,'hidden-slides','skipped-slides']:assert before['layout'].get(k)==candidate['layout'].get(k),k
    removed={sid(k) for k in before['scenes'] if scoped(k)}-{sid(k) for k in selected}
    for k,edges in candidate['layout'].items():
        if k!=graph and (k=='route-links' or k.startswith('story-links-')):assert not any(set(e.split('|')[:2])&removed for e in edges),k
    paths={i['src'] for r in selected.values() for i in r.get('images',{}).values() if i.get('src','').startswith('media/')};media={};new=[]
    for path in sorted(paths):
        assert re.fullmatch(r'media/[A-Za-z0-9_./-]+\.(webp|webm|png|jpg|svg)',path) and '..' not in path
        data=git('show',sourceSha+':'+path);blob=text('rev-parse',sourceSha+':'+path)
        oldBlob=subprocess.run(['git','rev-parse','--verify',targetSha+':'+path],cwd=ROOT,capture_output=True,text=True)
        if not oldBlob.returncode:assert oldBlob.stdout.strip()==blob,'Main media collision: '+path
        dest=ROOT/path
        if dest.exists():assert dest.read_bytes()==data,'Local media collision: '+path
        else:dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(data);new.append(path)
        media[path]={'blob':blob,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
    candidate.update(revision=str(uuid.uuid4()),updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
    changed=sorted(k for k in set(before['scenes'])|set(candidate['scenes']) if before['scenes'].get(k)!=candidate['scenes'].get(k))
    info={'sourceRef':sourceRef,'sourcePath':sourcePath,'sourceSha':sourceSha,'targetRef':'main','targetSha':targetSha,'sourceRevision':source['revision'],'baseRevision':before['revision'],'revision':candidate['revision'],'scopeIds':sorted(ids),'sourceRecords':len(selected),'changedKeys':changed,'navKeys':sorted(navkeys),'removedTargetOnlyIds':sorted(removed),'media':media,'newMedia':new,'sourceSkipped':[i for i in source['layout'].get('skipped-slides',[]) if i in ids],'preserved':['all other stages and graphs','stage-five speech/supplement fields','all other navigation fields','all author refs, workspaces and bases']}
    save('source.json',source);save('before.json',before);save('candidate.json',candidate);save('plan.json',info)
    print(json.dumps({k:info[k] for k in ['sourceSha','targetSha','sourceRecords','removedTargetOnlyIds','newMedia']},ensure_ascii=False));print('Changed records:',len(changed),'Media:',len(media))
def apply():
    info=json.loads((OUT/'plan.json').read_bytes());before=json.loads((OUT/'before.json').read_bytes());candidate=json.loads((OUT/'candidate.json').read_bytes())
    assert not (OUT/'applied.json').exists(),'Do not repeat an applied plan'
    assert text('rev-parse','origin/main')==info['targetSha'],'Main changed; reconcile first'
    assert text('rev-parse','origin/'+info['sourceRef'])==info['sourceSha'],'Maria changed; replan first'
    assert json.loads((ROOT/'presentation-edits.json').read_bytes())==before,'Local final changed; reconcile first'
    for path,r in info['media'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==r['sha256']
    (ROOT/'presentation-edits.json').write_bytes((json.dumps(candidate,ensure_ascii=False,indent=2)+'\n').encode())
    save('applied.json',{'baseRevision':before['revision'],'revision':candidate['revision'],'sourceSha':info['sourceSha'],'targetSha':info['targetSha'],'changedKeys':info['changedKeys'],'otherStagesPreserved':True,'authorsNotWritten':True});print(candidate['revision'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['plan','apply']);args=p.parse_args();plan() if args.phase=='plan' else apply()
