from render import *
import hashlib,datetime,io,base64,urllib.request
from PIL import ImageDraw
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
qa=P/'qa';qa.mkdir(exist_ok=True)
rows=[];montage=Image.new('RGB',(1200,675))
for ix,(name,shots) in enumerate(timeline.items()):
 path=P/(name+'.webm')
 record=subprocess.run([ff,'-hide_banner','-xerror','-i',str(path),'-vf','scale=320:180','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
 log=record.stderr.decode(errors='replace');(qa/(name+'-decode.log')).write_text(log,'utf8')
 raw=record.stdout;sz=320*180*3;end=shots[-1]['end']
 assert len(raw)==sz*end and '1920x1080' in log and '25 fps' in log and 'Audio:' not in log and path.stat().st_size<20*1024**2
 def still(k):return Image.frombytes('RGB',(320,180),raw[k*sz:(k+1)*sz])
 sheet=Image.new('RGB',(960,len(shots)*180))
 changes=[]
 for i,s in enumerate(shots):
  for j,k in enumerate((s['start']+10,(s['start']+s['end'])//2,s['end']-6)):
   sheet.paste(still(k),(j*320,i*180))
  changes.append(sum(raw[k*sz:(k+1)*sz]!=raw[(k-1)*sz:k*sz] for k in range(s['start']+1,s['end'])))
 sheet.save(qa/(name+'-motion.jpg'),quality=88)
 picks=[[43,287,497],[128,425,550],[145,272,497]][ix]
 for j,k in enumerate(picks):montage.paste(still(k).resize((400,225)),(j*400,ix*225))
 rows.append(dict(name=name,path=str(path),durationSeconds=end/25,frames=end,bytes=path.stat().st_size,sha256=sha(path),chapters=[dict(seconds=s['start']/25,title=s['title']) for s in shots],nativeSequence='/Game/Film/'+name.title()+'Cut',map='/Game/Film/'+name.title(),changedFramesPerChapter=changes))
montage.save(qa/'overview.jpg',quality=92)
data=dict(status='Готово к ручному просмотру',workspace='evgeniiz',engine='Unreal Engine 5.8, Paper2D / Sequencer',project=str(P/'Unreal/Samolet.uproject'),render='1920x1080, VP9, 25 fps, без звука. Пиксельный композит по ключам, считанным обратно из Sequencer; растворения по 9 кадров выполняются при композите.',sources=['Фотографии Эко Бунино из architecture-films/story-plan.json, три оригинала в refs/','База знаний Эко Бунино, строки 203–204, 408, 422–423','ARCHITECTURE_CLAIM_LEDGER.md','CoFo Sans Regular и Medium из комплекта Самолета video-kit/kit/fonts'],facts='Схемы иллюстративные, характеристики выбранного корпуса уточняются отдельно. Нет измерений звукоизоляции или экономии.',fontHashes={p.name:sha(p) for p in (P/'fonts').glob('*.otf')},registeredSprites=len(design['assets']),nativeKeyExportSha256=sha(P/'sequencer-export.json'),files=rows,qa='Полное декодирование трех WebM. Листы выборок для каждой главы — qa/. Первая локальная Gemma проверяла титры промежуточной редакции. Приемка в плеере evgeniiz остается основному чату.')
(P/'DELIVERY.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
