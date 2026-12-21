"""One-shot architecture defaults migration. Authored workspace documents stay untouched."""
import copy,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/architecture-linear-2026-12-19'
PATH=ROOT/'content/brand-2026-12-01/copy.json'
OUT.mkdir(exist_ok=True)
assert not (OUT/'source-before.json').exists(),'Do not rerun over later source edits'
before=json.loads(PATH.read_bytes());d=copy.deepcopy(before)
order=['B07','B07C','S76.2','S73.1','S74.1','S71.1','S72.1','S75.1','U08']
d['scenes']['B07C']={
 'stage':'07','sourcePage':'База знаний / технология строительства',
 'sourceCells':[],
 'title':'Что скрывается за фасадом',
 'photo':before['scenes']['B07']['photo'],
 'context':'У дома есть несущая конструкция, наружные стены и фасадная отделка. Вместе они формируют пространство, в котором вы будете жить. Разберем устройство вашего корпуса и свяжем его с планировкой, ремонтом и повседневным комфортом.',
 'captions':['Конструкция дома','Наружные стены','Отделка фасада'],
 'action':'На фото покажите только видимый фасад. Устройство скрытых слоев объясняйте по документации выбранного корпуса. Не называйте облицовку несущей стеной и не обещайте свободную перепланировку.',
 'proof':'Источник: content/brand-2026-12-01/sources/knowledge-base.md, разделы о кирпично-монолитных домах и таблица характеристик: каркасно-монолитная технология, ячеистобетонные наружные стены с утеплением, навесная фасадная система. Общий текст БЗ и таблица различаются по деталям. Состав, применимость и актуальную редакцию подтвердить для выбранного корпуса. Фотография показывает внешний облик, а не скрытые слои. Преимущества по шуму, теплу, сроку службы и платежам без сравнимых данных не заявляются.',
 'outcome':'Покупатель различает конструкцию, стены и облицовку и знает, какие решения проверить по своему корпусу.',
 'presentation':'narrative'}
old=d['experiences']['7'];old['choices']=[]
old['legacyBranches']=list(dict.fromkeys(old['legacyBranches']+['S71','S72','S73','S74','S75','S76']))
old['scenes']=list(dict.fromkeys(order+old['scenes']))
old['presentation']='linear'
old['linearOrder']=order
for seq in [d['main'],d['phaseScenes'][1]]:
 start=seq.index('B07');end=seq.index('U08');seq[start:end+1]=order
next(x for x in d['navigation'] if x['number']==7)['scenes']=order
# Source branches keep every old slide for editing/reference, but are no longer gates.
for text in [d['scenes']['B07C']['context'],d['scenes']['B07C']['action']]:assert 'ё' not in text
for p,data in [(OUT/'source-before.json',before),(PATH,d),(OUT/'linear-order.json',order)]:
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Architecture defaults: nine linear screens; all author records untouched')
