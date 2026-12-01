"""One brief -> one reviewable draft. No publication or score-driven retries.

Example: python universal_runner.py --brief INPUT.json --out OUTPUT_DIRECTORY
Use --dry-run first to inspect the exact public prompt locally.
"""
import argparse, hashlib, json
from pathlib import Path
from universal_flow import public_contract, compile_prompt, render_answer, inspect_answer, ADAPTERS
from n8n_editorial import generate, read, save

def client_package(answer):
    return {key:answer[key] for key in ['id','title','body','cta','captions']}

def validate_brief(c, allow_fixture=False):
    required=['id','channel','domain','reader','decision','facts','next_action','visual_objects','unknowns','notes']
    missing=[k for k in required if k not in c]
    if missing:raise ValueError('Missing fields: '+', '.join(missing))
    if c['channel'] not in ADAPTERS:raise ValueError('Unknown channel')
    if c.get('fixture') and not allow_fixture:raise ValueError('Synthetic offer requires --allow-fixture')
    for k in ['id','domain','reader','decision','next_action']:
        if not isinstance(c[k],str) or not c[k].strip():raise ValueError('Empty or invalid '+k)
    if not isinstance(c['unknowns'],list) or not isinstance(c['visual_objects'],list):raise ValueError('Expected lists')
    ids=[o['id'] for o in c['visual_objects']]
    if len(set(ids))!=len(ids):raise ValueError('Duplicate visual IDs')
    for fid,f in c['facts'].items():
        if not fid.startswith('F') or not fid[1:].isdigit():raise ValueError('Bad fact ID')
        if not f.get('source') or not f.get('exact'):raise ValueError('Fact requires exact and source')
        if f.get('status')!='approved' and not(allow_fixture and c.get('fixture') and f.get('status')=='allowed_for_test'):
            raise ValueError('Fact not approved: '+fid)
    # Publisher owns source currency and proper public-field classification.
    return c

def main():
    p=argparse.ArgumentParser();p.add_argument('--brief',required=True);p.add_argument('--out',required=True)
    p.add_argument('--dry-run',action='store_true');p.add_argument('--allow-fixture',action='store_true')
    p.add_argument('--method',choices=['full_phrase','atomic','atomic_example'],default='full_phrase')
    p.add_argument('--provider',choices=['google','opencode'],default='google');p.add_argument('--model')
    a=p.parse_args();c=validate_brief(read(a.brief),a.allow_fixture)
    # Do not infer public fields from CRM notes. Caller must prepare them deliberately.
    c.setdefault('internal',{})
    if a.method=='full_phrase':prompt=compile_prompt('publication_contract',[c])
    else:
        from grammar_experiment import prompt as grammar_prompt
        prompt=grammar_prompt(a.method,[c])
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    input_hash=hashlib.sha256(Path(a.brief).read_bytes()).hexdigest()
    if (out/'input-manifest.json').exists():
        old=read(out/'input-manifest.json')
        if old['input_sha256']!=input_hash or old['provider']!=a.provider or old['model']!=a.model or old.get('method','full_phrase')!=a.method:
            raise ValueError('Output directory belongs to another input/provider; choose a new directory')
    (out/'public-prompt.txt').write_text(prompt,encoding='utf8')
    save(out/'input-manifest.json',{'input_sha256':input_hash,
      'public_contract':public_contract(c),'dry_run':a.dry_run,'provider':a.provider,'model':a.model,'method':a.method,
      'status':'Draft only; source approval is an input assertion, not verified by code'})
    if a.dry_run:print('Public prompt prepared; no external call');return
    if a.provider=='google':r=generate(prompt,out/'raw/writing')
    else:
        if not a.model:raise ValueError('--model required for opencode')
        from editorial_model import call
        r=call(prompt,out/'raw/writing',a.model)
    answers=r['parsed']['answers']
    if len(answers)!=1 or answers[0]['id']!=c['id']:raise ValueError('Response ID mismatch')
    raw=answers[0]
    if a.method=='full_phrase':
        rendered,ledger=render_answer(raw,c,strict=False);checks=inspect_answer(raw,rendered,c)
    else:
        from grammar_experiment import atomic_render
        rendered,ledger,checks=atomic_render(raw,c)
    save(out/'draft.json',{'client':client_package(rendered),'manager':{'cue':rendered['manager_cue']},
       'fact_ledger':ledger,'checks':checks,'method':a.method,
       'provenance_scope':'exact fact phrases' if a.method=='full_phrase' else 'numeric values only; full semantic claims require separate review',
       'release_status':'manual_review_required' if checks['passed'] else 'blocked',
       'limitations':'Code checks cannot prove semantic truth, Russian quality, visual coordinates or conversion effect'})
    print('Draft saved. Release:', 'manual_review_required' if checks['passed'] else 'blocked')

if __name__=='__main__':main()
