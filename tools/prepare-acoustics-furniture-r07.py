"""Immutable refinement after owner review: original intro, adult gait, example sizes."""
import json
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'content/pilot-2026-12-24/acoustics-furniture-r06'
NEW=ROOT/'content/pilot-2026-12-24/acoustics-furniture-r07'
NEW.mkdir(exist_ok=True)
(NEW/'code').mkdir(exist_ok=True)
def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for name in ['build.cjs','finish-render.js','acoustic-story.js']:
    dest=NEW/'code'/name
    if not dest.exists(): shutil.copyfile(OLD/'code'/name,dest)
ids=['acoustics-story-r06-web','01-finished-empty-r02','02-prefinish-empty-r02','03-without-finish-empty-r02']
newids=['acoustics-story-r07-web','01-finished-sized-r03','02-prefinish-sized-r03','03-without-finish-sized-r03']
for old,new in zip(ids,newids):
    p=json.loads((OLD/(old+'.json')).read_bytes());p['id']=new
    if old.startswith('acoustics'):
        p['scenes'][0]['title']='Личная жизнь остается личной'
        p['scenes'][0]['sub']='Начнем с того, как звук передается в доме'
        p['scenes'][0]['description']='Original laptop introduction on the supplied dining photograph; no floating seated actor'
        p['renderers'].append('code/refined-characters.js')
    else:
        p['renderers'].append('code/furniture-sizes.js')
        for s in p['scenes']:
            a=s['art']
            if a=='kitchen':
                width=2.4 if 'finished-' in old else 1.8
                s['placement']['width']=width
                s['size']={'width':width,'depth':.60,'height':.90,'module':.60,'fridgeWidth':.60,'fridgeDepth':.65,'fridgeHeight':2.0}
                s['dimensionLabel']=f'Столешница {round(width*100)} × 60 см · холодильник 60 см'
            elif a=='bed':
                s['size']={'frameWidth':1.70,'frameLength':2.10,'mattressWidth':1.60,'mattressLength':2.00,'sleepHeight':.55}
                s['dimensionLabel']='Спальное место 160 × 200 см · каркас 170 × 210 см'
                # Centre the wider frame on the same axis, keep the headboard at the same wall.
                s['placement']['x']-=.05
                if not s['placement'].get('side'):s['placement']['z']-=.10
                else:s['placement']['x']-=.05
                if 'prefinish-05' in s['src']:s['placement']['z']=3.95
            elif a=='sofa':
                s['size']={'width':2.24,'depth':.88,'height':.93}
                s['dimensionLabel']='Вариант дивана: 224 × 88 см'
            elif a=='dining':
                s['size']={'width':1.35,'depth':.85,'height':.795}
                s['dimensionLabel']='Вариант стола: 135 × 85 см'
            else:
                s['size']={'width':.60,'depth':.60,'height':.85}
                s['dimensionLabel']='Вариант стиральной машины: 60 × 60 × 85 см'
    write(NEW/(new+'.json'),p)
print('Prepared four r07 plans; source photographs and timing preserved')
