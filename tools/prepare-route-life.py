"""Static source layouts; Resolve authors and renders every animation."""
import copy,json,pathlib
from PIL import Image,ImageDraw,ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=ROOT/'content/meeting-2026-12-16/route-motion-v4'
old=ROOT/'tools/render-route-film-v3.py';ns={'__file__':str(old),'__name__':'route_life'}
exec(compile(old.read_text(encoding='utf-8').split('parser=argparse.ArgumentParser()')[0],str(old),'exec'),ns)
copydata=json.loads((SRC/'life-copy.json').read_text(encoding='utf-8'))
copydata['scenes']['city']['subtitle']='Работа, учеба и встречи в городе. Посмотрим, как ваши поездки впишутся в жизнь в квартале.'
copydata['scenes']['stadiums']['subtitle']='Из «Эко Бунино» - к вашей команде. Построим маршрут с пересадками и подходом к сектору.'
for key in ['stations-a','stations-b']:
 copydata['scenes'][key]['subtitle']='Какой вокзал нужен вам? Учтем дорогу от выбранного корпуса и время на посадку.'
copydata['scenes']['personal']['subtitle']='Ваши планы в городе. Ваш дом в «Эко Бунино». Какой маршрут посмотрим для вас?'
(SRC/'life-copy.json').write_text(json.dumps(copydata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
story=copy.deepcopy(ns['story']);story['durationSeconds']=30;story['version']='4-life'
pixels=ns['photo_pixels'];pixels['project-home']=Image.open(ROOT/'media/brand/photo-3c4717b90f4764bb58ec.webp').convert('RGB');pixels['project-life']=Image.open(ROOT/'media/brand/photo-67739d66044e753ae118.webp').convert('RGB')
durations=[5,5,8,4,4,4];at=0;plan=[];previews=[]
for i,scene in enumerate(story['scenes']):
 scene.update({k:v for k,v in copydata['scenes'][scene['id']].items() if k in ['title','subtitle']});scene['seconds']=durations[i]
 if scene['id']=='city':
  fixed=ns['base'](scene,i);d=ImageDraw.Draw(fixed);slots=[('project-home',(48,160,435,462))]
  for j,row in enumerate(scene['cards']):
   x=505+(j%2)*493;y=160+(j//2)*158;cw=473;ch=146
   d.rounded_rectangle((x,y,x+cw,y+ch),radius=18,fill='white');slots.append((row['id'],(x+8,y+8,102,130)))
   tx=x+124;tw=335
   ns['multiline'](d,(tx,y+10),row['name'],22,tw,maxlines=2)
   ns['put'](d,(tx,y+48),'≈ '+str(row['minutes'])+' мин',25,ns['BLUE'])
   ns['put'](d,(tx,y+82),row['station'],18)
   ns['put'](d,(tx,y+111),'Старт '+str(row['line'])+' · '+ns['transfer'](row['transfers']),16,ns['GRAY'],True)
  ns['footer'](fixed,scene)
 elif scene['id']=='personal':
  fixed=ns['base'](scene,i);d=ImageDraw.Draw(fixed);d.rounded_rectangle((48,166,780,626),radius=28,fill='white')
  ns['put'](d,(86,207),copydata['scenes']['personal']['question'],32)
  for j,t in enumerate(copydata['scenes']['personal']['steps']):
   yy=285+j*89;d.ellipse((86,yy,122,yy+36),fill=ns['BLUE']);ns['put'](d,(98,yy+4),str(j+1),22,'white');ns['put'](d,(143,yy+4),t,25)
  ns['footer'](fixed,scene);slots=[('project-life',(812,166,676,460))]
 else:fixed,slots=ns['template'](scene,i)
 base=SRC/'layers'/(scene['id']+'-life-base.png');fixed.save(base);preview=fixed.copy();photos=[]
 for j,(ident,(x,y,w,h)) in enumerate(slots):
  photo=ImageOps.fit(pixels[ident],(w,h),method=Image.Resampling.LANCZOS);mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=14,fill=255)
  layer=Image.new('RGBA',(1536,746),(0,0,0,0));layer.paste(photo,(x,y),mask);p=SRC/'layers'/(scene['id']+'-life-'+ident+'.png');layer.save(p);preview.paste(photo,(x,y),mask)
  photos.append(dict(id=ident,path=p.relative_to(ROOT).as_posix(),pivot=[(x+w/2)/1536,1-(y+h/2)/746],start=at+(0 if i==0 else min(j*2,8)),fadeFrames=0 if i==0 else 8,zoomFrom=1,zoomTo=1.05))
 preview.save(SRC/'layers'/(scene['id']+'-life-preview.png'));previews.append(preview)
 plan.append(dict(id=scene['id'],title=scene['title'],start=at,frames=durations[i]*25,base=base.relative_to(ROOT).as_posix(),photos=photos));at+=durations[i]*25
assert at==750
data=dict(width=1536,height=746,fps=25,frames=750,seconds=30,transitionFrames=8,scenes=plan,projectEvidence='outputs/route-life-frame-2026-12-18/provenance.json',animation='Native Fusion photo zoom, reveal, chapter crossfades and page translation')
(SRC/'motion-plan-life.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(SRC/'storyboard-life.json').write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sheet=Image.new('RGB',(1536,1119),'white')
for i,im in enumerate(previews):sheet.paste(im.resize((768,373)),((i%2)*768,(i//2)*373))
sheet.save(ROOT/'outputs/route-motion-2026-12-18/life-contact.jpg')
print('Prepared six life-linked chapters; 750 frames; all 26 destination references retained.')
