"""Wait for the actual compact-manager resources on Pages; compare accepted Git blobs."""
import hashlib,json,pathlib,subprocess,time,urllib.request
R=pathlib.Path(__file__).resolve().parents[1];O=R/'outputs/compact-manager-2026-12-21';BASE='https://evgenii42.github.io/sales-presenter-demo/'
def main():
 pub=json.loads((O/'publication.json').read_bytes());names=['index.html','client.html','brand-system.css','manager-panels.js','presentation-edits.json'];expected={n:subprocess.check_output(['git','show',pub['main']+':'+n],cwd=R)for n in names};attempts=[]
 for i in range(25):
  checks=[]
  for name in names:
   try:
    with urllib.request.urlopen(BASE+name+'?compact='+pub['main']+'-'+str(i),timeout=30)as q:data=q.read();status=q.status
    checks.append({'name':name,'status':status,'ok':status==200 and data==expected[name],'actualSha256':hashlib.sha256(data).hexdigest(),'expectedSha256':hashlib.sha256(expected[name]).hexdigest()})
   except Exception as e:checks.append({'name':name,'ok':False,'error':str(e)})
  passed=all(x['ok']for x in checks);attempts.append({'attempt':i+1,'checks':checks});(O/'public-resource-checks.json').write_text(json.dumps({'actualPublicNetwork':True,'commit':pub['main'],'attempts':attempts,'passed':passed},indent=2),'utf8');print('deployment',i+1,passed,flush=True)
  if passed:return
  time.sleep(10)
 raise RuntimeError('Pages resources not current; attempts retained')
if __name__=='__main__':main()
