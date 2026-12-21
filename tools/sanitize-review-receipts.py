"""Keep visible review output/usage in Git; archive private reasoning only on this PC."""
import hashlib,json,pathlib,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
archive=pathlib.Path(tempfile.gettempdir())/'samolet-local-review-receipts-2026-12-19';archive.mkdir(exist_ok=True)
for folder in ['architecture-linear-2026-12-19','architecture-films-2026-12-19','video-chapters-courtyard-summary-2026-12-19']:
 for path in (ROOT/'outputs'/folder).glob('*response.json'):
  raw=path.read_bytes();doc=json.loads(raw);removed=[]
  for item in doc.get('choices',[]):
   msg=item.get('message',{})
   for key in ['reasoning_content','reasoning','analysis']:
    if key in msg:msg.pop(key);removed.append(key)
  if not removed:continue
  sha=hashlib.sha256(raw).hexdigest();target=archive/(sha+'.json')
  if target.exists():assert target.read_bytes()==raw
  else:target.write_bytes(raw)
  doc['_reviewReceipt']={'visibleOutputAndMetadataOnly':True,'rawResponseSha256':sha,'redactedFields':sorted(set(removed))}
  path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Public review receipts contain visible output and metadata')
