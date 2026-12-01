from pathlib import Path
import json,statistics

ROOT=Path(__file__).resolve().parents[1]
MODES=['plain','guide','manual','retrieval']
NAMES={'plain':'Бриф','guide':'Бриф и руководство','manual':'Примеры редактора','retrieval':'Примеры из RAG'}
LIMITS={'B01':(55,3,7),'B02':(50,2,None),'B03':(40,2,None),'B04':(60,3,None),'B05':(35,3,8),'B06':(50,2,None),'B07':(50,2,None),'B08':(55,3,None),'B09':(55,3,None),'B10':(45,2,None),'B11':(45,2,None),'B12':(45,2,None)}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
briefs=read(ROOT/'data/briefs.json')['briefs']
runs=[];rows=[]
for mode in MODES:
 for rep in [1,2]:
  p=ROOT/f'results/{mode}__{rep}.json'
  if not p.exists():continue
  run=read(p);runs.append(run)
  for a in run['answers']:
   check=run['checks'][a['id']];limit,count,caption_limit=LIMITS[a['id']]
   rows.append({'mode':mode,'rep':rep,'id':a['id'],'strict_json':run['strict_json'],
    'words_ok':check['text_words']<=limit,'caption_count_ok':len(a['captions'])==count,
    'caption_words_ok':caption_limit is None or all(n<=caption_limit for n in check['caption_words']),
    'no_yo':check['no_yo'],'no_long_dash':check['no_long_dash'],'no_replacement_chars':'\ufffd' not in json.dumps(a,ensure_ascii=False)})
reviews=[];errors=[]
for p in sorted((ROOT/'results').glob('review__*.json')):
 if p.name.endswith('.timeout.json'):continue
 d=read(p);mapping={(m['brief_id'],m['label']):m for m in d['mapping']}
 parsed=d.get('parsed')
 if not parsed:errors.append(p.name+': invalid JSON');continue
 for case in parsed.get('reviews',[]):
  for v in case.get('variants',[]):
   m=mapping.get((case.get('id'),v.get('label')));scores=v.get('scores',[])
   if not m or len(scores)!=6 or not all(isinstance(n,(int,float)) and 0<=n<=lim for n,lim in zip(scores,[25,20,20,15,10,10])):
    errors.append(p.name+': invalid scores');continue
   reviews.append({**m,'scores':scores,'total':sum(scores),'hard_fail':v.get('hard_fail',False),'reason':v.get('reason',''),
    'preferred':case.get('preferred')==v['label'],'comparison':case.get('why',''),'reviewer':d['reviewer']})
keys=[(x['mode'],x['rep'],x['brief_id']) for x in reviews]
if len(keys)!=len(set(keys)):raise ValueError('Duplicate reviews: do not mix full and split batches')
summary={'status':'generations_complete_review_complete' if len(runs)==8 and len(reviews)==96 else 'generations_complete_review_pending',
 'generator':runs[0]['model'] if runs else None,'temperature':0.7,'briefs':len(briefs),'repetitions':2,'api_batches':len(runs),'outputs':len(rows),
 'corpus_cards':36,'independent_human_reviews':0,'automatic_review_count':len(reviews),'review_validation_errors':errors,
 'scope':'Тексты на русском; корпус включает опубликованные примеры, методику и редакционные замечания. Факты ЖК не индексировались.',
 'conclusion':'Предварительный редакционный эксперимент. Выбор команды еще не проведен.',
 'modes':[],'notes':['96 текстов получены в 8 пакетных вызовах; их нельзя считать 96 независимыми наблюдениями.',
 'Корпус и релевантность размечены одним автором, без независимой приемки команды.',
 'Порядок брифов одинаков между режимами внутри повторения; названия режимов скрыты от автоматического редактора.',
 'Оценка модели не является измерением конверсии и требует проверки человеком.']}
for mode in MODES:
 selected=[x for x in rows if x['mode']==mode];rated=[x for x in reviews if x['mode']==mode]
 mode_row={'mode':mode,'name':NAMES[mode],'outputs':len(selected),'formal_checks':{key:sum(bool(x[key]) for x in selected) for key in ['strict_json','words_ok','caption_count_ok','caption_words_ok','no_yo','no_long_dash','no_replacement_chars']},
 'automatic_mean':round(statistics.mean(x['total'] for x in rated),2) if rated else None,
 'automatic_median':statistics.median(x['total'] for x in rated) if rated else None,
 'automatic_preferred':sum(x['preferred'] for x in rated),'flagged_by_reviewer':sum(bool(x['hard_fail']) for x in rated)}
 summary['modes'].append(mode_row)
retrieval=read(ROOT/'data/contexts.json')['results'];relevant={b['id']:set(b['relevant_ids']) for b in briefs}
precision=sum(x['id'] in relevant[c['brief_id']] for c in retrieval for x in c['selected'])/sum(len(c['selected']) for c in retrieval)
summary['retrieval']={**read(ROOT/'results/retrieval-metrics.json'),'author_precision_at_3':round(precision,4)}
summary['generation_reported_cost']=round(sum(s.get('cost') or 0 for r in runs for s in r.get('steps',[])),6)
summary['generation_seconds']=[r['seconds'] for r in runs]
summary['reviewer']='togetherai/zai-org/GLM-5.3-Flash'
summary['review_transport_incomplete_attempts']=len(list((ROOT/'results').glob('*.timeout.json')))
summary['secondary_kimi_reviews_archived']=24
if len(reviews)==96:
 summary['conclusion']='В первом автоматическом сравнении RAG не показал преимущества. Ручные примеры и исходный бриф получили близкие средние оценки; выбор команды еще не проведен.'
(ROOT/'results/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'results/automatic-reviews-decoded.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'results/formal-checks.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('Outputs',len(rows),'automatic reviews',len(reviews),'validation errors',len(errors))
for row in summary['modes']:print(row['mode'],row['automatic_mean'],row['automatic_preferred'],row['flagged_by_reviewer'],row['formal_checks'])
