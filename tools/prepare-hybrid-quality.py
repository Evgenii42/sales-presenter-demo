"""Recover useful existing scenes/contour stories with current captions; no authored changes."""
import copy,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
A='73bd23b6c95201c2ca4e20e425042171cfbb935f'
S='content/pilot-2026-12-24/evgenii-panel-review/stories/'
O=R/'content/review-2026-12-25/hybrid-quality'
FF=Path('C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools')
assert not (O/'plans.json').exists(),'Immutable prepared package exists'
(O/'code').mkdir(parents=True,exist_ok=True);(O/'delivery').mkdir(exist_ok=True)
ledger=[]
def copyblob(src,dst):
    data=subprocess.check_output(['git','show',A+':'+src],cwd=R)
    p=O/dst;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    ledger.append({'ref':A,'source':src,'local':dst,'sha256':hashlib.sha256(data).hexdigest()})
for name in ['build.cjs','render.js']:copyblob(S+'code/'+name,'code/'+name)
def plan(name):return json.loads(subprocess.check_output(['git','show',A+':'+S+'delivery/'+name+'.json'],cwd=R))
plans=[plan(n) for n in ['e01-3-panel-r01','e04-1-panel-r02','s62-2-panel-r01','s62-3-panel-r01','s64-2-panel-r02','s65-2-panel-r01']]
for p in plans:
    p['id']=p['scene'].lower().replace('.','-')+'-hybrid-r01'
    p['reviewBasis']='Current full-frame captions + retained earlier scene or contour narrative'
child=O/'inputs/daycare-children-from-owner-movie.jpg';child.parent.mkdir(exist_ok=True)
old=R/'media/stage5/E01.3-sketch-r02-6e0f7dad8f2f.webm'
subprocess.run([str(FF/'ffmpeg.exe'),'-v','error','-n','-i',str(old),'-frames:v','1','-q:v','2',str(child)],check=True)
ledger.append({'ref':'a0730c1','source':'media/stage5/E01.3-sketch-r02-6e0f7dad8f2f.webm','timestamp':0,'local':'inputs/daycare-children-from-owner-movie.jpg','sha256':hashlib.sha256(child.read_bytes()).hexdigest()})
p=plans[0]
p['scenes']=[
 {'src':'inputs/daycare-children-from-owner-movie.jpg','title':'Играть и расти рядом с домом','frames':100,'art':[{'kind':'butterfly','x':.79,'y':.32,'scale':.72,'start':.5}]},
 {'src':'inputs/daycare.webp','title':'Три детских сада в квартале','frames':125,'art':[]},
 {'src':'inputs/photo-7437391e59a835b701f2.webp','title':'Для игр и прогулок каждый день','frames':125,'art':[{'kind':'ball','x':.68,'y':.82,'scale':.5,'start':.6}]}
]
# This exterior is a network-branch example, not the Cuprina pharmacy.
p=plans[1]
p['scenes']=[
 {'src':'inputs/gorzdrav-skandi-02.jpg','title':'«Горздрав»: пример филиала сети','frames':100,'art':[{'kind':'bag','x':.74,'y':.76,'scale':.55,'start':.8}]},
 {'src':'inputs/gorzdrav-skandi-01.jpg','mode':'source','title':'Забрать заказ · пример интерьера «Горздрав»','frames':175,'sourceArt':[{'kind':'steps','from':[.53,.94],'to':[.52,.66],'start':.4,'size':1.1},{'kind':'bag','start':4.3}]},
 {'src':'inputs/photo-186880ad16c9ba94884e.webp','title':'Аптека в квартале · Куприна, 34/2','frames':100,'art':[{'kind':'trail','x':.28,'y':.89,'scale':.7,'start':.6}]}
]
offset=0
for shot in plans[2]['scenes']:
    shot['art']=[{'kind':'scooter-story','offset':offset,'seconds':8.96}];offset+=shot['frames']/25
plans[3]['scenes'][0]['art']=[{'kind':'forest-story','seconds':sum(s['frames'] for s in plans[3]['scenes'])/25}]
offset=0
for shot in plans[4]['scenes']:
    shot['art']=[{'kind':'paw-story','offset':offset,'seconds':8.96}];offset+=shot['frames']/25
plans[5]['scenes'][0]['title']='Почитать на свежем воздухе'
plans[5]['scenes'][0]['art']=[{'kind':'book','x':.54,'y':.65,'scale':.55,'start':.6}]
plans[5]['scenes'][1]['title']='Посидеть рядом, поговорить по душам'
plans[5]['scenes'][1]['art']=[{'kind':'cup','x':.51,'y':.65,'scale':.48,'start':.6},{'kind':'cup','x':.58,'y':.66,'scale':.43,'start':1.1}]
sources={s['src'] for p in plans for s in p['scenes']}
for src in sorted(sources):
    if src!='inputs/daycare-children-from-owner-movie.jpg':copyblob(S+src,src)
for name in ['Regular.otf','Medium.otf']:copyblob(S+'inputs/fonts/'+name,'inputs/fonts/'+name)
for p in plans:
    p['frames']=sum(s['frames'] for s in p['scenes']);p['seconds']=p['frames']/25
    (O/'delivery'/(p['id']+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(O/'plans.json').write_text(json.dumps({'base':'3f41b33eae7f96bd92a2d527bd53df76532819cb','sourceAuthor':A,'movies':plans,'sources':ledger},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'movies':len(plans),'seconds':[p['seconds'] for p in plans],'sourceFiles':len(ledger)}))
