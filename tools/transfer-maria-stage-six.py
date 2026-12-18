"""Replace only stage six in Nikita's published document; append a non-force commit."""
import argparse,base64,copy,datetime,hashlib,json,os,pathlib,re,subprocess,urllib.parse,urllib.request,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/maria-to-nikita-stage-six-2026-12-17'
API='https://api.github.com/repos/Evgenii42/sales-presenter-demo'

def git(*args,raw=False):
    value=subprocess.check_output(['git',*args],cwd=ROOT)
    return value if raw else value.decode('utf-8')

def write(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def sid(key):
    if key.startswith(('$slide:','$node:','$screen:','$label:')):return key.split(':',1)[1]
    try:
        value=json.loads(key)
        return value[1] if isinstance(value,list) and len(value)>1 else None
    except (ValueError,TypeError):return None

def plan():
    OUT.mkdir(exist_ok=True,parents=True)
    registry=json.loads((ROOT/'workspace-registry.json').read_text(encoding='utf-8'))
    authors={w['id']:w for w in registry['workspaces']}
    source,target=authors['marial'],authors['nikitas']
    for w in [source,target]:
        assert w['ref']=='codex/edit/'+w['id'] and w['path']==f"workspaces/{w['id']}/presentation-edits.json"
    shas={w['id']:git('rev-parse','origin/'+w['ref']).strip() for w in [source,target]}
    src=json.loads(git('show',shas['marial']+':'+source['path']))
    old=json.loads(git('show',shas['nikitas']+':'+target['path']))
    text=(ROOT/'brand-public.js').read_text(encoding='utf-8')
    brand=json.loads(text[text.index('{'):text.index('\n};')+2])
    stage=brand['experiences']['6']
    ids=set(stage['scenes'])
    for prefix in stage['legacyBranches']:
        ids.update(f'{prefix}.{i+1}' for i in range(brand['branchLengths'][prefix]))
    for doc in [src,old]:
        ids.update(key.split(':',1)[1] for key,record in doc['scenes'].items() if key.startswith(('$slide:','$node:')) and str(record['fields'].get('stage'))=='6')
    scoped=lambda key:sid(key) in ids
    selected={key:copy.deepcopy(value) for key,value in src['scenes'].items() if scoped(key)}
    result=copy.deepcopy(old)
    result['scenes']={key:value for key,value in result['scenes'].items() if not scoped(key)}
    result['scenes'].update(selected)
    # Navigation text is stored in the shared record; transfer only this stage's fields.
    navkeys={f'{prefix}{ident}' for ident in ids for prefix in ['nav-title-','nav-detail-']}
    glob=result['scenes'].setdefault('$global',{'fields':{},'objects':[],'images':{}})
    glob['fields']={key:value for key,value in glob['fields'].items() if key not in navkeys}
    glob['fields'].update({key:value for key,value in src['scenes'].get('$global',{}).get('fields',{}).items() if key in navkeys})
    graph='story-links-six'
    if graph in src['layout']:result['layout'][graph]=copy.deepcopy(src['layout'][graph])
    else:result['layout'].pop(graph,None)
    for key in ['hidden-slides','skipped-slides']:
        merged=[i for i in old['layout'].get(key,[]) if i not in ids]+[i for i in src['layout'].get(key,[]) if i in ids]
        if merged or key in old['layout'] or key in src['layout']:result['layout'][key]=list(dict.fromkeys(merged))
        else:result['layout'].pop(key,None)
    result.update(revision=str(uuid.uuid4()),updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
    # Reject any unexpected modifications or dangling cross-stage transitions.
    for key in set(old['scenes'])|set(result['scenes']):
        if not scoped(key) and key!='$global':assert old['scenes'].get(key)==result['scenes'].get(key),key
    assert {k:v for k,v in old['scenes'].get('$global',{}).get('fields',{}).items() if k not in navkeys}=={k:v for k,v in glob['fields'].items() if k not in navkeys}
    for key in set(old['layout'])|set(result['layout']):
        if key not in [graph,'hidden-slides','skipped-slides']:assert old['layout'].get(key)==result['layout'].get(key),key
    removed_ids={sid(k) for k in old['scenes'] if scoped(k)}-{sid(k) for k in selected}
    for key,links in result['layout'].items():
        if key!=graph and (key=='route-links' or key.startswith('story-links-')):
            assert not any(set(line.split('|')[:2])&removed_ids for line in links),key
    paths={image['src'] for record in selected.values() for image in record.get('images',{}).values() if image['src'].startswith('media/')}
    media={}
    for path in sorted(paths):
        assert re.fullmatch(r'media/[A-Za-z0-9_./-]+\.(webp|webm|png|jpg|svg)',path) and '..' not in path
        blob=git('rev-parse',shas['marial']+':'+path).strip()
        for ref in [shas['nikitas'],'origin/main']:
            found=subprocess.run(['git','rev-parse','--verify',ref+':'+path],cwd=ROOT,capture_output=True,text=True)
            if not found.returncode:assert found.stdout.strip()==blob,'Media collision: '+path
        local=ROOT/path
        data=git('show',shas['marial']+':'+path,raw=True)
        if local.exists():assert local.read_bytes()==data,'Local media collision: '+path
        else:local.parent.mkdir(exist_ok=True,parents=True);local.write_bytes(data)
        media[path]=blob
    changed=[key for key in set(old['scenes'])|set(result['scenes']) if old['scenes'].get(key)!=result['scenes'].get(key)]
    info={'source':{**source,'sha':shas['marial']},'target':{**target,'sha':shas['nikitas']},'mainBefore':git('rev-parse','origin/main').strip(),'scopeIds':sorted(ids),'sourceRecords':len(selected),'changedKeys':sorted(changed),'removedTargetOnlyIds':sorted(removed_ids),'media':media,'sourceGraph':src['layout'].get(graph),'sourceSkipped':[i for i in src['layout'].get('skipped-slides',[]) if i in ids],'preserved':['all other stage records','all other stage graphs','other navigation fields','author base.json','main final presentation','Maria ref']}
    write('source.json',src);write('target-before.json',old);write('candidate.json',result);write('plan.json',info)
    print(json.dumps({k:info[k] for k in ['sourceRecords','removedTargetOnlyIds','sourceSkipped']},ensure_ascii=False));print('Changed records:',len(changed),'Media files:',len(media))

def apply():
    info=json.loads((OUT/'plan.json').read_text(encoding='utf-8'))
    env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'Never'}
    cred=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath=Evgenii42/sales-presenter-demo.git\n\n',cwd=ROOT,capture_output=True,text=True,env=env,timeout=20)
    if cred.returncode:raise RuntimeError('No non-interactive Git credential available')
    values=dict(line.split('=',1) for line in cred.stdout.splitlines() if '=' in line)
    auth='Basic '+base64.b64encode((values.get('username','git')+':'+values['password']).encode()).decode()
    def api(method,path,body=None):
        request=urllib.request.Request(API+path,method=method,headers={'User-Agent':'PresenterStageTransfer','Authorization':auth,'Accept':'application/vnd.github+json','Content-Type':'application/json'},data=None if body is None else json.dumps(body).encode())
        with urllib.request.urlopen(request,timeout=60) as response:return json.load(response)
    head=lambda ref:api('GET','/git/ref/heads/'+urllib.parse.quote(ref,safe=''))['object']['sha']
    parent=info['target']['sha'];ref=info['target']['ref']
    assert head(ref)==parent,'Nikita published new changes; replan before writing'
    assert head(info['source']['ref'])==info['source']['sha'],'Maria published new changes; replan before writing'
    document=(OUT/'candidate.json').read_text(encoding='utf-8')
    # Only the target document and media blobs change; its base and application stay intact.
    entries=[{'path':info['target']['path'],'mode':'100644','type':'blob','content':document}]
    entries.extend({'path':path,'mode':'100644','type':'blob','sha':blob} for path,blob in info['media'].items())
    tree=api('POST','/git/trees',{'base_tree':api('GET','/git/commits/'+parent)['tree']['sha'],'tree':entries})
    commit=api('POST','/git/commits',{'message':'Replace Nikita landscaping block with Maria published stage six','tree':tree['sha'],'parents':[parent]})
    write('prepared-commit.json',{'before':parent,'after':commit['sha'],'ref':ref})
    assert head(ref)==parent,'Nikita changed while preparing commit; refusing update'
    api('PATCH','/git/refs/heads/'+urllib.parse.quote(ref,safe=''),{'sha':commit['sha'],'force':False})
    receipt={'before':parent,'after':head(ref),'ref':ref,'source':info['source']['sha'],'sourceUnchanged':head(info['source']['ref'])==info['source']['sha'],'mainUnchanged':head('main')==info['mainBefore']}
    write('receipt.json',receipt);assert receipt['after']==commit['sha'];print(json.dumps(receipt))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    apply() if args.apply else plan()
