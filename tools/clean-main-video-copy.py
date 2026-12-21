"""Remove added filler/duplicate montage; retain distinct facts and registered author layers."""
import argparse,concurrent.futures,hashlib,json,pathlib,subprocess
from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageOps
R=pathlib.Path(__file__).resolve().parents[1];O=R/'outputs/main-video-copy-cleanup-2026-12-21';OLD=R/'outputs/main-ordinary-brand-r03-2026-12-21';FF=pathlib.Path('C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/ffmpeg.exe');FP=FF.with_name('ffprobe.exe');FONT=R/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Regular.otf'
# id -> (original chapter, concise factual caption for rebuilt still, existing top title)
PLAN={
 'E01.1':[(1,None,False),(2,'Кабинет 3D-моделирования',False),(4,None,False),(5,None,False),(8,'Концертный зал',False),(12,None,False)],
 'E01.3':[(1,None,False),(6,None,False),(7,None,False),(8,None,False)],
 'E01.4':[(1,'«Альфа»: живопись, хореография, робототехника и 3D-печать',False),(4,'3D-моделирование',False),(5,'ИТ-полигон',False),(11,'Самолет Арена · фигурное катание, массовые сеансы и прокат',False)],
 'E02.1':[(1,'Лес у границы квартала',True),(2,'Дворы и прогулочные дорожки',True),(4,'Экотропа до «Новомосковской» · около 2,2 км в одну сторону',False),(5,'Места для отдыха во дворе',True)],
 'E02.3':[(1,'XFIT Point · Куприна, 38к1 · тренажеры и свободные веса',True),(2,'Спортивные площадки во дворе',True),(5,'Самолет Арена · массовое катание и прокат',True)],
 'E03.1':[(2,'French Bakery · проспект Куприна, 40к1',False),(10,'Пункты выдачи на первых этажах',False)],
 'E03.2':[(4,'МЕГА Теплый Стан · магазины для дома и одежды',True),(5,'Пункты выдачи на первых этажах квартала',True)],
 'E04.1':[(2,'Горздрав № 2473 · проспект Куприна, 34/2',True)],
 'E04.2':[(1,'Поликлиника Троицкая · филиал № 2',True),(2,'Филиал № 2 · Фитаревская, 27с1',True),(3,'ММКЦ «Коммунарка» · Сосенский Стан, 8с1, корпус 5',True)],
 'S61.1':[(1,'Качели и пергола',True),(2,'Канатная паутина и горка',True),(3,'Площадка для игры с мячом',True),(5,'Зеленая аллея',True),(6,'Игровой парк «Зоополис»',True),(7,'Освещение прогулочных дорожек',True)],
 'S62.1':[(1,'Турники, кольца и рукоход',True),(2,'Площадка для занятий на свежем воздухе',True),(4,'Игровая площадка во дворе',True),(5,None,False),(6,'Самолет Арена · массовое катание',False)],
 'S63.1':[(1,'Аллея, качели и пергола',True),(2,'Лежаки и скамьи',True),(4,'Беседка и шахматные столы',True)],
 'T01.1':[(2,None,False),(3,None,False),(4,None,False)],
 'T01.2':[(i,None,False)for i in[2,3,4,5,6,7]]+[(8,'До метро по экотропе — около 25 минут, в зависимости от корпуса',False),(13,None,False)],
 'T01.3':[(i,None,False)for i in[1,2,3,4,5,8,9]],
 'T02.1':[(i,None,False)for i in[2,3,4]],
 'T02.3':[(1,None,False),(2,'МГУ',True),(3,None,False),(4,'Кремль и Москва-река',True),(6,'Аэропорт Внуково',True),(7,'Внуково · путь до терминала считают отдельно',True)],
 'T02.4':[(1,None,False),(4,None,False)],
 'T02.5':[(1,None,False),(4,None,False)],
 'T02.6':[(i,None,False)for i in[1,2,3,4,5,6,7,10]],
 'U05':[(i,None,False)for i in[1,2,3,4,5,6]],
}
NOTES={'E02.3':{1:'Справа — пример занятия; расписание и условия уточняются в клубе'},'E04.2':{3:'Для взрослой профильной консультации; запись и отделение уточняются отдельно'},'T01.3':{6:'Полный путь от квартиры и пересадки считают отдельно'}}
ARROW_LABELS={'S61.1':{1:['Качели','Пергола','Места для отдыха'],2:['Канатная паутина','Горка','Скамьи рядом с площадкой','Прогулочная дорожка'],3:['Игровая площадка','Площадка для мяча','Места для отдыха'],5:['Детская горка','Аллея','Лежаки рядом с площадкой'],6:['Горка-слон','Скамьи у площадки','Игровой тоннель'],7:['Освещение дорожек']},'S62.1':{1:['Кольца и рукоход','Турники','Спортивные снаряды'],2:['Зеленая зона','Газон','Места для отдыха'],4:['Игровая площадка','Площадка для мяча','Места для отдыха']},'S63.1':{1:['Пергола','Качели','Прогулочная аллея','Скульптуры'],2:['Пергола','Дорожки','Лежаки','Скамьи'],4:['Беседка','Шахматный стол']}}
NATIVE_FOOTERS={'T01.1':{2:'Остановки у квартала',3:'Автобусы № 971 и 917',4:'Экотропа до «Новомосковской»'},'T01.2':{2:'Учеба, работа и встречи · время в метро',3:'Стадионы · время в метро',4:'Аэропорты · время до станции пересадки, без пути до терминала',5:'Вокзалы Москвы · время в метро',6:'Вокзалы Москвы · время в метро',7:'Направления от «Новомосковской» · время в метро'},'T01.3':{1:'«Новомосковская» — действующая станция',2:'«Сосенки» — строящаяся станция',3:'Пересадка на БКЛ — «Новаторская»',4:'Пересадка на МЦК — «ЗИЛ»',5:'17 и 29 минут — от действующей «Новомосковской»',8:'',9:''},'T02.1':{2:'Выезд на проспект Куприна',3:'Калужское шоссе · ориентир до МКАД — 10 минут без пробок',4:'Пунктир — проектируемые дороги'},'T02.3':{1:'Выезд из квартала через проспект Куприна',3:'Калужское шоссе · полный путь считают до нужного адреса'},'T02.4':{1:'Ландшафтный парк «Южное Бутово»'},'T02.5':{1:'Наземная парковка у квартала'},'T02.6':{1:'Время в метро от «Новомосковской»',2:'Парки и стадионы · время в метро',3:'Аэропорты · время до станции пересадки, без пути до терминала',4:'Вокзалы Москвы · время в метро',5:'Вокзалы Москвы · время в метро',6:'Время в метро; полный путь от квартиры — отдельно',7:'Время в метро; полный путь от квартиры — отдельно'},'U05':{1:'Эко Бунино и транспортные ориентиры',2:'Выезды из квартала',3:'Действующие станции и строящиеся «Сосенки»',4:'Южный участок Троицкой линии строится',5:'Троицк · парк «Правый берег Десны»',6:'Троицк · «Физическая кунсткамера»'}}
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd):
 p=subprocess.run([str(x)for x in cmd],capture_output=True);assert p.returncode==0,p.stderr.decode('utf8','replace')[-2500:];return p.stdout
def still(scene,row,label,topTitle,dest):
 if row.get('captions'):
  ns={'__file__':str(OLD/'prepare.py')};code=(OLD/'prepare.py').read_text('utf8');exec(code[:code.index('films=load')],ns);ann=Image.open(R/row['arrowLayer']).convert('RGBA');previous=ann.copy();draw=ImageDraw.Draw(ann);labels=ARROW_LABELS[scene][row['chapter']];assert len(labels)==len(row['captions']);mask=Image.new('L',ann.size,255);md=ImageDraw.Draw(mask)
  for item,short in zip(row['captions'],labels):
   b=item['sourceBox'];draw.rectangle((b[0],b[1],b[2]-1,b[3]-1),fill=(0,0,0,0));ns['trap'](draw,b);lines=ns['wrap'](draw,short,ns['font'](32,True),b[2]-b[0]-44);assert len(lines)*38<b[3]-b[1];y=b[1]+(b[3]-b[1]-len(lines)*38)/2
   for line in lines:draw.text((b[0]+22,y),line,font=ns['font'](32,True),fill='black');y+=38
   md.rectangle((b[0],b[1],b[2]-1,b[3]-1),fill=0)
  ann=Image.composite(previous,ann,mask)
  assert not ImageChops.multiply(ImageChops.difference(ann,previous).convert('L'),mask).getbbox(),'Arrow pixels outside label boxes changed';base=Image.open(R/row['photoLayer']).convert('RGBA');base.alpha_composite(ann);pic=base.crop((0,126,1920,1008)).convert('RGB');box=(0,126,1920,1008);top=0
 else:
  original=Image.open(OLD/row['still']).convert('RGB');top=180 if topTitle else 96;part=original.crop((0,top,1920,780));diff=ImageChops.difference(part,Image.new('RGB',part.size,'white')).convert('L');box=diff.point(lambda n:255 if n>7 else 0).getbbox();assert box;pic=part.crop(box)
 # Remove only compositor whitespace and text outside the registered photograph layer.
 im=Image.new('RGB',(1920,1080),'white');fit=ImageOps.contain(pic,(1920,930),Image.Resampling.LANCZOS);im.paste(fit,((1920-fit.width)//2,(930-fit.height)//2));d=ImageDraw.Draw(im);font=ImageFont.truetype(str(FONT),38);assert d.textlength(label,font=font)<=1728,label
 d.text((96,980),label,font=font,fill='black')
 # Preserve required distinction between a facility photo and contextual/illustrative photo.
 if scene=='E04.1':d.text((96,939),'Контекст квартала · часы и наличие уточняются в аптеке',font=ImageFont.truetype(str(FONT),24),fill='black')
 note=NOTES.get(scene,{}).get(row['chapter'])
 if note:d.text((96,939),note,font=ImageFont.truetype(str(FONT),24),fill='black')
 im.save(dest);return{'sourcePreparedStill':row['still'],'photoBoundsInPreparedStill':[box[0],box[1]+top,box[2],box[3]+top],'registeredAuthorLabelsAndArrowsPreserved':bool(row.get('preservesRegisteredAuthorArrows'))}
def build(scene):
 folder=O/scene;folder.mkdir(parents=True,exist_ok=True);old=read(OLD/scene/'delivery.json');src=OLD/old['file'];assert sha(src)==old['sha256'];rows=read(OLD/scene/'projection.json');recipe={'scene':scene,'sourceSha':old['sha256'],'plan':PLAN[scene]};
 if scene in NOTES:recipe['contextNotes']=NOTES[scene]
 if scene in ARROW_LABELS:recipe['arrowLabels']=ARROW_LABELS[scene]
 if scene in NATIVE_FOOTERS:recipe['nativeFooters']=NATIVE_FOOTERS[scene]
 sig=hashlib.sha256(json.dumps(recipe,ensure_ascii=False).encode()).hexdigest()
 if(folder/'delivery.json').exists():
  cached=read(folder/'delivery.json')
  if cached.get('recipeSha')==sig and sha(O/cached['file'])==cached['sha256']:return cached
 args=[FF,'-v','error','-y','-threads','1','-filter_complex_threads','1','-i',src];filters=[];names=[];edl=[];cursor=0;inp=1
 for j,(idx,label,title)in enumerate(PLAN[scene]):
  row=rows[idx];n=row['endFrame']-row['startFrame'];proof={};chapter=label or old['chapters'][idx][1]
  if label is not None:
   assert row['mode']=='still',(scene,idx);image=folder/f'still-{idx:02}.png';proof=still(scene,row,label,title,image);args+=['-loop','1','-framerate','25','-i',image];stream=f'[{inp}:v]trim=end_frame={n},setpts=PTS-STARTPTS';inp+=1
  else:stream=f'[0:v]trim=start_frame={row["startFrame"]}:end_frame={row["endFrame"]},setpts=PTS-STARTPTS'
  footer=NATIVE_FOOTERS.get(scene,{}).get(idx)
  if footer is not None:
   chapter=footer or 'Парк «Правый берег Десны»';overlay=folder/f'footer-{idx}.png';im=Image.new('RGBA',(1920,1080));dr=ImageDraw.Draw(im);y=930 if scene=='T02.3'else 900;dr.rectangle((0,y,1919,1079),fill='white');fo=ImageFont.truetype(str(FONT),38);assert dr.textlength(footer,font=fo)<=1728
   if footer:dr.text((96,max(y+10,960)),footer,font=fo,fill='black')
   if scene=='U05':dr.text((96,915),'Схема связей; время не рассчитано. © OpenStreetMap contributors',font=ImageFont.truetype(str(FONT),22),fill='black')
   im.save(overlay);args+=['-loop','1','-framerate','25','-i',overlay];filters.append(stream+f',setsar=1,format=yuv420p[base{j}]');filters.append(f'[base{j}][{inp}:v]overlay=shortest=1[v{j}]');inp+=1
  else:filters.append(stream+f',setsar=1,format=yuv420p[v{j}]')
  names.append(f'[v{j}]');edl.append({'sourceChapter':idx,'sourceStart':row['startFrame'],'sourceEnd':row['endFrame'],'start':cursor,'end':cursor+n,'label':chapter,'beforeCopy':row['text'],'action':'replace-added-copy'if label is not None or footer is not None else'keep-native-content',**proof});cursor+=n
 filters.append(''.join(names)+f'concat=n={len(names)}:v=1:a=0[v]');raw=folder/'encoded.webm';dest=folder/(scene.lower().replace('.','-')+'-clean-r05.webm');run(args+['-filter_complex',';'.join(filters),'-map','[v]','-an','-frames:v',cursor,'-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-threads','2','-row-mt','1','-crf','23','-b:v','0','-r','25',raw]);meta=';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/25\nSTART={x["start"]}\nEND={x["end"]}\ntitle={x["label"]}\n'for x in edl);(folder/'chapters.ffmeta').write_text(meta,'utf8');run([FF,'-v','error','-y','-i',raw,'-i',folder/'chapters.ffmeta','-map','0:v','-map_metadata','1','-map_chapters','1','-c','copy',dest]);md5=run([FF,'-v','error','-threads','1','-i',dest,'-f','framemd5','-threads','1','-']).decode();decoded=sum(1 for l in md5.splitlines()if l and not l.startswith('#'));assert decoded==cursor
 samples=[]
 for x in edl:
  for tag,n in [('head',x['start']),('mid',(x['start']+x['end'])//2),('tail',x['end']-1)]:
   jpg=folder/f'qa-{n:04}.jpg';run([FF,'-v','error','-y','-threads','1','-ss',n/25,'-i',dest,'-frames:v','1','-vf','scale=640:360','-threads','1',jpg]);samples.append({'frame':n,'file':jpg.name,'tag':tag})
 board=Image.new('RGB',(1920,390*((len(samples)+2)//3)),'white');draw=ImageDraw.Draw(board)
 for j,x in enumerate(samples):xy=(j%3*640,j//3*390);board.paste(Image.open(folder/x['file']),xy);draw.text((xy[0]+8,xy[1]+362),str(x['frame'])+' / 25',font=ImageFont.truetype(str(FONT),20),fill='black')
 board.save(folder/'decoded-contact.jpg',quality=90);d={'scene':scene,'file':dest.relative_to(O).as_posix(),'oldAlias':'media/editor/review-brand-r03-'+scene.lower().replace('.','-')+'-'+old['sha256'][:8]+'.webm','sha256':sha(dest),'bytes':dest.stat().st_size,'frames':cursor,'oldFrames':old['frames'],'fps':25,'chapters':[[x['start']/25,x['label']]for x in edl],'edl':edl,'fullDecodedFrames':decoded,'samples':samples,'recipeSha':sig};save(folder/'delivery.json',d);print('CLEAN',scene,old['frames'],'->',cursor,flush=True);return d
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--scenes',nargs='*');a=ap.parse_args();O.mkdir(exist_ok=True,parents=True);save(O/'editorial-plan.json',PLAN)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:films=list(pool.map(build,a.scenes or list(PLAN)))
 save(O/'release.json',{'scope':'main only; no drawn-character or author-branch changes','films':[read(p)for p in O.glob('*/delivery.json')]})
