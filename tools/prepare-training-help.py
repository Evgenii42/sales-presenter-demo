"""Import an existing authorized training movie; never generate speech or music."""
from pathlib import Path
import json,hashlib,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path('C:/Users/ZEA/Documents/Codex/2026-12-24/samolet-platform-training-video/outputs/Как провести встречу — с озвучкой.mp4')
BIN='C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/'
work=ROOT/'work/training-help';work.mkdir(exist_ok=True)
probe=json.loads(subprocess.check_output([BIN+'ffprobe.exe','-v','error','-show_streams','-show_format','-of','json',str(SOURCE)]))
duration=float(probe['format']['duration']);assert duration>238 and duration<250
assert any(s['codec_type']=='audio' for s in probe['streams'])
subprocess.run([BIN+'ffmpeg.exe','-v','error','-xerror','-i',str(SOURCE),'-map','0:v:0','-map','0:a:0','-f','null','NUL'],check=True,capture_output=True)
data=SOURCE.read_bytes();sha=hashlib.sha256(data).hexdigest();rel=f'media/training/meeting-{sha[:20]}.mp4';poster=rel.replace('.mp4','-poster.jpg')
canonical=ROOT/'outputs/eco-bunino-hugo/static'
dest=canonical/rel;dest.parent.mkdir(exist_ok=True)
if dest.exists():assert dest.read_bytes()==data
else:dest.write_bytes(data)
if not (canonical/poster).exists():subprocess.run([BIN+'ffmpeg.exe','-v','error','-n','-ss','0.5','-i',str(dest),'-frames:v','1','-vf','scale=960:-2','-q:v','3',str(canonical/poster)],check=True)
chapters=[(0,'С чего начать'),(3,'Клиентский экран и Толк'),(32,'Структура блоков'),(46,'Потребности и будущие истории'),(79,'Видео и главы'),(112,'Реплика и запрос'),(133,'Завершение встречи'),(156,'Редактор и своя версия'),(195,'Курсор и отметки'),(218,'Рисование на клиентском слайде')]
catalogue={'schemaVersion':1,'videos':[{'id':'meeting-walkthrough','category':'training','title':'Как провести встречу','description':'Клиентский экран, блоки, потребности и работа с редактором. С русской озвучкой.','status':'draft','duration':duration,'src':rel,'poster':poster,'chapters':[{'time':t,'title':title} for t,title in chapters]}]}
current=ROOT/'workspaces/evgeniiz/training-videos.json'
if current.exists():catalogue['videos'] += [v for v in json.loads(current.read_bytes())['videos'] if v['id']!='meeting-walkthrough']
for prefix in [ROOT,canonical]:
 p=prefix/'workspaces/evgeniiz/training-videos.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(catalogue,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (prefix/'training-videos.json').write_text(json.dumps(catalogue,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==sha,'Source changed while importing'
receipt={'source':str(SOURCE),'sha256':sha,'bytes':len(data),'duration':duration,'path':rel,'poster':poster,'audio':'existing authorized Russian speech retained; no new generation','fullDecode':True,'status':'draft'}
(work/'media-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Existing narrated movie imported:',duration,'seconds;',len(chapters),'chapters;',len(data),'bytes')
