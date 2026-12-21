"""One-frame author revision using the established guarded atomic publication."""
import importlib.util,json,pathlib,uuid,datetime,argparse
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/metro-paths-v2-2026-12-19'
spec=importlib.util.spec_from_file_location('route_publication',ROOT/'tools/publish-evgenii-route-review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.OUT=OUT;m.SCOPE={'T01.3'}
def prepare():
 m.guard();assert not (OUT/'candidate.json').exists(),'Do not repeat a prepared author change'
 before=m.read(OUT/'before.json');d=json.loads(json.dumps(before));media=m.read(OUT/'media.json');changed=[]
 for key,record in d['scenes'].items():
  if key.startswith('[')and m.sid(key)=='T01.3':
   record['images']['hero']['src']=media['path']
   record['fields']['manager-cue-proof']+=' Новая карта: зеленая линия тоньше, 11 действующих станций Троицкой линии отмечены точками. После отдаления последовательно показаны пересадки на БКЛ через Новаторскую и на МЦК через ЗИЛ, от действующей Новомосковской. Короткие ответвления показывают соседние направления сети, а не обязательную поездку по кольцу. Финальный вопрос переводит разговор к важному адресу клиента и проверке пути от конкретного корпуса. Без обещания минут от квартиры.'
   changed.append(key)
 assert len(changed)==1
 d['revision']=str(uuid.uuid4());d['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 m.write(OUT/'candidate.json',d);m.write(OUT/'plan.json',dict(scope=['T01.3'],changedKeys=changed,revision=d['revision'],media=[media],refsBefore=m.read(OUT/'refs-before.json')))
 for path in [ROOT/m.PATH,ROOT/m.PREFIX/m.PATH]:m.write(path,d)
 target=ROOT/m.PREFIX/media['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/media['path']).read_bytes())
 print(json.dumps({'revision':d['revision'],'changedRecords':1,'newVideos':1}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','verify','publish']);args=p.parse_args()
 if args.mode=='prepare':prepare()
 elif args.mode=='verify':m.verify()
 else:m.publish()
