"""Read an inert JSON assignment and raster assets; never execute archive scripts."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,uuid,zipfile
from PIL import Image,ImageOps
p=argparse.ArgumentParser();p.add_argument('archive');args=p.parse_args();root=pathlib.Path(__file__).resolve().parents[1];out=root/'outputs/nikita-import-2026-12-11';prepared=out/'prepared';prepared.mkdir(parents=True,exist_ok=True)
def write(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
head=subprocess.check_output(['git','rev-parse','origin/codex/edit/nikitas'],cwd=root,text=True).strip();before=json.loads(subprocess.check_output(['git','show',head+':workspaces/nikitas/presentation-edits.json'],cwd=root).decode())
with zipfile.ZipFile(args.archive) as z:
 raw=z.read('data.js').decode('utf-8-sig');prefix='window.PROTO_DATA = ';assert raw.startswith(prefix)
 data,end=json.JSONDecoder().raw_decode(raw[len(prefix):]);assert raw[len(prefix)+end:].strip()==';'
 assert len(data['screens'])==26 and len(data['branches'])==24
 assets={};manifest=[]
 for info in z.infolist():
  if not info.filename.startswith('assets/') or not info.filename.lower().endswith(('.jpg','.jpeg','.png','.webp')):continue
  assert not info.is_dir() and info.file_size<15_000_000
  source=z.read(info);image=ImageOps.exif_transpose(Image.open(io.BytesIO(source))).convert('RGB');image.thumbnail((1600,1200))
  for quality in [86,76,66,54,42]:
   buf=io.BytesIO();image.save(buf,format='WEBP',quality=quality,method=6)
   if len(buf.getvalue())<=180000:break
  while len(buf.getvalue())>180000:
   image.thumbnail((int(image.width*.85),int(image.height*.85)));buf=io.BytesIO();image.save(buf,format='WEBP',quality=72,method=6)
  assert len(buf.getvalue())<=180000
  ident=str(uuid.uuid5(uuid.NAMESPACE_URL,'nikita-prototype-2026-12-11:'+info.filename+':'+hashlib.sha256(source).hexdigest()));path='media/editor/'+ident+'.webp';target=prepared/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(buf.getvalue())
  key=pathlib.PurePosixPath(info.filename).stem;assert key not in assets;assets[key]=path
  manifest.append({'source':info.filename,'sourceSha256':hashlib.sha256(source).hexdigest(),'path':path,'bytes':len(buf.getvalue()),'dimensions':list(image.size)})
 summaries={b['code']:'C-'+str(uuid.uuid5(uuid.NAMESPACE_URL,'nikita-summary-2026-12-11:'+b['code'])) for b in data['branches']}
 definitions={}
 for b in data['branches']:
  definitions['$slide:'+summaries[b['code']]]={'fields':{'title':b['title'],'stage':str(b['stage']),'after':b['gate'],'detached':'yes','needsMode':'none','import-source':b['code']},'objects':[],'images':{'hero':{'src':assets[b['image']],'fit':'cover'}}}
 questions={}
 for s in data['screens']:
  if not s['questions']:continue
  assert len(s['questions'])==1
  question=s['questions'][0];options=[o for o in question['options'] if o['label'].lower() not in ['пока не уточнили','пока неизвестно']]
  # Every supplied branch must remain reachable even when absent from the source question.
  present={o.get('branch') for o in options}
  options += [{'label':b['title'],'branch':b['code'],'need':None} for b in data['branches'] if b['gate']==s['code'] and b['code'] not in present]
  f={'needsMode':'question','question':question['q']}
  for i,o in enumerate(options,1):
   f['choice-'+str(i)]=o['label']
   if o.get('branch'):f['next-'+str(i)]=summaries[o['branch']]
   if o.get('need'):f['import-need-'+str(i)]=o['need']
   if s['code']=='U05':f['transport-'+str(i)]='auto' if o.get('branch')=='T02' else 'pd' if o['label']=='Пешком' else 'mt'
  definitions['$screen:'+s['code']]={'fields':f,'objects':[],'images':{}}
  questions[s['code']]=options
 source={'archiveSha256':hashlib.sha256(pathlib.Path(args.archive).read_bytes()).hexdigest(),'authorHead':head,'assets':manifest,'summaries':summaries,'questions':questions,'data':data}
 write(prepared/'source.json',source);write(prepared/'before.json',before)
 for key,value in definitions.items():before['scenes'][key]=value
 write(prepared/'definitions.json',before)
 print(json.dumps({'screens':26,'branchSummaries':24,'assets':len(manifest),'questions':len(questions),'head':head}))
