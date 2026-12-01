from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1];base=ROOT/'iterations/v2'
target=base/'protocol.json'
files=['data/corpus.json','data/writing-guide.txt','data/validation-briefs.json','data/development-contexts.json','data/validation-contexts.json']
record={'version':'2','date':'2026-11-15','generator':'togetherai/moonshotai/Kimi-K3.1-Pro','reviewer':'togetherai/zai-org/GLM-5.3-Flash',
 'pipeline':'writer then editor, identical in both new arms','writer_temperature':0.6,'editor_temperature':0.25,'review_temperature':0.2,
 'arms':['guide','rag'],'development_reference':'previous manual arm from first run','repetitions':2,
 'acceptance':{'automatic_mean_min':90,'critical_flags_max':0,'formal_requirements':'all responses pass','validation_required':True},
 'rubric_maxima':[25,20,20,15,10,10],'target_shared_with_reviewer':False,
 'hashes':{f:hashlib.sha256((base/f).read_bytes()).hexdigest() for f in files}}
if target.exists():
 existing=json.loads(target.read_text(encoding='utf-8'));assert existing==record,'Frozen protocol changed';print('Protocol already frozen and unchanged')
else:target.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print('Protocol frozen')
