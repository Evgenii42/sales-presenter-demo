"""Redraw only the BKL caption source with a 35px gap between station cards."""
import ast,json,math,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageChops
ROOT=pathlib.Path(__file__).resolve().parents[1]
OLD=ROOT/'content/meeting-2026-12-19/evgenii-routes/metro-paths-v2'
SRC=OLD.parent/'metro-label-spacing';OUT=ROOT/'outputs/metro-label-spacing-2026-12-19'
SRC.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
assert not (SRC/'bkl-caption.png').exists(),'Do not overwrite a prepared source'
W,H=1536,746;FONT=ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts'
NAVY='#172E58';BLUE='#007BFC';GRAY='#536580';MINT='#64BFA1'
for node in ast.parse((ROOT/'tools/prepare-evgenii-route-review.py').read_text(encoding='utf-8')).body:
 if isinstance(node,ast.FunctionDef)and node.name in ['font','text','badge','world','point']:exec(compile(ast.Module(body=[node],type_ignores=[]),'source-font-and-map-helpers','exec'))
for node in ast.parse((ROOT/'tools/prepare-metro-paths-v2.py').read_text(encoding='utf-8')).body:
 if isinstance(node,ast.ClassDef)and node.name=='HiresDraw' or isinstance(node,ast.FunctionDef)and node.name in ['canvas','label']:exec(compile(ast.Module(body=[node],type_ignores=[]),'source-caption-helpers','exec'))
base_font=font
def font(n,regular=False):return base_font(round(n*2),regular)
plan=json.loads((OLD/'motion-plan.json').read_bytes());path=next(p['points']for p in plan['paths']if p['id']=='to_bkl')
geo=json.loads((OLD.parent/'geography.json').read_bytes())['points']
cx,cy=world(55.705,37.61,12);view=(round(cx-W*2),round(cy-H*2),12)
im=canvas();d=HiresDraw(im)
d.rounded_rectangle((30,25,1506,91),radius=20,fill='white');text(d,(49,40),'После открытия Сосенок - еще один путь в город',34)
d.rounded_rectangle((30,120,565,315),radius=18,fill='white',outline='#D8E4F6',width=2)
for i,b in enumerate(['16','11']):badge(d,49+i*44,137,b,31)
text(d,(137,138),'К работе и учебе',25);text(d,(49,185),'≈ 17 мин до Новаторской',32);text(d,(49,234),'Пересадка на БКЛ',25,NAVY);text(d,(49,278),'От действующей Новомосковской',20,GRAY,True)
label(d,*path[-1],'Новаторская','Пересадка на БКЛ',(1000,350),'#168D9B')
label(d,*path[0],'Новомосковская','Работает сейчас · 1 и 16',(1000,465),BLUE)
future=[v/4 for v in point(geo['sosenki'],view,(0,0))];label(d,*future,'Сосенки','Строится',(280,560),'#C47E21')
im.save(SRC/'bkl-caption.png')
old=Image.open(OLD/'bkl-quality-caption.png').convert('RGBA')
# The layer is unchanged outside the moved card and its leader.
diff=ImageChops.difference(old,im);bbox=diff.getbbox();assert bbox and bbox[0]>=int(path[-1][0]*2)-20 and bbox[1]>=690 and bbox[2]<=2900 and bbox[3]<=965,bbox
report={'onlyChangedLayer':'BKLCaption','oldBox':[1000,400,1370,480],'newBox':[1000,350,1370,430],'originBox':[1000,465,1370,545],'verticalGap':35,'differenceBounds2x':bbox,'otherSourceLayers':'unchanged','seconds':22,'frames':550}
(OUT/'geometry-checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(report)
