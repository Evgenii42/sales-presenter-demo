"""Import completed example movies from the authorized training thread."""
from pathlib import Path
import json,hashlib,subprocess,re
ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path('C:/Users/ZEA/Documents/Codex/2026-12-24/samolet-platform-training-video/outputs')
BIN='C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/'
canonical=ROOT/'outputs/eco-bunino-hugo/static';catalogue=json.loads((ROOT/'workspaces/evgeniiz/training-videos.json').read_bytes())
for v in catalogue['videos']:v.setdefault('category','training')
items=[('full-meeting','Встреча целиком — от карты проектов до подбора.mp4','Встреча целиком — реплики и таймкоды.md','Встреча целиком: от карты до подбора','Пример диалога менеджера и клиента по девяти блокам.'),('eco-bunino-dialogue','Эко Бунино — пример встречи.mp4','Эко Бунино — диалог и главы.md','Эко Бунино: пример встречи','Семейный запрос, выбор историй, справка и следующий шаг.')]
receipts=[]
for id,filename,script,title,description in items:
 src=SOURCE/filename;data=src.read_bytes();sha=hashlib.sha256(data).hexdigest();rel=f'media/training/example-{id}-{sha[:20]}.mp4';poster=rel.replace('.mp4','-poster.jpg')
 probe=json.loads(subprocess.check_output([BIN+'ffprobe.exe','-v','error','-show_streams','-show_format','-of','json',str(src)]));duration=float(probe['format']['duration'])
 assert any(s['codec_type']=='audio' for s in probe['streams'])
 subprocess.run([BIN+'ffmpeg.exe','-v','error','-xerror','-i',str(src),'-map','0:v:0','-map','0:a:0','-f','null','NUL'],check=True,capture_output=True)
 dest=canonical/rel;dest.parent.mkdir(exist_ok=True)
 if dest.exists():assert dest.read_bytes()==data
 else:dest.write_bytes(data)
 if not(canonical/poster).exists():subprocess.run([BIN+'ffmpeg.exe','-v','error','-n','-ss','0.5','-i',str(src),'-frames:v','1','-vf','scale=960:-2','-q:v','3',str(canonical/poster)],check=True)
 parts=[]
 for m in re.finditer(r'^## (\d{2}):(\d{2}) · (.+)$',(SOURCE/script).read_text(encoding='utf-8'),re.M):
  time=int(m[1])*60+int(m[2]);label=re.sub(r'^\d+ · ','',m[3]).strip();assert time<duration
  parts.append({'time':time,'title':label})
 assert parts and parts[0]['time']==0 and all(a['time']<b['time'] for a,b in zip(parts,parts[1:]))
 item={'id':id,'category':'examples','title':title,'description':description,'status':'draft','duration':duration,'src':rel,'poster':poster,'chapters':parts}
 catalogue['videos']=[v for v in catalogue['videos'] if v['id']!=id]+[item]
 assert hashlib.sha256(src.read_bytes()).hexdigest()==sha,'Source changed during import'
 receipts.append({'id':id,'source':str(src),'sha256':sha,'bytes':len(data),'duration':duration,'path':rel,'poster':poster,'chapters':parts,'fullDecode':True,'audio':'existing supplied narration retained byte-exact'})
for prefix in [ROOT,canonical]:
 (prefix/'workspaces/evgeniiz/training-videos.json').write_text(json.dumps(catalogue,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (prefix/'training-videos.json').write_text(json.dumps(catalogue,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
out=ROOT/'work/training-help';out.mkdir(exist_ok=True);(out/'examples-media-receipt.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Imported two real example movies with',sum(len(r['chapters']) for r in receipts),'chapters')
