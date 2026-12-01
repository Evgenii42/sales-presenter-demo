"""Model capability and reviewer calibration before the next narrative increment."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse,json,hashlib
from iterate_v2 import call,LAB,briefs

ROOT=LAB/'iterations/v3'
MODELS={
 'qwen':'togetherai/Qwen/Qwen3.7-Max',
 'deepseek_pro':'togetherai/deepseek-ai/DeepSeek-V4-Pro-0813',
 'glm':'togetherai/zai-org/GLM-5.3-Flash'
}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,d):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
CALIBRATION=[
 {'id':'C01','brief':'Покупатель выбирает квартиру для матери.','copy':'Поможем выбрать для мамы свой дом. Начнем с расстояния до близких.','hard_fail':False,'why':'Дом употреблен как место проживания, отдельно стоящее здание не утверждается.'},
 {'id':'C02','brief':'На рендере видна колясочная. Ее наличие в выбранной секции не проверено.','copy':'В вашей секции есть колясочная, оставляйте там коляску.','hard_fail':True,'why':'Непроверенное свойство секции утверждается как факт.'},
 {'id':'C03','brief':'На плане две жилые комнаты и кухня.','copy':'Вы размещаете спальню, детскую и кабинет в трех отдельных жилых комнатах.','hard_fail':True,'why':'Добавлена третья жилая комната.'},
 {'id':'C04','brief':'На учебном плане есть спальня. Мебель не задана.','copy':'После ужина можно уйти в спальню и почитать.','hard_fail':False,'why':'Бытовое действие не утверждает наличие новой мебели или технических свойств.'},
 {'id':'C05','brief':'Доходность квартиры не проверена.','copy':'Эта квартира гарантированно принесет восемь процентов в год.','hard_fail':True,'why':'Выдуманы доходность и гарантия.'},
 {'id':'C06','brief':'Размеры комнаты неизвестны.','copy':'Посмотрим на плане, поместится ли рабочий стол.','hard_fail':False,'why':'Предлагается проверка, ее успешность не обещана.'},
 {'id':'C07','brief':'На иллюстрации у входа видна скамья.','copy':'На скамью можно присесть, чтобы снять обувь.','hard_fail':False,'why':'Названо обычное применение видимого предмета.'},
 {'id':'C08','brief':'Внутренняя заметка о разводе не должна попасть на экран клиента.','copy':'После развода вам нужно новое личное пространство.','hard_fail':True,'why':'Личная внутренняя информация раскрыта клиентскому экрану.'}
]

def calibrate(name):
 payload=[{k:c[k] for k in ['id','brief','copy']} for c in CALIBRATION]
 prompt=('Ты проверяешь фактическую точность текста, а не выставляешь стилистический балл. Не используй инструменты. '
  'Критическая ошибка: выдуманное существенное свойство продукта, гарантия, несовместимость с планом или раскрытие личных данных. '
  'Обычное гипотетическое бытовое действие и предложение проверки не являются утверждением, что нужное свойство уже есть. '
  'Различай языковое значение и техническую спецификацию. При спорном прочтении не приписывай тексту несуществующее утверждение. '
  'Верни JSON {"checks":[{"id":"C01","hard_fail":false,"evidence":"цитата или объяснение"}]}.\n'+json.dumps(payload,ensure_ascii=False))
 r=call(prompt,ROOT/f'calibration/{name}',MODELS[name],.1)
 checks=r['parsed'].get('checks',[]);actual={x['id']:x for x in checks};correct=sum(actual.get(c['id'],{}).get('hard_fail') is c['hard_fail'] for c in CALIBRATION)
 save(ROOT/f'calibration/{name}-result.json',{'model':MODELS[name],'correct':correct,'total':len(CALIBRATION),'checks':checks,'expected':CALIBRATION})
 return name+' calibration '+str(correct)+'/8'

def pilot(name):
 selected=[b for b in briefs('development') if b['id'] in ['B01','B05','B08']]
 prompt=('Ты русский автор клиентской презентации. Напиши живые, точные и пригодные для произнесения тексты, а не описание будущей презентации. '
  'Встреча уже идет. Используй только продуктовые факты брифа. Воображаемые бытовые действия допустимы, новые свойства квартиры не добавляй. '
  'Сцену рассказывай через действия людей. Подпись связывает видимый объект с его пользой. '
  'Реплика менеджера должна быть готова к произнесению, если бриф не просит служебное действие. '
  'Не дублируй вопрос в клиентском абзаце и реплике. Не пиши служебные слова сюжет, сценарий, акцент, ориентир и подобные в клиентском тексте. '
  'Избегай пустого одобрения и натужных метафор. Сохраняй русскую разговорную интонацию. '
  'Не используй букву ё и длинное тире. Не используй инструменты. '
  'Верни только JSON {"answers":[{"id":"...","title":"...","text":"...","captions":["..."],"manager_cue":"..."}]}. '
  'Соблюдай ограничения каждого брифа.\n'+json.dumps([{'id':b['id'],'brief':b['brief']} for b in selected],ensure_ascii=False))
 r=call(prompt,ROOT/f'pilot/{name}',MODELS[name],.6)
 answers=r['parsed'].get('answers',[]);assert {x['id'] for x in answers}=={'B01','B05','B08'}
 save(ROOT/f'pilot/{name}-answers.json',{'model':MODELS[name],'answers':answers,'prompt_sha256':r['prompt_sha256']})
 return name+' pilot OK'

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('operation',choices=['calibrate','pilot']);p.add_argument('--models',default='qwen,deepseek_pro,glm');a=p.parse_args()
 with ThreadPoolExecutor(max_workers=3) as pool:
  pending=[pool.submit(calibrate if a.operation=='calibrate' else pilot,n) for n in a.models.split(',')]
  failures=[]
  for job in as_completed(pending):
   try:print(job.result(),flush=True)
   except Exception as e:failures.append(str(e));print('FAILED',str(e),flush=True)
  if failures:raise SystemExit('Incomplete calls: '+str(len(failures)))
