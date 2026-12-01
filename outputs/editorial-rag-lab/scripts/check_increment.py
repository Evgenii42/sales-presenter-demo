"""Deterministic checks of brief limits; does not award editorial grades."""
from n8n_editorial import read,save,LAB,ROOT
LIMITS={'B01':(55,3,7),'B02':(50,2,None),'B03':(40,2,None),'B04':(60,3,None),'B05':(35,3,8),'B06':(50,2,None),'B07':(50,2,None),'B08':(55,3,None),'B09':(55,3,None),'B10':(45,2,None),'B11':(45,2,None),'B12':(45,2,None)}
validation={b['id']:b for b in read(LAB/'iterations/v2/data/validation-briefs.json')['briefs']}
rows=[]
for split in ['development','validation']:
    for mode in ['guide','rag','refined','acceptance']:
        files=sorted((ROOT/split).glob(f'{mode}__1__*.json')) if mode not in ['refined','acceptance'] else [p for i in range(2) if (p:=ROOT/f'{mode}/{split}-{i}.json').exists()]
        seen=set()
        for p in files:
            for a in read(p)['answers']:
                if a['id'] in seen:raise ValueError('Duplicate ID')
                seen.add(a['id']);b=validation.get(a['id'])
                limit,count,cap=LIMITS[a['id']] if split=='development' else (b['text_limit'],b['caption_count'],b.get('caption_limit'))
                content=' '.join([a['title'],a['text'],*a['captions'],a['manager_cue']])
                checks={'fields_ok':all(isinstance(a.get(x),str) and a[x].strip() for x in ['title','text','manager_cue']) and all(isinstance(x,str) and x for x in a['captions']),
                    'text_words_ok':len(a['text'].split())<=limit,'caption_count_ok':len(a['captions'])==count,
                    'caption_words_ok':cap is None or all(len(x.split())<=cap for x in a['captions']),
                    'no_yo':'ё' not in content.lower(),'no_long_dash':'—' not in content and '–' not in content,'no_encoding_damage':'\ufffd' not in content}
                rows.append({'split':split,'mode':mode,'brief_id':a['id'],'words':len(a['text'].split()),'limit':limit,'checks':checks,'passed':all(checks.values())})
        if files and len(seen)!=12:print('INCOMPLETE',split,mode,len(seen))
save(ROOT/'formal-checks.json',{'word_count_method':'whitespace, same as v1','rows':rows,'passed':sum(x['passed'] for x in rows),'total':len(rows)})
for x in rows:
    if not x['passed']:print('FAIL',x)
print('Formal checks',sum(x['passed'] for x in rows),'/',len(rows))
