"""Prepare author-only source plans from assets already present in Git."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'content/pilot-2026-12-24/acoustics-furniture-r06'


def save(name, value):
    (OUT / (name + '.json')).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    a = '../evgenii-panel-review/acoustics/inputs/'
    f = '../finish-empty/inputs/'
    old = json.loads((ROOT / 'content/pilot-2026-12-24/evgenii-panel-review/acoustics/acoustics-r05.json').read_text(encoding='utf-8'))
    p = copy.deepcopy(old)
    p.update(id='acoustics-story-r06', width=1600, height=778, fonts=a.rstrip('/'), renderers=['../evgenii-panel-review/acoustics/sketch-r04/assets/render.js', '../evgenii-panel-review/acoustics/sketch-r04/assets/technical.js', 'code/acoustic-story.js'])
    sources=[a+'dining.webp',a+'living.webp',f+'raw-03.jpg',f+'raw-01.jpg',f+'prefinish-05.jpg',f+'clean-living.jpg',f+'raw-01.jpg',f+'prefinish-01.jpg',a+'quiet.webp']
    seconds=[5,4,5,3,3,4,3,4,5]
    start=0
    for i,(s,src,sec) in enumerate(zip(p['scenes'],sources,seconds)):
        s.update(src=src,original=(OUT/src).resolve().relative_to(ROOT).as_posix(),description=s['motif']+' / '+Path(src).name,frames=sec*25,startFrame=start,endFrame=start+sec*25,animationSpeed=(1 if i in [0,8] else 1.4))
        start+=sec*25
        if i in [3,6]:s['crop']=[.44,.38,.55,.60] if i==3 else [.02,.46,.78,.54]
        if i==7:s['crop']=[.08,.61,.84,.39]
    p['scenes'][0].update(title='Вечер дома',sub='В одной комнате звонок, в другой уже отдыхают')
    p.update(seconds=start/25,frames=start)
    save(p['id'],p)
    web=copy.deepcopy(p)
    web.update(id='acoustics-story-r06-web',width=1280,height=622,crf=34)
    save(web['id'],web)

    calibrations=[
        dict(camera=dict(cx=.50,cy=.48,focal=.68,eye=1.6),placement=dict(x=-1.42,z=6.28,width=2.47)),
        dict(camera=dict(cx=.70,cy=.48,focal=.70,eye=1.6),placement=dict(x=-1.82,z=5.0)),
        dict(camera=dict(cx=.53,cy=.49,focal=.70,eye=1.6),placement=dict(x=-.15,z=4.65)),
        dict(camera=dict(cx=.50,cy=.48,focal=.66,eye=1.6),placement=dict(x=-.90,z=5.60,width=2.0)),
        dict(camera=dict(cx=.49,cy=.46,focal=.66,eye=1.6),placement=dict(x=-.70,z=3.80,nightstand=True)),
        dict(camera=dict(cx=.54,cy=.49,focal=.72,eye=1.6,viewport=[.5,0,.5,1]),placement=dict(x=0,z=2.45)),
        dict(camera=dict(cx=.51,cy=.45,focal=.70,eye=1.6),placement=dict(x=-.80,z=4.35)),
        dict(camera=dict(cx=.20,cy=.40,focal=.65,eye=1.6),placement=dict(x=1.40,z=3.45,side=True)),
    ]
    n=0
    for name in ['01-finished-empty-r01','02-prefinish-empty-r01','03-without-finish-empty-r01']:
        source=ROOT/'content/pilot-2026-12-24/finish-empty/delivery'/(name+'.json')
        d=json.loads(source.read_text(encoding='utf-8'))
        d.update(id=name.replace('r01','r02'),width=1920,height=1080,fonts='../finish-empty/inputs/fonts',renderers=['code/finish-render.js'])
        for s in d['scenes']:
            s['original']='content/pilot-2026-12-24/finish-empty/'+s['src']
            s['src']='../finish-empty/'+s['src']
            for key in ['floor','rise','sideBed','nightstand','kitchenX']:s.pop(key,None)
            s.update(calibrations[n]);n+=1
        d['frames']=sum(s['frames'] for s in d['scenes']);d['seconds']=d['frames']/25
        save(d['id'],d)
    print('Prepared 36s acoustic story and eight calibrated furnishing shots')


if __name__ == '__main__':
    main()
