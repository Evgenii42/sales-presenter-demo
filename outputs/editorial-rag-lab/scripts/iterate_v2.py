"""Controlled second iteration: same writer/editor pipeline with and without RAG.

No desired review score is sent to either writer or independent reviewer.
All source prompts, drafts, final responses, timings and review mappings are kept.
"""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,queue,re,subprocess,tempfile,threading,time

LAB=Path(__file__).resolve().parents[1]
BASE=LAB/'iterations/v2'
GENERATOR='togetherai/moonshotai/Kimi-K3.1-Pro'
REVIEWER='togetherai/zai-org/GLM-5.3-Flash'
MAXIMA=[25,20,20,15,10,10]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,data):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def briefs(split):return read(LAB/'data/briefs.json' if split=='development' else BASE/'data/validation-briefs.json')['briefs']
def parse(text):
 try:return json.loads(text),True
 except ValueError:
  wrapped=re.fullmatch(r'```(?:json)?\s*(.*?)\s*```',text.strip(),flags=re.S)
  if wrapped:
   try:return json.loads(wrapped.group(1)),False
   except ValueError:pass
 return None,False

def call(prompt,stem,model,temp,timeout=300):
 stem=Path(stem)
 if stem.with_suffix('.json').exists():
  old=read(stem.with_suffix('.json'))
  if old.get('model')!=model or old.get('prompt_sha256')!=hashlib.sha256(prompt.encode()).hexdigest():raise ValueError('Existing response belongs to a different configuration')
  if old.get('parsed') is not None and old.get('response_completed'):return old
  attempt=1
  while stem.with_name(stem.name+f'_incomplete_attempt{attempt}').with_suffix('.json').exists():attempt+=1
  for suffix in ['.json','.jsonl','.prompt.txt']:
   source=stem.with_suffix(suffix)
   if source.exists():source.rename(stem.with_name(stem.name+f'_incomplete_attempt{attempt}').with_suffix(suffix))
 if len(prompt)>29000:raise ValueError('Prompt exceeds safe Windows command-line size')
 cli=Path(os.environ['LOCALAPPDATA'])/'Programs/ai.opencode.desktop/resources/opencode-cli.exe'
 started=time.monotonic();stream=[];finished=False
 with tempfile.TemporaryDirectory(prefix='editorial-v2-') as cwd:
  Path(cwd,'opencode.json').write_text(json.dumps({'$schema':'https://opencode.ai/config.json','agent':{'plan':{'temperature':temp,'tools':{'*':False}}}}),encoding='utf-8')
  proc=subprocess.Popen([str(cli),'--standalone','run','--agent','plan','--model',model,'--format','json','--title',stem.name,prompt],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  incoming=queue.Queue()
  def consume():
   for line in proc.stdout:incoming.put(line)
   incoming.put(None)
  threading.Thread(target=consume,daemon=True).start();deadline=time.monotonic()+timeout
  while time.monotonic()<deadline:
   try:line=incoming.get(timeout=min(2,max(.01,deadline-time.monotonic())))
   except queue.Empty:continue
   if line is None:break
   stream.append(line)
   try:event=json.loads(line)
   except ValueError:continue
   if event.get('type')=='step_finish' and event.get('part',{}).get('reason')=='stop':finished=True;break
  if proc.poll() is None:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill()
 raw=b''.join(stream).decode('utf-8');events=[]
 for line in raw.splitlines():
  try:events.append(json.loads(line))
  except ValueError:pass
 text='\n'.join(x.get('part',{}).get('text','') for x in events if x.get('type')=='text')
 data,strict=parse(text)
 record={'model':model,'temperature':temp,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'response_completed':finished,
  'seconds':round(time.monotonic()-started,3),'created_at':datetime.now(timezone.utc).isoformat(),'strict_json':strict,
  'parsed':data,'text':text,'steps':[x['part'] for x in events if x.get('type')=='step_finish'],
  'tool_events':[x.get('type') for x in events if 'tool' in x.get('type','')]}
 stem.parent.mkdir(parents=True,exist_ok=True);stem.with_suffix('.jsonl').write_text(raw,encoding='utf-8');stem.with_suffix('.prompt.txt').write_text(prompt,encoding='utf-8');save(stem.with_suffix('.json'),record)
 if not finished or data is None:raise ValueError('No complete structured response: '+stem.name)
 return record

def brief_payload(b):return {'id':b['id'],'brief':b['brief']}
def build_tasks(split,mode,batch):
 subset=briefs(split)[batch*3:(batch+1)*3]
 contexts={x['brief_id']:x for x in read(BASE/f'data/{split}-contexts.json')['results']}
 tasks=[];audit=[]
 for b in subset:
  row=brief_payload(b);selected=contexts[b['id']]['selected'] if mode=='rag' else []
  if selected:row['language_examples']=[{'id':x['id'],'format':x['card']['format'],'sample':x['card']['copy']} for x in selected]
  tasks.append(row);audit.append({'brief_id':b['id'],'context_ids':[x['id'] for x in selected]})
 return subset,tasks,audit

def generate(split,mode,rep,batch):
 target=BASE/f'{split}/{mode}__{rep}__{batch}.json'
 if target.exists():return target.name+' EXISTS'
 subset,tasks,audit=build_tasks(split,mode,batch)
 guide=(BASE/'data/writing-guide.txt').read_text(encoding='utf-8')
 common=('Ты опытный русский редактор и сценарист личных продаж. Выполни независимые брифы. Не используй инструменты. '
  'Все сведения о продукте берутся только из каждого брифа. Примеры передают язык и прием, не факты. '
  'Пиши естественно, с конкретными действиями и пользой для человека, без натужных метафор и пустой эмпатии. '
  'Встреча уже идет. Не используй букву ё и длинное тире. '
  'Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}. '
  'Все ID по одному разу. Соблюдай объем и число подписей.\nРедакционное руководство:\n'+guide)
 writer=call(common+'\nНапиши первую законченную версию каждого эпизода.\n'+json.dumps(tasks,ensure_ascii=False),BASE/f'{split}/raw/{mode}__{rep}__{batch}_writer',GENERATOR,.6)
 first=writer['parsed'].get('answers',[])
 editor_prompt=(common+'\nТеперь отредактируй черновики. Это не оценка баллами. Убери неточный смысл, грамматические ошибки, '
  'неподтвержденные свойства, бытовые несуразности, подписи без пользы и реплики, которые нельзя сказать клиенту. '
  'Не делай текст суше ради краткости. Сохрани хорошие фразы. Служебная инструкция не становится клиентским абзацем. '
  'Отдельно сверь число помещений, видимые объекты и логику действий. Если вопрос один, не повторяй его в двух полях. '
  'Верни только окончательный JSON той же структуры.\nБрифы и образцы:\n'+json.dumps(tasks,ensure_ascii=False)+'\nЧерновики:\n'+json.dumps(first,ensure_ascii=False))
 editor=call(editor_prompt,BASE/f'{split}/raw/{mode}__{rep}__{batch}_editor',GENERATOR,.25)
 answers=editor['parsed'].get('answers',[]);expected={x['id'] for x in subset}
 if len(answers)!=len(expected) or {x['id'] for x in answers}!=expected:raise ValueError('Missing or duplicate answers')
 save(target,{'split':split,'mode':mode,'rep':rep,'batch':batch,'generator':GENERATOR,'pipeline':'writer_then_editor',
  'context_audit':audit,'answers':answers,'writer_file':f'raw/{mode}__{rep}__{batch}_writer.json','editor_file':f'raw/{mode}__{rep}__{batch}_editor.json'})
 return target.name+' OK'

def candidate_list(split,bid,rep):
 items=[]
 if split=='development':
  old=read(LAB/f'results/manual__{rep}.json');items.append({'mode':'previous_manual','answer':next(a for a in old['answers'] if a['id']==bid)})
 for mode in ['guide','rag']:
  found=[]
  for p in (BASE/split).glob(f'{mode}__{rep}__*.json'):found.extend(read(p)['answers'])
  items.append({'mode':mode,'answer':next(x for x in found if x['id']==bid)})
 for x in items:x['key']=hashlib.sha256(f'{split}:{bid}:{rep}:{x["mode"]}:v2'.encode()).hexdigest()[:12]
 items.sort(key=lambda x:x['key'])
 return [{**x,'label':chr(65+i)} for i,x in enumerate(items)]

def review(split,rep,batch):
 target=BASE/f'{split}/review__{rep}__{batch}.json'
 if target.exists():return target.name+' EXISTS'
 subset=briefs(split)[batch*3:(batch+1)*3];tasks=[];mapping=[]
 for b in subset:
  vs=candidate_list(split,b['id'],rep)
  tasks.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':x['label'],'copy':x['answer']} for x in vs]})
  mapping.extend({'brief_id':b['id'],'rep':rep,'mode':x['mode'],'label':x['label'],'key':x['key']} for x in vs)
 prompt=('Ты независимый русскоязычный редактор. Тебе неизвестны модели и способы подготовки вариантов. '
  'Нет желаемого победителя или целевого балла. Не используй инструменты. Оцени каждый вариант строго по брифу. '
  'Шесть критериев в порядке: естественность русского языка 0..25, конкретность 0..20, польза клиенту 0..20, '
  'связность рассказа 0..15, соблюдение вводных 0..10, пригодность для экрана или устной речи 0..10. '
  'Это та же рубрика, что для исходного эксперимента. Называй конкретное основание, а не общую похвалу. '
  'Неподтвержденные существенные свойства, давление и раскрытие внутренних заметок обозначь hard_fail=true. '
  'Обычную неудачную фразу не считай критической ошибкой. Число слов проверяется программой отдельно. '
  'Проверь связь подписи с видимым объектом, достоверность действия, отсутствие выдуманной мебели или помещений. '
  'Реплика должна быть готова к произнесению, если бриф просит реплику. '
  'Для каждого варианта также укажи ready_without_rewrite: годится ли он для показа после небольших правок, без переписывания смысла. '
  'Верни только JSON {"reviews":[{"id":"...","variants":[{"label":"A","scores":[0,0,0,0,0,0],'
  '"hard_fail":false,"ready_without_rewrite":true,"reason":"конкретное основание"}],"preferred":"A или tie","why":"сравнение"}]}. '
  'Оцени все буквы и все брифы.\n'+json.dumps(tasks,ensure_ascii=False))
 result=call(prompt,BASE/f'{split}/raw/review__{rep}__{batch}',REVIEWER,.2)
 save(target,{'reviewer':REVIEWER,'split':split,'rep':rep,'batch':batch,'mapping':mapping,'reviews':result['parsed'].get('reviews',[])})
 return target.name+' OK'

def main():
 p=argparse.ArgumentParser();p.add_argument('operation',choices=['generate','review']);p.add_argument('--split',choices=['development','validation'],default='development');p.add_argument('--reps',default='1,2');p.add_argument('--batches',default='0,1,2,3');p.add_argument('--modes',default='guide,rag');p.add_argument('--workers',type=int,default=3);a=p.parse_args()
 jobs=[]
 for rep in map(int,a.reps.split(',')):
  for batch in map(int,a.batches.split(',')):
   if a.operation=='generate':jobs.extend((generate,(a.split,m,rep,batch)) for m in a.modes.split(','))
   else:jobs.append((review,(a.split,rep,batch)))
 with ThreadPoolExecutor(max_workers=a.workers) as pool:
  pending=[pool.submit(fn,*args) for fn,args in jobs]
  failures=[]
  for job in as_completed(pending):
   try:print(job.result(),flush=True)
   except Exception as error:failures.append(str(error));print('FAILED',str(error),flush=True)
  if failures:raise SystemExit('Incomplete jobs retained for explicit retry: '+str(len(failures)))

if __name__=='__main__':main()
