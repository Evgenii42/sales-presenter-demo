"""Apply the reviewed whole-stage-five baseline, preserving other stages and media."""
import copy,datetime,hashlib,json,pathlib,uuid

ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/infrastructure-films-2026-12-18'
proposalPath=OUT/'stage-five-completion-proposal.json';proposalBytes=proposalPath.read_bytes().replace(b'\r\n',b'\n');proposal=json.loads(proposalBytes)
path=ROOT/'presentation-edits.json';raw=path.read_bytes().replace(b'\r\n',b'\n');before=json.loads(raw);doc=copy.deepcopy(before)
assert not (OUT/'applied-completion.json').exists(),'Reconcile the existing release instead of applying twice'
assert before['revision']==proposal['baseRevision'] and hashlib.sha256(raw).hexdigest()==proposal['beforeDocumentSha256'],'Reconcile newer edits first'
nodes={node for edge in before['layout']['story-links-five'] for node in edge.split('|')[:2]}
changed=[]
for row in proposal['records']:
    key=row['key'];parts=json.loads(key)
    assert parts[0]=='eko-bunino' and parts[1] in nodes and parts[2]=='brand' and key not in changed
    assert before['scenes'][key]==row['before'],'Current author content changed: '+parts[1]
    assert all(len(value)<=1200 for value in row['after']['fields'].values() if isinstance(value,str))
    doc['scenes'][key]=row['after'];changed.append(key)
assert changed==proposal['changedKeys'] and len(changed)==36
assert before['layout']['skipped-slides']==proposal['layoutBefore']['skipped-slides']
assert len(proposal['skippedAdded'])==3 and set(proposal['skippedAdded'])<=nodes
doc['layout']['skipped-slides']=list(dict.fromkeys([*before['layout']['skipped-slides'],*proposal['skippedAdded']]))
assert doc['layout']['skipped-slides']==proposal['layoutAfter']['skipped-slides']
for asset in proposal.get('assetsCopied',[]):
    assert hashlib.sha256((ROOT/asset['src']).read_bytes()).hexdigest()==asset['sha256']
    assert (ROOT/asset['src']).read_bytes()==(ROOT/asset['original']).read_bytes()
assert all(doc['scenes'][key]==value for key,value in before['scenes'].items() if key not in changed)
assert all(doc['layout'][key]==value for key,value in before['layout'].items() if key!='skipped-slides')
protected={'E01.3','E01.1','E02.1','E02.3','E03.1','E03.2','E04.1','E04.2'}
assert all(doc['scenes'][key]==value for key,value in before['scenes'].items() if key.startswith('[') and json.loads(key)[1] in protected)
(OUT/'before-completion-apply.json').write_bytes(raw)
doc['revision']=str(uuid.uuid4());doc['updatedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
delta=json.loads((OUT/'applied-stories.json').read_text(encoding='utf-8'));assert delta['revision']==before['revision']
receipt={'baseRevision':before['revision'],'revision':doc['revision'],'approvedProposalSha256':hashlib.sha256(proposalBytes).hexdigest(),'hashEncoding':'UTF-8 with CRLF normalized to LF','changedKeys':changed,'skippedAdded':proposal['skippedAdded'],'assetsCopied':proposal.get('assetsCopied',[]),'allEightVideoRecordsUnchanged':True,'otherStagesUnchanged':True,'noWanMedia':True}
(OUT/'applied-completion.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'revision':doc['revision'],'changedRecords':len(changed),'skippedAdded':proposal['skippedAdded'],'noWanMedia':True}),flush=True)
