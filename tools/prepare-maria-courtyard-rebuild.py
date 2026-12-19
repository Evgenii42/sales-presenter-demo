"""Freeze an explicit coverage plan; never infer the actual photo from a record key."""
import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/maria-courtyard-film-rebuild-2026-12-19'
SRC=ROOT/'content/meeting-2026-12-19/maria-courtyard-rebuild';SRC.mkdir(exist_ok=True)
records=json.loads((OUT/'source-records.json').read_bytes())
def record(scene,answer=0):
 return next(x for x in records if x['id']==scene and json.loads(x['key'])[4]==answer)
def shot(scene,title,detail,seconds=6,answer=0,**extra):
 x=record(scene,answer);r=x['record'];k=json.loads(x['key']);return dict(id=scene.replace('.','-')+'-a'+str(answer),scene=scene,answer=answer,sourceKey=x['key'],photo=r.get('images',{}).get('hero',{}).get('src',k[-1]),title=title,detail=detail,seconds=seconds,**extra)
films=[
 dict(id='family',scene='S61.1',title='Семейный вечер: играть, гулять, быть рядом',cue='После ужина можно выйти на качели, дать ребенку полазать и пройти домой через парк. Посмотрите, как рядом с площадками расположены места для взрослых: можно оставаться рядом и отдыхать вместе.',shots=[
  shot('S61.1','Выйти всей семьей после обычного дня','Качели, пергола и места для короткой паузы'),
  shot('S61.2','Дать ребенку место для своих открытий','Канатная паутина, горка и дорожки для прогулки',8),
  shot('S61.3','Поменять экран на игру с мячом','Площадка и места, где можно перевести дух'),
  shot('S61.4','Пройти домой через зеленую аллею','Детские занятия и отдых взрослых вдоль одного пути'),
  shot('S61.5','Придумать приключение в «Зоополисе»','Горка-слон, тоннель и скамейки рядом'),
  shot('S61.6','Продумать и вечерний путь домой','Освещение вдоль дорожек: проверим путь от своего подъезда',4,keepCaptions=[1])]),
 dict(id='active',scene='S62.1',title='Движение в своем ритме',cue='Для силовой разминки есть турники, для спокойной практики - зеленое пространство, для игры с мячом - площадка. Можно менять занятие по настроению и не планировать отдельную поездку ради каждой короткой тренировки.',shots=[
  shot('B06','Начать с короткой силовой разминки','Турники, кольца и рукоход рядом с домами',8,answer=2),
  shot('S62.1','Выделить время для спокойной практики','Зеленое пространство для занятий на свежем воздухе',8),
  shot('S61.3','Собраться на игру с друзьями или семьей','Игровая площадка во дворе и места для паузы',8)]),
 dict(id='calm',scene='S63.1',title='Прогулка, разговор и время для себя',cue='Можно пройтись по аллее, присесть в тени перголы или устроиться на лежаке. А рядом с беседкой есть место для разговора и партии в шахматы. Выберите, какой такой короткий отдых хотелось бы сохранить в обычной неделе.',shots=[
  shot('B06','Выйти на прогулку без большого плана','Пергола с качелями, дорожки и скульптуры на аллее',8,answer=3),
  shot('S63.1','Сделать паузу с книгой или близким человеком','Лежаки, тень перголы и скамьи вдоль прогулочного пути',8),
  shot('S63.2','Остаться на разговор или партию в шахматы','Беседка с местами для общения во дворе',8)]),
 dict(id='pet',scene='S64.1',title='Прогулка с питомцем и привычные дела',cue='С питомцем можно чередовать прогулку и занятия. Еще один маршрут ведет в лес. А корм и лакомства можно заказать с получением в квартале: на Куприна, 34к2 указан пункт выдачи «Мокрый нос».',shots=[
  shot('S64.1','Чередовать прогулку и занятия с собакой','Сценарий занятий на оборудованной площадке',7,illustration=True),
  shot('S64.2','Менять знакомый круг на лесную прогулку','Спокойный шаг или совместная пробежка',7,illustration=True),
  shot('S64.3','Забрать корм по пути домой','Пункт выдачи «Мокрый нос» - Куприна, 34к2',7,illustration=True,factualCard=True,source='https://mokryinos.ru/shop/prospekt-kuprina-34k2')])]
coverage=[]
for film in films:
 at=0
 for s in film['shots']:
  s['start']=at;s['frames']=s['seconds']*25;at+=s['frames'];r=record(s['scene'],s['answer'])['record']
  s['sourceCaptionCount']=len(r.get('captions',[]));s['sourceArrowCount']=len(r.get('objects',[]));s['keepCaptions']=s.get('keepCaptions',list(range(s['sourceCaptionCount'])))
  coverage.append(dict(film=film['id'],shot=s['id'],photo=s['photo'],sourceKey=s['sourceKey'],sourceLabels=[c['text'] for i,c in enumerate(r.get('captions',[])) if i in s['keepCaptions']],arrows=s['sourceArrowCount'],exception='Replace unsupported veterinary/store proximity with verified pickup address' if s.get('factualCard') else 'Only visible lighting; no access or safety guarantee' if s['scene']=='S61.6' else None))
 film['frames']=at;film['seconds']=at/25
 film['cueAction']='\n'.join(f"{s['start']//25:02}-{(s['start']+s['frames'])//25:02} с: {s['title']}. {s['detail']}."for s in film['shots'])
 film['proof']={
  'family':'В кадрах квартала: качели под перголой, канатная паутина, горка, площадка для игры с мячом, аллея и игровой парк «Зоополис» с горкой-слоном и тоннелем. Скамьи расположены рядом с детскими занятиями. На просмотре пройдите от выбранного подъезда до подходящей площадки, проверьте доступ и вечернее освещение. Не обещайте отсутствие других посетителей или полную безопасность ребенка.',
  'active':'На снимках показаны разные занятия: кольца, турники и рукоход для силовой разминки, спокойная практика на зеленом пространстве и игра с мячом на площадке. Для конкретного корпуса проверьте путь и условия доступа. Дворовые занятия дополняют рассказ о фитнес-клубе и арене из блока инфраструктуры.',
  'calm':'На аллее показаны пергола с качелями, скульптуры животных, деревянные лежаки, скамьи и беседка со столом для шахмат. Это несколько вариантов короткого отдыха без отдельной поездки. На просмотре выберите удобное место и путь от подъезда; шум и доступность мест зависят от времени и соседних занятий.',
  'pet':'Кадры площадки, лесной прогулки и покупки показывают сценарий и обозначены как иллюстрации. Оснащение площадки и путь от выбранного подъезда нужно проверить на месте. Пункт выдачи «Мокрый нос», Куприна, 34к2: https://mokryinos.ru/shop/prospekt-kuprina-34k2. Ассортимент и режим уточняйте у оператора; ветеринарные услуги по этому адресу не обещаются.'
 }[film['id']]
plan=dict(width=1920,height=1080,fps=25,sourceHead=json.loads((OUT/'source-head.json').read_bytes()),films=films)
for path,data in [(SRC/'story-plan.json',plan),(OUT/'coverage.json',coverage)]:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print([(x['id'],x['seconds'],len(x['shots']))for x in films])
