from pathlib import Path
import json,urllib.request,time
lab=Path(__file__).resolve().parent
for kind in ['content-six','content-seven','content-eight-to-ten','code']:
 prompt=(lab/(kind+'.prompt.txt')).read_text(encoding='utf8');start=time.monotonic();result={'model':'gemma4-local-review'}
 try:
  req=urllib.request.Request('http://127.0.0.1:8094/v1/chat/completions',data=json.dumps({'model':'gemma4-local-review','messages':[{'role':'user','content':prompt}],'temperature':0.1,'max_tokens':2600}).encode(),headers={'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=300)as response:result['response']=json.load(response)
  raw=result['response']['choices'][0]['message']['content'].strip().removeprefix('```json').removesuffix('```').strip()
  try:result['review']=json.loads(raw)
  except ValueError:result['parse_error']=True
 except Exception as e:result['error']=str(e)
 result['seconds']=round(time.monotonic()-start,1);(lab/(kind+'-gemma.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'kind':kind,'review':result.get('review'),'error':result.get('error')},ensure_ascii=True),flush=True)
