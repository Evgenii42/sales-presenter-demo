"""Read-only Pages delivery check for the exact release commit."""
import argparse,concurrent.futures,hashlib,json,pathlib,subprocess,time,urllib.request,http.client
p=argparse.ArgumentParser();p.add_argument('--commit',required=True);p.add_argument('--attempts',type=int,default=48);p.add_argument('--output-dir',default='outputs/reliable-team-editing-2026-12-05');args=p.parse_args();root=pathlib.Path(__file__).resolve().parents[1];out=root/args.output_dir;out.mkdir(parents=True,exist_ok=True)
def get(url):
 for attempt in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PresenterTeamReadOnlyVerification','Cache-Control':'no-cache'}),timeout=30) as r:return r.read()
  except urllib.error.HTTPError as error:
   if error.code not in [429,500,502,503,504] or attempt==2:raise
   time.sleep(2)
  except (TimeoutError,urllib.error.URLError,http.client.IncompleteRead):
   if attempt==2:raise
   time.sleep(2)
files=['index.html','client.html','workspaces.html','workspace.css','workspace-registry.json','workspaces.js','workspace-dashboard.js','workspace-github.js','workspace-merge.js','workspace-team.js','workspace-team-dashboard.js','workspace-create.js','editor-session.js','editor-recovery.js','editor-model.js','editor-media-store.js','media-playback.js','editor-images.js','editor.css','editor-publish-feedback.js','editor-history.js','editor-history-dialog.js','slide-meta.js','story-sequence.js','meeting-choices.js','need-autofill.js','route-graph.js','editor-layers.js','editor.js','manager.js','show.js','catalog-share.js','design.css','brand-public.js','brand-manager.js','presentation-edits.json']
expected_index=subprocess.check_output(['git','show',args.commit+':index.html'],cwd=root).replace(b'\r\n',b'\n')
run=None;latest=None;workflowWarning=None;runNonce=str(time.time_ns())
for attempt in range(max(1,min(args.attempts,120))):
 try:
  runs=json.loads(get('https://api.github.com/repos/Evgenii42/sales-presenter-demo/actions/runs?per_page=5&verify='+args.commit))['workflow_runs'];latest=runs[0] if runs else None;run=next((x for x in runs if x['head_sha']==args.commit),None)
 except Exception as error:workflowWarning=str(error)
 current=get('https://evgenii42.github.io/sales-presenter-demo/index.html?verify='+args.commit+'&run='+runNonce+'&attempt='+str(attempt)).replace(b'\r\n',b'\n')
 if current==expected_index:break
 time.sleep(5)
else:raise RuntimeError('Published entry point remains stale')

def check(file):
 raw=get('https://evgenii42.github.io/sales-presenter-demo/'+file+'?verify='+args.commit).replace(b'\r\n',b'\n');expected=subprocess.check_output(['git','show',args.commit+':'+file],cwd=root).replace(b'\r\n',b'\n')
 return {'file':file,'match':raw==expected,'sha256':hashlib.sha256(raw).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:assets=list(executor.map(check,files))
report={'runtimeCommit':args.commit,'workflow':run['html_url'] if run else None,'workflowWarning':workflowWarning,'deployment':run['conclusion'] if run and run['status']=='completed' else 'verified-content','workflowCommitMatched':bool(run),'latestObservedWorkflow':{'sha':latest['head_sha'],'status':latest['status'],'url':latest['html_url']} if latest else None,'assets':assets};(out/'deployment.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');assert all(x['match'] for x in assets),'Published files differ from release commit';print(json.dumps({'commit':args.commit,'matched':len(assets),'deployment':report['deployment']}))
