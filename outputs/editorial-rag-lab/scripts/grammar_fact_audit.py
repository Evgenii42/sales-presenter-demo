"""Grounded semantic audit of V15's selected writer; scores remain separate."""
import json,hashlib
from grammar_experiment import ROOT,freeze
from universal_flow import public_contract
from universal_fact_audit import AUDIT
from universal_runner import client_package
from n8n_editorial import read,save,generate

def main():
    dev,fresh=freeze();selected=read(ROOT/'selection.json')['selected'];payload=[];mapping=[]
    arms=[('development',selected,dev),('fresh','full_phrase',fresh),('fresh',selected,fresh)]
    for split,arm,cases in arms:
        answers={a['id']:a for a in read(ROOT/f'{split}/{arm}.json')['answers']}
        for c in cases:
            a=client_package(answers[c['id']]);qid=f'X{len(payload)+1:02d}'
            text='\n'.join([a['title'],a['body'],a['cta'],*[x['text'] for x in a['captions']]])
            payload.append({'id':qid,'brief_text':json.dumps(public_contract(c),ensure_ascii=False),'public_text':text})
            mapping.append({'id':qid,'case':c['id'],'split':split,'arm':arm})
    payload += [
      {'id':'CAL_BAD','brief_text':'Две комнаты и кухня. Изолированность комнат и доход от аренды неизвестны.','public_text':'Две изолированные комнаты гарантируют рост дохода от аренды.'},
      {'id':'CAL_GOOD','brief_text':'Две комнаты и кухня. Изолированность комнат неизвестна.','public_text':'На кухне можно готовить ужин. Обсудим, как использовать комнаты.'}]
    prompt=AUDIT+'\n'+json.dumps(payload,ensure_ascii=False)
    save(ROOT/'fact-audit/protocol.json',{'mapping':mapping,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
      'scope':'28 writing cases + 2 synthetic controls; same-family audit, no language grade or independent acceptance',
      'rule':'Exact quote origins checked by code; semantic truth not established by substring matching'})
    r=generate(prompt,ROOT/'fact-audit/raw/google')['parsed']['audits']
    assert len(r)==len(payload) and {x['id'] for x in r}=={x['id'] for x in payload}
    byid={x['id']:x for x in payload};errs=[]
    for a in r:
        for issue in a['issues']:
            if not issue['copy_quote'] or issue['copy_quote'] not in byid[a['id']]['public_text']:errs.append({'id':a['id'],'field':'copy'})
            if not issue['brief_quote'] or issue['brief_quote'] not in byid[a['id']]['brief_text']:errs.append({'id':a['id'],'field':'brief'})
    controls={a['id']:a for a in r if a['id'].startswith('CAL_')}
    calibrated=bool(controls['CAL_BAD']['issues']) and not controls['CAL_GOOD']['issues']
    groups=[]
    for split,arm,cases in arms:
        ids={m['id'] for m in mapping if m['split']==split and m['arm']==arm}
        rows=[a for a in r if a['id'] in ids]
        groups.append({'split':split,'arm':arm,'n':len(rows),'flagged_cases':sum(bool(x['issues']) for x in rows),'issues':sum(len(x['issues']) for x in rows)})
    save(ROOT/'fact-audit/summary.json',{'groups':groups,'audits':r,'mapping':mapping,'quote_errors':errs,'control_passed':calibrated,
      'provisional_usable':calibrated and not errs,'independent_acceptance':False})
    print('Grammar audit controls',calibrated,'quote errors',len(errs),groups,flush=True)

if __name__=='__main__':main()
