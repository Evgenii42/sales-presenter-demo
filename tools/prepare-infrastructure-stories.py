"""Four distinct sport/shopping stories; static editable sources for native montage."""
import copy,hashlib,json,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1];DEST=ROOT/'content/meeting-2026-12-16/infrastructure-stories';DEST.mkdir(exist_ok=True)
doc=json.loads((ROOT/'presentation-edits.json').read_text(encoding='utf-8'))
records={json.loads(k)[1]:v for k,v in doc['scenes'].items() if k.startswith('[') and json.loads(k)[2]=='brand'}
image=lambda id:records[id]['images']['hero']['src']
forest='media/brand/photo-36380eb4e973ec004fe9.webp';people='media/brand/photo-67739d66044e753ae118.webp';boulevard='media/brand/photo-186880ad16c9ba94884e.webp';play='media/brand/photo-7885bcf6ad1bbe8b6f0d.webp'
sources={'knowledge':'content/brand-2026-12-01/sources/knowledge-base.md:363-393','brand-context':'content/brand-2026-12-01/public.json: S62.1, S63.1, S65.1','xfit':'https://www.xfit.ru/club/moskva/xfit-point-eko-bunino/','arena':'https://micarena.ru/about/','skating':'https://matterhornfs.ru/mass-skating/','shopping':'https://stockmann.ru/shops/moskva/mega-tyeplyy-stan/'}
def scene(id,seconds,title,fact,paths,tag='',evidence='knowledge'):
 return dict(id=id,seconds=seconds,frames=seconds*25,caption=title,projectLink=fact,photos=paths,tag=tag,evidence=sources[evidence])
films=[
 dict(id='sport-walks',targetScene='E02.1',title='Прогулка, которая начинается у дома',need='Прогулки, пробежки и спокойный отдых',scenes=[
 scene('forest',5,'Закончить работу - выйти навстречу лесу','Лес у границы Эко Бунино', [forest]),
 scene('courtyard',4,'Прогулки в своем темпе','Дворы и прогулочные пространства квартала',['media/brand/photo-c560fa0d8451f8f213c7.webp'],evidence='brand-context'),
 scene('together',5,'Время на прогулку и разговор','Места для отдыха во дворах Эко Бунино',[people]),
 scene('choose',4,'Где вам хотелось бы начинать прогулку?','Сравним расположение корпусов под вашу привычку',[forest,people,'media/brand/photo-39a172dcfdb8f624d9ac.webp'])]),
 dict(id='sport-training',targetScene='E02.3',title='Тренировка и встречи после работы',need='Фитнес и активный досуг',scenes=[
 scene('training',5,'Тренировка - часть вашего обычного вечера','XFIT Point Эко Бунино: проспект Куприна, 38к1',[boulevard,image('E02.3')],'Справа - пример занятия','xfit'),
 scene('courtyard-sport',5,'Сделать короткую тренировку во дворе','Спортивные площадки Эко Бунино',['media/brand/photo-af02854b67ebb783991f.webp'],evidence='brand-context'),
 scene('skating',5,'В выходной - на коньки с друзьями','На Самолет Арене есть массовое катание и прокат коньков',[image('E02.4')],evidence='skating'),
 scene('choose',5,'Какой вечер вы выбираете?','Учтем любимые занятия при выборе корпуса',[image('E02.3'),image('E02.4'),people])]),
 dict(id='shops-daily',targetScene='E03.1',title='Кофе и покупки между делами',need='Повседневные дела рядом с домом',scenes=[
 scene('coffee',5,'Кофе перед первым созвоном','Кафе и пекарни - на первых этажах Эко Бунино',[image('E03.4'),image('E03.1')],'Слева - первые этажи; справа - сценарий утра'),
 scene('groceries',4,'Купить нужное - между своими делами','Супермаркеты на первых этажах Эко Бунино',[image('E02.6')],'Иллюстрация покупок'),
 scene('pause',5,'На обеде - выйти из-за экрана','Бульвар квартала для короткой прогулки',[boulevard]),
 scene('choose',4,'Какая квартира подойдет вашему обычному дню?','Сравним корпуса с учетом важных для вас сервисов',[image('E03.1'),image('E03.4'),boulevard])]),
 dict(id='shops-weekend',targetScene='E03.2',title='Покупки в своем ритме',need='Шопинг, заказы и встречи',scenes=[
 scene('morning',4,'Выходной, в котором есть ваши планы','Начинаем день в Эко Бунино',[people]),
 scene('shopping',5,'Шопинг в своем ритме','МЕГА Теплый Стан: магазины одежды и товаров для дома',[image('E03.2')],'Иллюстрация шопинга','shopping'),
 scene('pickup',5,'А небольшой заказ - забрать по пути домой','Пункты выдачи уже работают на первых этажах',[image('E03.4')]),
 scene('home',4,'Какой маршрут подходит именно вам?','Сравним путь от разных корпусов до выбранных магазинов',[people,image('E03.4'),forest])])]
font=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Medium.otf';f=ImageFont.truetype(str(font),36);small=ImageFont.truetype(str(font),24);label=ImageFont.truetype(str(font),21)
for film in films:
 folder=DEST/film['id'];folder.mkdir(exist_ok=True);film['durationSeconds']=sum(s['seconds'] for s in film['scenes']);film['frames']=film['durationSeconds']*25
 for s in film['scenes']:
  photo=Image.new('RGB',(1536,746),'#172e58');n=len(s['photos']);gap=12;w=(1536-gap*(n-1))//n
  for j,path in enumerate(s['photos']):photo.paste(ImageOps.fit(Image.open(ROOT/path).convert('RGB'),(w,746),Image.Resampling.LANCZOS),(j*(w+gap),0))
  layer=Image.new('RGBA',(1536,746));d=ImageDraw.Draw(layer)
  for y in range(510,746):d.line((0,y,1536,y),fill=(8,28,53,int(214*(y-510)/236)))
  assert d.textlength(s['caption'],font=f)<1425;s['projectLink']=s['projectLink'].replace('ё','е')
  assert d.textlength(s['projectLink'],font=small)<1425
  d.text((52,620),s['caption'],font=f,fill='white');d.text((52,682),s['projectLink'],font=small,fill='white')
  if s['tag']:
   tw=d.textlength(s['tag'],font=label);d.rounded_rectangle((28,26,tw+56,70),radius=12,fill=(8,28,53,210));d.text((42,36),s['tag'],font=label,fill='white')
  for key,im in [('preparedPhoto',photo),('captionLayer',layer),('preview',Image.alpha_composite(photo.convert('RGBA'),layer).convert('RGB'))]:
   path=folder/(s['id']+'-'+key+'.png');im.save(path);s[key]=path.relative_to(ROOT).as_posix()
  s['sourceHashes']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in s['photos']}
  s['identityBoundary']='Project sources and author-selected life illustrations are distinguished; no unknown mall or gym interior is attributed to the named provider.'
data={'status':'prepared_not_rendered','width':1536,'height':746,'fps':25,'scope':'stage five only; two distinct stories per direction','sources':sources,'films':films}
(DEST/'sport-shopping-plan.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sheet=Image.new('RGB',(1536,4*220),'white');d=ImageDraw.Draw(sheet)
for col,film in enumerate(films):
 for row,s in enumerate(film['scenes']):
  x=col*384;y=row*220;im=Image.open(ROOT/s['preview']);im.thumbnail((384,187));sheet.paste(im,(x,y));d.text((x+5,y+195),film['id']+' '+str(s['seconds'])+'s',fill='black')
sheet.save(ROOT/'outputs/infrastructure-films-2026-12-18/four-story-contact.jpg')
print('Prepared four distinct stories:',[(f['id'],f['durationSeconds']) for f in films])
