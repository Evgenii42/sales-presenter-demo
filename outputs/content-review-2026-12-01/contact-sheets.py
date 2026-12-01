from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=Path(__file__).resolve().parents[2];LAB=Path(__file__).parent
photos=json.loads((ROOT/'content/brand-2026-12-01/manifest.json').read_text(encoding='utf8'))['photographs'];copy=json.loads((ROOT/'content/brand-2026-12-01/copy.json').read_text(encoding='utf8'))
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
used={}
for scene,item in copy['scenes'].items():used.setdefault(item.get('photo'),[]).append(scene)
for start in range(0,len(photos),22):
 sheet=Image.new('RGB',(1400,7*166),'#eef2f8');draw=ImageDraw.Draw(sheet)
 for index,item in enumerate(photos[start:start+22]):
  x=(index%4)*350;y=(index//4)*166;source=item['sources'][0];image=Image.open(ROOT/item['path']);thumb=ImageOps.contain(image,(340,118));sheet.paste(thumb,(x+(340-thumb.width)//2,y))
  identifier='brand-'+item['sourceSha256'][:20];label=f"{start+index}: {identifier[-7:]} {' '.join(used.get(identifier,[]))}"
  draw.text((x+5,y+120),label,font=font,fill='#162a40');draw.text((x+5,y+141),source['description'][:38],font=font,fill='#162a40')
 file=LAB/f'photos-{start//22+1}.jpg';sheet.crop((0,0,1400,6*166)).save(file,quality=88)
 print(file)
