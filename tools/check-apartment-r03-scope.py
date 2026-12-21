"""Read-only scope gate for the current additive release."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,hashlib,subprocess
root=Path(__file__).resolve().parents[1];out=root/'outputs/apartment-r03-release-2026-12-21';plan=json.loads((out/'plan.json').read_text('utf8'));before=json.loads((out/'author-before.private.json').read_text('utf8'));candidate=json.loads((out/'candidate.private.json').read_text('utf8'))
checks=[]
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
def check(name,ok):
    assert ok,name
    checks.append({'name':name,'ok':True})
check('All 184 existing author records retained',len(before['scenes'])==184 and all(candidate['scenes'][k]==v for k,v in before['scenes'].items()))
check('Exactly 10 additive records and layout unchanged',len(candidate['scenes'])==194 and candidate['layout']==before['layout'])
check('Final document exact worktree bytes unchanged',hashlib.sha256((root/'presentation-edits.json').read_bytes()).hexdigest()==plan['mainWorktreeSha256'])
check('Final document exact Git blob unchanged',git('hash-object','--','presentation-edits.json').decode().strip()==plan['mainDocumentGitBlob'])
for ws in ['marial','nikitas','zhanna']:
    for pre in ['', 'outputs/eco-bunino-hugo/static/']:
        path=pre+'workspaces/'+ws+'/presentation-edits.json';check(path+' unchanged',git('hash-object','--',path).decode().strip()==git('rev-parse',plan['baseRefs']['refs/heads/main']+':'+path).decode().strip())
old=json.loads(git('show',plan['baseRefs']['refs/heads/main']+':content/video-chapters.json'));new=json.loads((root/'content/video-chapters.json').read_text('utf8'))
for alias in plan['chapters']:new['chapters'].pop(alias)
check('Old chapter defaults retained',old==new)
for item in plan['media']:check(item['path']+' exact SHA',hashlib.sha256((root/item['path']).read_bytes()).hexdigest()==item['sha256'])
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['src','href','poster']and v)
gallery=root/plan['package'];links=Links();links.feed((gallery/'index.html').read_text('utf8'))
for ref in links.refs:
    url=urlsplit(ref)
    if url.scheme or not url.path:continue
    target=(gallery/unquote(url.path)).resolve();check('Gallery asset '+url.path,target.is_file()or target.is_dir())
check('Gallery no private paths','C:/Users/'not in(gallery/'index.html').read_text('utf8')and'C:\\Users'not in(gallery/'manifest.json').read_text('utf8'))
(out/'scope-checks.json').write_text(json.dumps({'passed':True,'checks':checks,'count':len(checks)},ensure_ascii=False,indent=2),'utf8')
print('Scope checks',len(checks),'passed')
