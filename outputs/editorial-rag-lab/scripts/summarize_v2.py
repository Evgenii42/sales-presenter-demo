from pathlib import Path
import json,statistics

LAB=Path(__file__).resolve().parents[1];BASE=LAB/'iterations/v2'
LIMITS={'B01':(55,3,7),'B02':(50,2,None),'B03':(40,2,None),'B04':(60,3,None),'B05':(35,3,8),'B06':(50,2,None),'B07':(50,2,None),'B08':(55,3,None),'B09':(55,3,None),'B10':(45,2,None),'B11':(45,2,None),'B12':(45,2,None)}
NAMES={'previous_manual':'Предыдущая версия с примерами','guide':'Автор и редактор без RAG','rag':'Автор и редактор с RAG'}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def summarize(split):
 folder=BASE/split;folder.mkdir(exist_ok=True);bs=read(LAB/'data/briefs.json' if split=='development' else BASE/'data/validation-briefs.json')['briefs'];byid={b['id']:b for b in bs}
 variants=[];reviews=[]
 for mode in ['guide','rag']:
  for p in folder.glob(mode+'__*__*.json'):
   run=read(p)
   for a in run['answers']:
    b=byid[a['id']];limit,count,cap=LIMITS[a['id']] if split=='development' else (b['text_limit'],b['caption_count'],b.get('caption_limit'))
    text=' '.join([str(a.get('title','')),str(a.get('text','')),str(a.get('manager_cue',''))]+a.get('captions',[]))
    variants.append({'id':a['id'],'mode':mode,'rep':run['rep'],'answer':a,'words_ok':len(a.get('text','').split())<=limit,
     'captions_ok':len(a.get('captions',[]))==count and (cap is None or all(len(c.split())<=cap for c in a.get('captions',[]))),
     'typography_ok':not any(x in text for x in ['ё','Ё','—','–','\ufffd'])})
 for p in folder.glob('review__*__*.json'):
  d=read(p);mapping={(x['brief_id'],x['label']):x for x in d['mapping']}
  for case in d['reviews']:
   for r in case['variants']:
    m=mapping[(case['id'],r['label'])];scores=r['scores']
    assert len(scores)==6 and all(isinstance(x,(int,float)) and 0<=x<=maxi for x,maxi in zip(scores,[25,20,20,15,10,10]))
    reviews.append({**m,**r,'total':sum(scores),'preferred':case.get('preferred')==r['label'],'comparison':case.get('why',''),'reviewer':d['reviewer']})
 keys=[(x['mode'],x['rep'],x['brief_id']) for x in reviews];assert len(keys)==len(set(keys)),'duplicate reviews'
 expected=12*2*(3 if split=='development' else 2)
 complete=len(variants)==48 and len(reviews)==expected
 rows=[]
 for mode in (['previous_manual'] if split=='development' else [])+['guide','rag']:
  generated=[x for x in variants if x['mode']==mode];rated=[x for x in reviews if x['mode']==mode]
  if mode=='previous_manual':
   generated=[{'words_ok':c['text_words']<=LIMITS[bid][0],'captions_ok':True,'typography_ok':c['no_yo'] and c['no_long_dash']} for rep in [1,2] for bid,c in read(LAB/f'results/manual__{rep}.json')['checks'].items()]
  rows.append({'mode':mode,'name':NAMES[mode],'outputs':len(generated),'rated':len(rated),'automatic_mean':round(statistics.mean(x['total'] for x in rated),2) if rated else None,
   'automatic_preferred':sum(x['preferred'] for x in rated),'ready_without_rewrite':sum(bool(x.get('ready_without_rewrite')) for x in rated),
   'critical_flags':sum(bool(x.get('hard_fail')) for x in rated),'formal_checks':{'words_ok':sum(x['words_ok'] for x in generated),'captions_ok':sum(x['captions_ok'] for x in generated),'typography_ok':sum(x['typography_ok'] for x in generated)}})
 rag=next(x for x in rows if x['mode']=='rag')
 passed=complete and rag['automatic_mean']>=90 and rag['critical_flags']==0 and all(v==24 for v in rag['formal_checks'].values())
 out={'split':split,'status':'complete' if complete else 'in_progress','generator':'Kimi K3.1 Pro','reviewer':'GLM 5.3 Flash','outputs':len(variants),'automatic_review_count':len(reviews),'comparisons':len({(x['brief_id'],x['rep']) for x in reviews}),
  'modes':rows,'target':{'mean':90,'critical_flags':0,'met':passed},'conclusion':('Проверка по зафиксированной рубрике завершена. '+('RAG-версия достигла заданного порога.' if passed else 'Заданный порог RAG-версии пока не подтвержден.')) if complete else 'Генерации и независимые оценки этой версии еще дополняются.',
  'notes':['Предыдущая версия использует другую модель и один проход; причинное сравнение RAG выполняется только между двумя новыми режимами.',
           'Одни и те же автор и редактор, правила и брифы применены к режимам с RAG и без него.',
           'Оценки автоматические; приемка бренд-менеджером и методологом не проведена.',
           'Исходные задания после первого прогона являются набором для доработки; новые задания заморожены до генерации и оцениваются отдельно.']}
 save(folder/'summary.json',out);save(folder/'reviews-decoded.json',reviews);save(folder/'formal-checks.json',variants)
 print(split,'outputs',len(variants),'reviews',len(reviews),'complete',complete,'target',passed)
 for row in rows:print(row['mode'],row['automatic_mean'],row['ready_without_rewrite'],row['critical_flags'],row['formal_checks'])
if __name__=='__main__':
 for split in ['development','validation']:summarize(split)
