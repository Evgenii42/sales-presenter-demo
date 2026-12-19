"""Prepare four reviewed immutable movie records, no broad copy migration."""
import copy,datetime,hashlib,importlib.util,json,pathlib,shutil,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/first-seven-sales-review-2026-12-19';SRC=ROOT/'content/meeting-2026-12-19/sales-story-review';NATIVE=ROOT.parent/'Самолет/outputs/ArchitectureStage7';PKG=SRC/'architecture-native'
s=importlib.util.spec_from_file_location('pub',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
refs=m.read(OUT/'refs-before.json');fresh=m.refs()
assert all(fresh[r]==refs[r]for r in ['refs/heads/main',m.AUTHOR]),'Reconcile fresh publications before preparing'
assert not(OUT/'candidate.json').exists(),'Inspect prepared increment instead of rerunning'
delivery=m.read(NATIVE/'DELIVERY.json');assert len(delivery['files'])==3
# Retain editable sources, registered sprites, fonts and native maps, without caches.
for name in ['design.py','design.json','native.py','render.py','preview.py','qa.py','sequencer-export.json','README.md','DELIVERY.json','gemma-review.txt','gemma-visual.txt']:
 assert(NATIVE/name).exists(),name
 target=PKG/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(NATIVE/name,target)
for name in ['art','refs','fonts','qa','Unreal/Config','Unreal/Content/Film','Unreal/Content/Art']:
 shutil.copytree(NATIVE/name,PKG/name,dirs_exist_ok=True)
shutil.copy2(NATIVE/'Unreal/Samolet.uproject',PKG/'Unreal/Samolet.uproject')
rows=[];family=m.read(SRC/'family-30-edl.json');family.update(title='6. Семейный вечер: полный рассказ короче',description='36 → 30 секунд. Все шесть сцен, фото, подписи и стрелки исходного монтажа сохранены.',before=family['oldPath'],beforeSeconds=36,chapters=[[0,'Вместе во дворе'],[5,'Детские открытия'],[12,'Игра с мячом'],[17,'Аллея'],[22,'Зоополис'],[26,'Вечерний путь']],limitations='Меняется время удержания кадров. Это еще не последовательное проявление каждой стрелки. Исходный 36-секундный фильм сохранен.')
rows.append(family)
defs={
 'character':('B07','Узнать свой дом','content/meeting-2026-12-19/architecture-films/architecture-character-draft.webm',24,'Реальный фасад, ритм окон, вечер и детали, которые узнаешь каждый день.'),
 'warmth':('B07C','Что скрывается за фасадом','content/meeting-2026-12-19/architecture-films/architecture-inside-draft.webm',24,'Бытовой вечер связан с объяснением каркаса, стены, утепления и примыканий.'),
 'sound':('S71.1','У каждого свой вечер','media/brand/photo-6e87723fb9d8b7cc5f40.webp',None,'Рабочий разговор и отдых: воздушный, ударный и обходной пути звука.')}
for film in delivery['files']:
 name=film['name'];scene,title,old,seconds,desc=defs[name];data=(NATIVE/(name+'.webm')).read_bytes();sha=hashlib.sha256(data).hexdigest();assert sha==film['sha256']and 0<len(data)<20*1024*1024
 path='media/editor/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'architecture-sequencer-sales:'+sha))+'.webm'
 target=ROOT/path
 if target.exists():assert target.read_bytes()==data
 else:target.write_bytes(data)
 rows.append(dict(id=name,scene=scene,title='7. '+title,path=path,seconds=film['durationSeconds'],frames=film['frames'],bytes=len(data),sha256=sha,chapters=[[int(c['seconds']),c['title'].replace('ё','е').replace('Ё','Е').replace('—','-')]for c in film['chapters']],before=old,beforeSeconds=seconds,beforeKind='image'if seconds is None else'video',beforeName='До анимации'if seconds is None else'Ранний черновик',description=desc,limitations='Объяснительная анимация. Схемы не являются разрезом конкретного корпуса и не доказывают гарантированную тишину или экономию.',native=(PKG/'Unreal/Samolet.uproject').relative_to(ROOT).as_posix(),nativeSequence=film['nativeSequence']))
before=m.read(OUT/'before.json');doc=copy.deepcopy(before);changed=[]
cue={
 'B07':'Мы посмотрели, как можно проводить время у дома. Теперь приблизимся к самому дому: рассмотрим ритм окон, оттенки и детали фасада. Затем перейдем к тому, что скрывается внутри.',
 'B07C':'Уютный вечер начинается с понятных вещей: стены, окна и того, как они соединены. На условной схеме разберем роли каркаса, заполнения и утепления. Состав и характеристики проверим по выбранному корпусу.',
 'S71.1':'Кто-то заканчивает рабочий разговор, а кто-то уже отдыхает. Посмотрим, как звук передается через стены, перекрытия и их соединения. Затем сравним расположение спальни и конструкцию в выбранной квартире.'}
for item in rows:
 sid=item['scene'];keys=[k for k in doc['scenes']if k.startswith('[')and m.sid(k)==sid]
 if sid!='S61.1':
  assert not keys,'Do not replace a new manual architecture record'
  photo='media/brand/photo-'+('6e87723fb9d8b7cc5f40'if sid=='S71.1'else'2fb0e3924b0fdd9e0a9c')+'.webp'
  key=json.dumps(['eko-bunino',sid,'brand','',0,photo],ensure_ascii=False,separators=(',',':'));doc['scenes'][key]={'fields':{},'images':{},'objects':[],'captions':[]};keys=[key]
 assert len(keys)==1
 for key in keys:
  rec=doc['scenes'][key];f=rec.setdefault('fields',{});f.update({'route-review':'v1','video-autostart-delay-ms':'2000','media-chapters-hero':'\n'.join(f'{t//60:02}:{t%60:02} {text}'for t,text in item['chapters'])})
  if sid!='S61.1':
   f.update({'intro':'','context':'','manager-cue':cue[sid],'manager-cue-action':'Свяжите увиденное с выбранным корпусом или планировкой. Не повторяйте весь текст титров; при вопросе используйте главу и остановите кадр.','manager-cue-action-display':'collapsed','manager-cue-proof':'Реальные фасады из переданного набора. Анимация бытовых ситуаций и условные схемы, не отзывы жителей. Нет подтвержденных измерений тишины и экономии для всех корпусов. Состав конструкций, примыкания и параметры нужно сверять по выбранному корпусу. Источники и ограничения: content/meeting-2026-12-19/ARCHITECTURE_CLAIM_LEDGER.md.'})
  rec['images'].setdefault('hero',{}).update(src=item['path'],kind='video',fit='contain',muted=True,loop=False,autoplay=False);changed.append(key)
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
m.write(SRC/'media.json',rows);m.write(OUT/'candidate.json',doc);m.write(OUT/'plan.json',dict(changedKeys=changed,media=rows,revision=doc['revision'],refsBefore=refs,scope=['S61.1','B07','B07C','S71.1']))
for path in [ROOT/m.PATH,ROOT/m.PREFIX/m.PATH]:m.write(path,doc)
for item in rows:
 target=ROOT/m.PREFIX/item['path'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/item['path'],target)
print(json.dumps({'records':len(changed),'media':len(rows),'revision':doc['revision']}))
