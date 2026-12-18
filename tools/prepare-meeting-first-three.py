"""Apply the approved meeting composition only to the first three final stages."""
import copy,datetime,hashlib,json,pathlib,re,subprocess,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/meeting-first-three-2026-12-17'
OUT.mkdir(exist_ok=True,parents=True)

def git(*args,raw=False):
    data=subprocess.check_output(['git',*args],cwd=ROOT)
    return data if raw else data.decode('utf-8')

def save(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def compiled(name):
    text=(ROOT/name).read_text(encoding='utf-8')
    return json.loads(text[text.index('{'):text.index('\n};')+2])

def parts(key):
    try:
        value=json.loads(key)
        return value if isinstance(value,list) and len(value)>=6 else None
    except ValueError:return None

def base_record(doc,ident):
    found=[(key,value) for key,value in doc['scenes'].items() if (p:=parts(key)) and p[0]=='eko-bunino' and p[1]==ident and p[2]=='brand' and p[4]==0]
    assert len(found)==1,(ident,len(found))
    return found[0]

registry=json.loads((ROOT/'workspace-registry.json').read_text(encoding='utf-8'))
authors={w['id']:w for w in registry['workspaces']}
source={}
for ident in ['final','marial','nikitas']:
    w=authors[ident];sha=git('rev-parse','origin/'+w['ref']).strip()
    source[ident]={'sha':sha,'path':w['path'],'ref':w['ref'],'doc':json.loads(git('show',sha+':'+w['path']))}
old=source['final']['doc'];assert old==json.loads((ROOT/'presentation-edits.json').read_text(encoding='utf-8')),'Local final does not match latest main'
doc=copy.deepcopy(old);brand=compiled('brand-public.js');manager=compiled('brand-manager.js')
changes={};media={};changed_keys=set()
for ident in ['P01','P02','U01']:
    source_key,maria=base_record(source['marial']['doc'],ident)
    _,nikita=base_record(source['nikitas']['doc'],ident)
    record=copy.deepcopy(maria)
    record['fields']={key:value for key,value in record['fields'].items() if not key.startswith('manager-')}
    record['fields'].update({key:value for key,value in nikita['fields'].items() if key.startswith('manager-')})
    # Explicit empty Nikita fields remain empty; absent manager fields use the shared base.
    for key in ['cue','action','proof','title']:
        record['fields'].setdefault('manager-cue'+('' if key=='cue' else '-'+key),manager['scenes'][ident].get(key,''))
    # Keep the complete right-hand composition from Maria, including base fallback copy.
    extra=[]
    for value in [maria['fields'].get('intro'),maria['fields'].get('context',brand['scenes'][ident].get('context','')),maria['fields'].get('manager-cue-action',manager['scenes'][ident].get('action','')),nikita['fields'].get('manager-cue-action','')]:
        if value and value.strip() and value.strip() not in extra:extra.append(value.strip())
    record['fields']['manager-cue-action']='\n\n'.join(extra)
    assert len(record['fields']['manager-cue-action'])<=1200
    record['fields']['manager-cue-action-display']='collapsed'
    record['fields']['manager-archive-nikita-action']=nikita['fields'].get('manager-cue-action','')
    # Family answers in U01 must not restore an older accent's copy or artwork.
    aliases={key for key in doc['scenes'] if (p:=parts(key)) and p[0]=='eko-bunino' and p[1]==ident and p[2]=='brand'}
    aliases.add(source_key)
    if ident=='U01':
        p=parts(source_key)
        for accent in [0,1,2,3]:
            q=copy.deepcopy(p);q[4]=accent;aliases.add(json.dumps(q,ensure_ascii=False,separators=(',',':')))
    for key in aliases:doc['scenes'][key]=copy.deepcopy(record);changed_keys.add(key)
    changes[ident]={'sourceKey':source_key,'aliases':sorted(aliases),'record':record,'mariaSourceRecord':maria,'nikitaSourceRecord':nikita}
    for image in record.get('images',{}).values():
        path=image['src']
        if not path.startswith('media/'):continue
        assert re.fullmatch(r'media/[A-Za-z0-9_./-]+\.(webp|webm|png|jpg|svg)',path) and '..' not in path
        blob=git('rev-parse',source['marial']['sha']+':'+path).strip();data=git('show',source['marial']['sha']+':'+path,raw=True)
        dest=ROOT/path
        if dest.exists():assert dest.read_bytes()==data,'Media collision: '+path
        else:dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(data)
        media[path]=blob

doc['scenes']['$screen:U01']=copy.deepcopy(source['nikitas']['doc']['scenes']['$screen:U01']);changed_keys.add('$screen:U01')
hidden=['U02','U03','U04']+[key.split(':',1)[1] for key,r in doc['scenes'].items() if key.startswith('$slide:') and r['fields'].get('stage')=='3']
doc['layout']['skipped-slides']=list(dict.fromkeys([*old['layout'].get('skipped-slides',[]),*hidden]))
doc['layout']['story-links-three']=['U01|U05|any']
doc.update(revision=str(uuid.uuid4()),updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
for key in set(old['scenes'])|set(doc['scenes']):
    if key not in changed_keys:assert old['scenes'].get(key)==doc['scenes'].get(key),key
for key in set(old['layout'])|set(doc['layout']):
    if key not in ['skipped-slides','story-links-three']:assert old['layout'].get(key)==doc['layout'].get(key),key
save('final-before.json',old);save('candidate.json',doc)
save('source-snapshots.json',source)
save('change.json',{'sources':{key:{k:v for k,v in value.items() if k!='doc'} for key,value in source.items()},'changes':changes,'changedKeys':sorted(changed_keys),'skippedThirdStage':hidden,'media':media,'preserved':['all out-of-scope scene records','other stage graphs','other skipped scene IDs','author refs','author base snapshots']})
(ROOT/'presentation-edits.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'changedRecords':len(changed_keys),'hiddenThirdStage':hidden,'media':len(media),'revision':doc['revision']},ensure_ascii=False))
