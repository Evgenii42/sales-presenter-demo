"""Remove architecture placeholder intervals and pet slogan copy; preserve technical animation."""
import argparse,importlib.util,json,pathlib,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=pathlib.Path(__file__).resolve().parents[1];sp=importlib.util.spec_from_file_location('clean',R/'tools/clean-main-video-copy.py');c=importlib.util.module_from_spec(sp);sp.loader.exec_module(c);O=c.O;A=R/'outputs/main-architecture-brand-r03-2026-12-21';F=c.FF;run=c.run
current=c.read(R/'outputs/friday-showcase-2026-12-21/current.private.json')
ap=argparse.ArgumentParser();ap.add_argument('--scenes',nargs='*');targets=ap.parse_args().scenes
def alias(scene):return next(v['images']['hero']['src']for k,v in current['scenes'].items()if k.startswith('[')and json.loads(k)[1]==scene)
def assemble(scene,source,rows,oldframes,oldalias):
 folder=O/scene;folder.mkdir(exist_ok=True,parents=True);args=[F,'-v','error','-y','-threads','1','-filter_complex_threads','1','-i',source];vf=[];ns=[];edl=[];cursor=0;inp=1
 for j,row in enumerate(rows):
  n=row['end']-row['start'];s=f'[0:v]trim=start_frame={row["start"]}:end_frame={row["end"]},setpts=PTS-STARTPTS,setsar=1,format=yuv420p'
  if row.get('still'):args+=['-loop','1','-framerate','25','-i',row['still']];s=f'[{inp}:v]trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p';inp+=1
  if row.get('footer'):
   png=folder/f'overlay-{j}.png';im=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(im);d.rectangle((0,850,1919,1079),fill='white');d.text((96,950),row['footer'],font=ImageFont.truetype(str(c.FONT),40),fill='black');im.save(png);args+=['-loop','1','-framerate','25','-i',png];vf.append(s+f'[base{j}]');vf.append(f'[base{j}][{inp}:v]overlay=shortest=1[v{j}]');inp+=1
  else:vf.append(s+f'[v{j}]')
  ns.append(f'[v{j}]');edl.append({'sourceStart':row['start'],'sourceEnd':row['end'],'start':cursor,'end':cursor+n,'label':row['label'],'footer':row.get('footer'),'recomposedStill':bool(row.get('still'))});cursor+=n
 vf.append(''.join(ns)+f'concat=n={len(ns)}:v=1:a=0[v]');raw=folder/'encoded.webm';dest=folder/(scene.lower().replace('.','-')+'-clean-r05.webm');run(args+['-filter_complex',';'.join(vf),'-map','[v]','-an','-frames:v',cursor,'-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-threads','2','-row-mt','1','-crf','23','-b:v','0','-r','25',raw]);meta=';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/25\nSTART={x["start"]}\nEND={x["end"]}\ntitle={x["label"]}\n'for x in edl);(folder/'chapters.ffmeta').write_text(meta,'utf8');run([F,'-v','error','-y','-i',raw,'-i',folder/'chapters.ffmeta','-map','0:v','-map_chapters','1','-map_metadata','1','-c','copy',dest]);md5=run([F,'-v','error','-threads','1','-i',dest,'-f','framemd5','-threads','1','-']).decode();decoded=sum(1 for l in md5.splitlines()if l and not l.startswith('#'));assert decoded==cursor
 samples=[]
 for x in edl:
  for tag,n in [('head',x['start']),('mid',(x['start']+x['end'])//2),('tail',x['end']-1)]:
   jpg=folder/f'qa-{n:04}.jpg';run([F,'-v','error','-y','-threads','1','-ss',n/25,'-i',dest,'-frames:v','1','-vf','scale=640:360','-threads','1',jpg]);samples.append({'frame':n,'file':jpg.name,'tag':tag})
 board=Image.new('RGB',(1920,390*((len(samples)+2)//3)),'white');draw=ImageDraw.Draw(board)
 for j,x in enumerate(samples):xy=(j%3*640,j//3*390);board.paste(Image.open(folder/x['file']),xy);draw.text((xy[0]+8,xy[1]+362),str(x['frame'])+' / 25',font=ImageFont.truetype(str(c.FONT),20),fill='black')
 board.save(folder/'decoded-contact.jpg',quality=90);c.save(folder/'delivery.json',{'scene':scene,'file':dest.relative_to(O).as_posix(),'oldAlias':oldalias,'sha256':c.sha(dest),'bytes':dest.stat().st_size,'frames':cursor,'oldFrames':oldframes,'fps':25,'chapters':[[x['start']/25,x['label']]for x in edl],'edl':edl,'fullDecodedFrames':decoded,'samples':samples});print('CLEAN',scene,oldframes,'->',cursor,flush=True)
films=c.read(A/'release.json')['films'];edls={f['scene']:f.get('edl',[])for f in c.read(A/'plan.json')['films']}
for scene,ids in [('B07',[2,5]),('B07C',[2,3,4,5]),('S73.1',[1,2,3,4])]:
 if targets and scene not in targets:continue
 f=next(x for x in films if x['scene']==scene);source=A/f['file'];assert c.sha(source)==f['sha256'];probe=json.loads(run([c.FP,'-v','error','-show_streams','-of','json',source]));assert all(x['codec_type']!='audio'for x in probe['streams']);rows=[]
 for i in ids:
  x=edls[scene][i];label={'B07':{2:'Оконные проемы и рамы',5:'Материалы фасада'}}.get(scene,{}).get(i,x['title']);rows.append({'start':x['startFrame'],'end':x['endFrame'],'label':label,**({'footer':label}if scene=='B07'else{})})
 assemble(scene,source,rows,f['frames'],alias(scene))
# Pet: retain courtyard, forest and the real pickup point, without repeated entry/return shots.
petdir=R/'outputs/main-pet-brand-r03-2026-12-21';pre=R/'outputs/main-pet-life-r02-2026-12-21';spec=importlib.util.spec_from_file_location('pet',petdir/'build.py');pet=importlib.util.module_from_spec(spec);spec.loader.exec_module(pet);folder=O/'S64.1';folder.mkdir(exist_ok=True);rows=[]
for i,label in[(1,'Прогулочная дорожка во дворе'),(2,'Лесная дорожка'),(3,'Мокрый нос · Куприна, 34к2')]:
 shot=pet.D['shots'][i];im=Image.new('RGB',(1920,1080),'white')
 if i in[1,2]:
  photo=pet.photos['walk'if i==1 else'forest'];pic=ImageOps.contain(photo,(1920,930),Image.Resampling.LANCZOS);im.paste(pic,((1920-pic.width)//2,(930-pic.height)//2));ImageDraw.Draw(im).text((96,980),label,font=ImageFont.truetype(str(c.FONT),40),fill='black')
 else:
  d=ImageDraw.Draw(im);d.text((96,70),label,font=ImageFont.truetype(str(c.FONT),48),fill='black');d.text((96,145),'Самовывоз интернет-заказов · после подтверждения готовности',font=ImageFont.truetype(str(c.FONT),36),fill='black')
  for j,source in enumerate(pet.shops):
   pic=ImageOps.contain(source,(552,570),Image.Resampling.LANCZOS);x=96+j*588;im.paste(pic,(x+(552-pic.width)//2,235+(570-pic.height)//2));d.text((x,835),['Фасад с пунктом выдачи','Вход','Внутри пункта'][j],font=ImageFont.truetype(str(c.FONT),30),fill='black')
  d.text((96,940),'Фото: официальный сайт «Мокрый нос» · mokryinos.ru',font=ImageFont.truetype(str(c.FONT),24),fill='black')
 image=folder/f'clean-{i}.png';im.save(image);rows.append({'start':shot['start'],'end':shot['end'],'label':label,'still':image})
delivery=c.read(petdir/'DELIVERY.json');assemble('S64.1',petdir/delivery['file'],rows,delivery['frames'],alias('S64.1'));c.save(O/'release.json',{'scope':'main only; no author branch changes','films':[c.read(p)for p in O.glob('*/delivery.json')]})
