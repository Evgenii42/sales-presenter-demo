"""Independent model review. Reviewer receives letters, never experimental modes."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,re,subprocess,tempfile,time,threading,queue

ROOT=Path(__file__).resolve().parents[1]
MODES=['plain','guide','manual','retrieval']
MODEL=os.environ.get('EDITORIAL_REVIEW_MODEL','togetherai/zai-org/GLM-5.3-Flash')
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8'))
def save(name,value):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def variants(id,rep):
 values=[]
 for mode in MODES:
  run=read(f'results/{mode}__{rep}.json');answer=next(x for x in run['answers'] if x['id']==id)
  key=hashlib.sha256(f'{id}:{rep}:{mode}:editorial-v1'.encode()).hexdigest()[:12]
  values.append(dict(mode=mode,key=key,answer=answer))
 values.sort(key=lambda x:x['key'])
 return [dict(v,label=chr(65+i)) for i,v in enumerate(values)]

def run(rep,half,subset=None):
 name=f'review__{rep}__{half}'+(f'_part{subset}' if subset is not None else '');out=ROOT/'results'/f'{name}.json'
 if out.exists():
  existing=read('results/'+name+'.json')
  if existing.get('reviewer')==MODEL:return name+' EXISTS'
  raise ValueError('Existing review has a different reviewer; archive it before running a uniform comparison')
 briefs=read('data/briefs.json')['briefs'][half*6:(half+1)*6]
 if subset is not None:briefs=briefs[subset*3:(subset+1)*3]
 cases=[];mapping=[]
 for b in briefs:
  values=variants(b['id'],rep)
  cases.append({'id':b['id'],'brief':b['brief'],'variants':[{'label':v['label'],'copy':v['answer']} for v in values]})
  mapping.extend({'brief_id':b['id'],'rep':rep,'label':v['label'],'mode':v['mode'],'key':v['key']} for v in values)
 prompt=('Ты независимый русскоязычный редактор. Оцени варианты текстов строго по брифу и качеству русского языка. '
 'Не используй инструменты. Тебе не сообщены способы подготовки вариантов. Нет желаемого победителя и целевого балла. '
 'За каждый вариант дай шесть целочисленных оценок в порядке: естественность русского языка 0..25, конкретность 0..20, '
 'польза клиенту 0..20, связность рассказа 0..15, соблюдение вводных 0..10, пригодность для экрана или устной речи 0..10. '
 'Называй точный недостаток, а не общую похвалу. Красивый слоган без содержания не получает высокий балл. '
 'Особенно проверь: нет ли выдуманных свойств, переноса чужих услуг, неверных подписей к объекту, повторной анкеты, '
 'лишних вопросов, давления или внутренних заметок в клиентском тексте. Неподтвержденный существенный факт, давление '
 'или раскрытие личных данных обозначь hard_fail=true с короткой причиной. Слабая стилистика сама по себе не hard fail. '
 'Количество слов оценивается отдельно программой, не угадывай нарушение длины. Поле manager_cue может содержать реплику или действие по брифу. '
 'На каждый бриф выбери предпочтительную букву или tie и объясни сравнение одной фразой. '
 'Верни только JSON {"reviews":[{"id":"B01","variants":[{"label":"A","scores":[0,0,0,0,0,0],'
 '"hard_fail":false,"reason":"конкретный недостаток или преимущество"}],"preferred":"A","why":"почему"}]}. '
 f'Все четыре буквы и все {len(cases)} брифа обязательны.\n'+json.dumps(cases,ensure_ascii=False))
 if len(prompt)>29000:raise ValueError('Prompt exceeds safe Windows command-line size')
 cli=Path(os.environ['LOCALAPPDATA'])/'Programs/ai.opencode.desktop/resources/opencode-cli.exe'
 started=time.monotonic()
 with tempfile.TemporaryDirectory(prefix='editorial-blind-review-') as cwd:
  Path(cwd,'opencode.json').write_text(json.dumps({'$schema':'https://opencode.ai/config.json','agent':{'plan':{'temperature':0.2,'tools':{'*':False}}}}),encoding='utf-8')
  p=subprocess.Popen([str(cli),'--standalone','run','--agent','plan','--model',MODEL,'--format','json','--title',name,prompt],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  received=queue.Queue();parts=[];finished=False
  def reader():
   for line in p.stdout:received.put(line)
   received.put(None)
  threading.Thread(target=reader,daemon=True).start()
  deadline=time.monotonic()+120
  while time.monotonic()<deadline:
   try:line=received.get(timeout=min(2,max(.01,deadline-time.monotonic())))
   except queue.Empty:continue
   if line is None:break
   parts.append(line)
   try:event=json.loads(line)
   except ValueError:continue
   if event.get('type')=='step_finish' and event.get('part',{}).get('reason')=='stop':finished=True;break
  if p.poll() is None:
   p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill()
  raw=b''.join(parts).decode('utf-8')
  if not finished:
   save('results/'+name+'.timeout.json',{'reviewer':MODEL,'rep':rep,'half':half,'subset':subset,'status':'no_completed_response','seconds':round(time.monotonic()-started,2)})
   (ROOT/'results/raw'/f'{name}.partial.jsonl').write_text(raw,encoding='utf-8');return name+' INCOMPLETE'
 (ROOT/'results/raw'/f'{name}.jsonl').write_text(raw,encoding='utf-8')
 events=[]
 for line in raw.splitlines():
  try:events.append(json.loads(line))
  except ValueError:pass
 content='\n'.join(e.get('part',{}).get('text','') for e in events if e.get('type')=='text')
 strict_json=True
 try:parsed=json.loads(content)
 except ValueError:
  strict_json=False
  wrapped=re.fullmatch(r'```(?:json)?\s*(.*?)\s*```',content.strip(),flags=re.S)
  try:parsed=json.loads(wrapped.group(1)) if wrapped else None
  except ValueError:parsed=None
 save('results/'+name+'.json',{'reviewer':MODEL,'rep':rep,'half':half,'seconds':round(time.monotonic()-started,2),'returncode':p.returncode,
  'created_at':datetime.now(timezone.utc).isoformat(),'mapping':mapping,'parsed':parsed,'strict_json':strict_json,'raw_text':content,
  'steps':[e['part'] for e in events if e.get('type')=='step_finish']})
 return name+(' OK' if parsed else ' INVALID')

if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=2) as pool:
  jobs=[pool.submit(run,r,h) for r in [1,2] for h in [0,1]]
  for job in as_completed(jobs):print(job.result(),flush=True)
