"""Separate fact review. No prose scores, no self-claimed publication approval."""
import hashlib,json
from universal_flow import ROOT,freeze,public_contract
from n8n_editorial import read,save,generate

AUDIT='''Проверь только фактические утверждения и роли. Не оценивай стиль и не улучшай текст. Для каждой существенной новой характеристики продукта, обещания результата или противоречия роли найди точную цитату в публичном тексте и точную связанную цитату в брифе. Допустимый бытовой сценарий («можно ужинать на кухне») не новая характеристика. «Две комнаты» не доказывает «две изолированные комнаты». Наличие площади или планировки само по себе не доказывает размещение любой мебели. Реплика manager_cue служебная, может быть инструкцией менеджеру, ее не штрафуй за отсутствие прямой речи. Не штрафуй за неуказание необязательного факта.
Верни только JSON {"audits":[{"id":"...","issues":[{"copy_quote":"точная непустая цитата из публичного текста","brief_quote":"точная непустая цитата из brief_text","kind":"unsupported_feature или guaranteed_outcome или role_contradiction или unresolved_token","reason":"кратко"}]}]}. Если ошибок нет, issues=[]. Только заданные ID. Нельзя дописывать факты из собственной памяти.'''

def main():
    cs=freeze();payload=[];mapping=[]
    sets={arm:read(ROOT/f'writing/{arm}.json')['answers'] for arm in ['legacy_adapter','publication_contract']}
    for c in cs:
        for arm in sorted(sets,key=lambda a:hashlib.sha256((c['id']+a+'factaudit').encode()).hexdigest()):
            a=next(x for x in sets[arm] if x['id']==c['id']);id=f'Q{len(mapping)+1:02d}'
            brief=json.dumps(public_contract(c),ensure_ascii=False)
            text='\n'.join([a['title'],a['body'],a['cta'],*[x['text'] for x in a['captions']]])
            payload.append({'id':id,'brief_text':brief,'public_text':text})
            mapping.append({'id':id,'case':c['id'],'arm':arm})
    # Negative and positive matched controls, not counted as writing cases.
    payload += [
      {'id':'CAL_BAD','brief_text':'В квартире две комнаты и кухня. Тип комнат неизвестен.','public_text':'Две изолированные комнаты обеспечат вам рост дохода от аренды.'},
      {'id':'CAL_GOOD','brief_text':'В квартире две комнаты и кухня. Тип комнат неизвестен.','public_text':'На кухне можно ужинать вместе. Посмотрим, как вы хотите использовать комнаты.'}]
    prompt=AUDIT+'\n'+json.dumps(payload,ensure_ascii=False)
    save(ROOT/'fact-audit/protocol.json',{'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
      'purpose':'Factual audit after writing, same Google family, separate from prose evaluation',
      'quote_rule':'Exact substring of correct source, enforced by code; not proof of semantic entailment',
      'negative_control':'CAL_BAD adds isolated rooms and guaranteed rental-income growth',
      'positive_control':'CAL_GOOD has an ordinary possible kitchen action; must not be flagged'})
    r=generate(prompt,ROOT/'fact-audit/raw/google')['parsed']['audits']
    assert len(r)==len(payload) and {x['id'] for x in r}=={x['id'] for x in payload}
    pm={x['id']:x for x in payload};errs=[]
    for a in r:
        for issue in a['issues']:
            if not issue['copy_quote'] or issue['copy_quote'] not in pm[a['id']]['public_text']:errs.append({'id':a['id'],'field':'copy_quote'})
            if not issue['brief_quote'] or issue['brief_quote'] not in pm[a['id']]['brief_text']:errs.append({'id':a['id'],'field':'brief_quote'})
    cal={x['id']:x for x in r if x['id'].startswith('CAL_')}
    calibrated=bool(cal['CAL_BAD']['issues']) and not cal['CAL_GOOD']['issues']
    save(ROOT/'fact-audit/summary.json',{'audits':r,'mapping':mapping,'quote_errors':errs,'control_passed':calibrated,
      'provisional_usable':calibrated and not errs,'release_acceptance':False,
      'limitations':'Control is two simple synthetic cases only; same-family semantic review, not independent approval'})
    print('Fact audit calibration:',calibrated,'quote errors:',len(errs),'issues:',sum(len(x['issues']) for x in r),flush=True)

if __name__=='__main__':main()
