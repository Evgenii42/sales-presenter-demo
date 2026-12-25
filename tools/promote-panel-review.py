"""Inspect and promote only the accepted panel content; never replace the whole author document."""
import copy, datetime, hashlib, json, subprocess, uuid, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE='a0730c1c437984cac1eb917a60158011f89c670a'
AUTHOR='73bd23b6c95201c2ca4e20e425042171cfbb935f'
PANEL='b5b12674581e773de7e763a76bbfccaa77620479'
FROZEN='993b3af999599f69210fd3fa6a70eb7144d34e26'
DOC='workspaces/evgeniiz/presentation-edits.json'
PACK='content/pilot-2026-12-24/evgenii-panel-review'

def gitjson(ref,path):
    return json.loads(subprocess.check_output(['git','show',ref+':'+path],cwd=ROOT))

def leaves(a,b,path=()):
    if isinstance(a,dict) and isinstance(b,dict):
        for k in sorted(a.keys()|b.keys()):
            if k not in a: yield path+(k,),None,b[k]
            elif k not in b: yield path+(k,),a[k],None
            else: yield from leaves(a[k],b[k],path+(k,))
    elif a!=b: yield path,a,b

def main():
    release=gitjson(PANEL,PACK+'/release.json')
    base=gitjson(FROZEN,DOC)
    author=gitjson(AUTHOR,DOC)
    current=gitjson(BASE,'presentation-edits.json')
    rows=[]
    for k in release['changedKeys']:
        diffs=list(leaves(base['scenes'].get(k,{}),author['scenes'][k]))
        now=current['scenes'].get(k,{})
        conflicts=[]
        for path,old,new in diffs:
            cur=now
            for step in path:
                cur=cur.get(step) if isinstance(cur,dict) else None
            if cur!=old and cur!=new:conflicts.append({'path':path,'base':old,'main':cur,'author':new})
        rows.append({'key':k,'existsMain':k in current['scenes'],'changes':[p for p,_,_ in diffs],'conflicts':conflicts})
    conflicts=[x for r in rows for x in r['conflicts']]
    if '--apply' not in sys.argv:
        print(json.dumps({'records':rows,'layoutChanges':list(leaves(base['layout'],author['layout']))},ensure_ascii=False,indent=2));return
    assert not conflicts,conflicts
    assert json.loads((ROOT/'presentation-edits.json').read_bytes())==current,'Fresh main changed'
    target=ROOT/'content/review-2026-12-25/promote-evgenii-panel'
    assert not (target/'receipt.json').exists(),'Immutable promotion already prepared'
    d=copy.deepcopy(current)
    changed=[]
    for k in release['changedKeys']:
        assert k in d['scenes']
        for path,old,new in leaves(base['scenes'].get(k,{}),author['scenes'][k]):
            at=d['scenes'][k]
            for step in path[:-1]:at=at.setdefault(step,{})
            if new is None:at.pop(path[-1],None)
            else:at[path[-1]]=copy.deepcopy(new)
        if current['scenes'][k]!=d['scenes'][k]:changed.append(k)
    added=[]
    # Custom definitions resolve their current source into an exact common key.
    # Keep historical keys and materialize their accepted content for that source.
    for k in list(changed):
        if not k.startswith('['):continue
        a=json.loads(k);sid=a[1]
        if a[4]!=0 or '$slide:'+sid not in d['scenes']:continue
        hero=d['scenes'][k].get('images',{}).get('hero',{})
        if hero.get('src') and a[-1]!=hero['src']:
            a[-1]=hero['src'];nk=json.dumps(a,ensure_ascii=False,separators=(',',':'))
            assert nk not in d['scenes'] or d['scenes'][nk]==d['scenes'][k],nk
            if nk not in d['scenes']:d['scenes'][nk]=copy.deepcopy(d['scenes'][k]);added.append(nk)
    skips=[x for x in author['layout']['skipped-slides'] if x not in base['layout']['skipped-slides']]
    assert skips==['S62.4']
    for sid in skips:
        if sid not in d['layout']['skipped-slides']:d['layout']['skipped-slides'].append(sid)
    # Explicitly retain all graph definitions, stage 9, global cursor, and other stories.
    assert {k:v for k,v in current['layout'].items() if k!='skipped-slides'}=={k:v for k,v in d['layout'].items() if k!='skipped-slides'}
    assert all(v==d['scenes'][k] for k,v in current['scenes'].items() if k not in changed)
    assert d['scenes']['$global']==current['scenes']['$global']
    assets={}
    for k in changed+added:
        v=d['scenes'][k];hero=v.get('images',{}).get('hero',{});src=hero.get('src')
        if not src:continue
        data=subprocess.check_output(['git','show',AUTHOR+':'+src],cwd=ROOT)
        assert src.startswith('media/') and '..' not in src
        if src.endswith(('.webm','.mp4')):assert len(data)<=8*1024**2
        for prefix in ['', 'outputs/eco-bunino-hugo/static/']:
            dst=ROOT/(prefix+src);dst.parent.mkdir(parents=True,exist_ok=True)
            if dst.exists():assert dst.read_bytes()==data,src
            else:dst.write_bytes(data)
        assets[src]={'src':src,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    encoded=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode()
    for prefix in ['', 'outputs/eco-bunino-hugo/static/']:(ROOT/(prefix+'presentation-edits.json')).write_bytes(encoded)
    target.mkdir(parents=True,exist_ok=True)
    (target/'receipt.json').write_text(json.dumps({'base':BASE,'author':AUTHOR,'panelSource':PANEL,'sourceBaseline':FROZEN,'revision':d['revision'],'changedKeys':changed,'addedKeys':added,'addedSkips':skips,'assets':list(assets.values()),'threeWayConflicts':conflicts,'preserved':['all graph definitions','all stage 9 records and owner MP4 movies','global 10px cursor and runtime controls','all other author documents and refs','all other main records']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for ref,source,name in [(PANEL,PACK+'/release.json','panel-source.json'),(AUTHOR,'content/pilot-2026-12-24/acoustics-furniture-r07/release.json','acoustics-source.json')]:
        (target/name).write_bytes(subprocess.check_output(['git','show',ref+':'+source],cwd=ROOT))
    (target/'gemma-error.txt').write_text('2026-12-25: existing localhost8094 /health returned ok; /slots readiness timed out after5s. No generation submitted, model review not completed. No processes started or substituted. Engineering verification proceeds under owner standing authorization.\n',encoding='utf-8')
    print(json.dumps({'revision':d['revision'],'changed':len(changed),'added':len(added),'assets':len(assets),'bytes':sum(x['bytes'] for x in assets.values()),'conflicts':len(conflicts)},ensure_ascii=False))

if __name__=='__main__':main()
