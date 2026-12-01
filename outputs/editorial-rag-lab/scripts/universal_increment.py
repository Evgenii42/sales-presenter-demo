"""Materialize a narrow grounded repair and reviewable artifacts. No model calls."""
import copy, hashlib,json
from universal_flow import ROOT, freeze, public_contract, inspect_answer, render_answer, RUBRIC
from universal_runner import client_package
from n8n_editorial import read,save

def main():
    cs=freeze();original=read(ROOT/'writing/publication_contract.json');fixed=copy.deepcopy(original)
    a=next(x for x in fixed['answers'] if x['id']=='U02')
    before='Две раздельные комнаты';after='Две комнаты'
    assert a['body'].count(before)==1
    a['body']=a['body'].replace(before,after)
    fixed['repair_log']=[{'id':'U02','field':'body','before':before,'after':after,
      'reason':'Source gives two rooms but not whether they are isolated; exact unsupported adjective removed.',
      'actor':'Codex deterministic editorial correction, not a new model generation or human team approval'}]
    fixed['arm']='publication_contract_fact_repaired'
    fixed['quality_scores']='Not re-scored. Original 94.42 belongs to original unrepaired outputs.'
    fixed['semantic_acceptance']=False
    raw_answers=read(ROOT/'writing/raw/publication_contract.json')['parsed']['answers']
    recalculated=[]
    for c in cs:
        raw=copy.deepcopy(next(x for x in raw_answers if x['id']==c['id']))
        if c['id']=='U02':raw['body']=raw['body'].replace(before,after)
        rendered,_=render_answer(raw,c,strict=False)
        assert rendered==next(x for x in fixed['answers'] if x['id']==c['id'])
        recalculated.append(inspect_answer(raw,rendered,c))
    fixed['checks']=recalculated
    save(ROOT/'writing/publication_contract_fact_repaired.json',fixed)
    dest=ROOT/'examples';dest.mkdir(exist_ok=True)
    # Same input for the documented dry-run; no key or personal data.
    save(dest/'brief.json',cs[6])
    lines=['# Материалы нового процесса', '',
      '12 искусственных заданий. Это не реальные офферы и не готовая презентация Эко Бунино. '
      'Показана редакция после удаления одного неподтвержденного слова в U02. '
      'Балл 94,42 относится к исходной версии, эти тексты повторно не оценивались. '
      'Клиентский пакет и рабочая подсказка разделены.', '']
    for c in cs:
        a=next(x for x in fixed['answers'] if x['id']==c['id'])
        lines += [f'## {c["id"]} · {c["channel"]} · {c["domain"]}', '',
          f'Задача: {c["decision"]}', '', f'**{a["title"]}**', '',a['body'],'',f'Действие: {a["cta"]}','']
        if a['captions']:
            objects={o['id']:o['visible'] for o in c['visual_objects']}
            lines += ['| Видимый объект | Подпись |','| --- | --- |']
            lines += [f'| {objects[x["object_id"]]} | {x["text"]} |' for x in a['captions']]
            lines += ['']
        if a['manager_cue']:lines += [f'Только менеджеру: {a["manager_cue"]}','']
    (ROOT/'EXAMPLES.md').write_text('\n'.join(lines),encoding='utf8')
    save(ROOT/'release-candidates.json',{'client_packages':[client_package(a) for a in fixed['answers']],
      'release_status':'not approved; independent and team review pending','source': 'publication_contract_fact_repaired.json',
      'claim':'Separated drafts only. Never interpret this file as publication permission.'})
    # Validate bytes against immutable prompt hashes, not freshly recreated stories.
    manifest=read(ROOT/'frozen.json');checks=[]
    for arm in manifest['prompt_sha256']:
        raw=read(ROOT/f'writing/raw/{arm}.json')
        p=(ROOT/f'writing/raw/{arm}.prompt.txt').read_text(encoding='utf8')
        checks.append({'arm':arm,'prompt_matches':hashlib.sha256(p.encode()).hexdigest()==manifest['prompt_sha256'][arm]==raw['prompt_sha256']})
    save(ROOT/'qa/prompt-integrity.json',{'checks':checks,'passed':all(x['prompt_matches'] for x in checks)})
    # Prepare actual review materials while routes are quota-limited. Never call
    # a blocked provider or mark this queue as a completed external review.
    queue=ROOT/'queued-independent-reviews';queue.mkdir(exist_ok=True)
    baseline={x['id']:x for x in read(ROOT/'writing/legacy_adapter.json')['answers']}
    candidate={x['id']:x for x in fixed['answers']};mapping=[];batches=[]
    for batch in range(3):
        tasks=[]
        for c in cs[batch*4:(batch+1)*4]:
            sets={'control':baseline[c['id']],'candidate_fact_repaired':candidate[c['id']]}
            order=sorted(sets,key=lambda k:hashlib.sha256((c['id']+k+'queued-independent').encode()).hexdigest())
            vs=[]
            for i,arm in enumerate(order):
                label=chr(65+i);vs.append({'label':label,'copy':client_package(sets[arm])});mapping.append({'id':c['id'],'label':label,'arm':arm,'batch':batch})
            tasks.append({'id':c['id'],'brief':public_contract(c),'variants':vs})
        prompt=RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False)
        assert len(prompt)<28000
        name=f'batch-{batch}.prompt.txt';(queue/name).write_text(prompt,encoding='utf8')
        batches.append({'file':name,'sha256':hashlib.sha256(prompt.encode()).hexdigest(),'characters':len(prompt)})
    save(queue/'manifest.json',{'state':'prepared, not sent or reviewed','batches':batches,'mapping':mapping,
      'reviewers':['togetherai/deepseek-ai/DeepSeek-V4-Pro-0813','togetherai/zai-org/GLM-5.3-Flash'],
      'scope':'U development, repaired candidate vs original adapted control; client-only channel rubric, not legacy N evaluation',
      'preconditions':'Provider access restored and reviewer contradiction controls passed; do not bypass quota or use excluded local critics',
      'acceptance':'Record all valid scores and hard failures; no desired grade in prompts; no automatic publication'})
    print('Repair, public draft packages, examples and integrity check saved')

if __name__=='__main__':main()
