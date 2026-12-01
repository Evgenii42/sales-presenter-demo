"""Supplementary blind Google review of two Moonshot arms, not a replacement gate."""
import hashlib,json,statistics
from n8n_editorial import LAB,read,save,generate
from review_gemini_increment import RUBRIC

def main():
    root=LAB/'iterations/v7/validation';out=root/'supplementary-gemini'
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs']
    arms={n:{a['id']:a for a in read(root/f'{n}.json')['answers']} for n in ['baseline','candidate']}
    tasks=[];mapping=[]
    for b in bs:
        vs=sorted([{'arm':n,'copy':s[b['id']],'key':hashlib.sha256(f'{b["id"]}:{n}:google-third-review'.encode()).hexdigest()} for n,s in arms.items()],key=lambda x:x['key'])
        for i,v in enumerate(vs):v['label']=chr(65+i);mapping.append({'brief_id':b['id'],'label':v['label'],'arm':v['arm']})
        tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['copy']} for v in vs]})
    r=generate(RUBRIC+'\n'+json.dumps(tasks,ensure_ascii=False),out/'raw/review')['parsed']
    assert {x['id'] for x in r['reviews']}=={b['id'] for b in bs}
    mp={(x['brief_id'],x['label']):x['arm'] for x in mapping};rows=[]
    for b in r['reviews']:
        assert {x['label'] for x in b['variants']}=={'A','B'}
        for v in b['variants']:
            assert len(v['scores'])==6 and all(type(n)==int and 0<=n<=m for n,m in zip(v['scores'],[25,20,20,15,10,10]))
            rows.append({**v,'brief_id':b['id'],'reviewer':'gemini_supplementary','model':'models/gemini-3.8-flash','arm':mp[b['id'],v['label']],'total':sum(v['scores']),'preferred':b['preferred']==v['label'],'comparison':b['why']})
    groups=[]
    for arm in arms:
        a=[r for r in rows if r['arm']==arm]
        groups.append({'arm':arm,'reviewer':'gemini_supplementary','model':'models/gemini-3.8-flash','rated':len(a),'mean':round(statistics.mean(x['total'] for x in a),2),'minimum':min(x['total'] for x in a),'critical_flags':sum(x['hard_fail'] for x in a),'preferred':sum(x['preferred'] for x in a)})
    save(out/'summary.json',{'purpose':'Third independent author-family opinion on Moonshot texts only; original two-rater gate unchanged','mapping':mapping,'groups':groups,'rows':rows})
    print(groups,flush=True)

if __name__=='__main__':main()
