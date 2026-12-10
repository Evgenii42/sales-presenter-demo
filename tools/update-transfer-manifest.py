"""Index repository artifacts; never read credentials or ignored local dependencies."""
import hashlib, json, pathlib, subprocess, sys

root=pathlib.Path(__file__).resolve().parents[1]
manifest=root/'docs/handoff/transfer-manifest.json'
data=json.loads(manifest.read_text(encoding='utf-8'))
old={entry['file'].replace('\\','/'):entry for entry in data['files']}
def git(*args):
    return subprocess.check_output(['git',*args],cwd=root).decode('utf-8')
baseline=git('log','-1','--format=%H','--','docs/handoff/transfer-manifest.json').strip()
changed=set(git('diff','--name-only','-z',baseline).split('\0'))
untracked=set(git('ls-files','--others','--exclude-standard','-z').split('\0'))
files=sorted(set(git('ls-files','--cached','--others','--exclude-standard','-z').split('\0'))-{''})
entries=[]
for file in files:
    if file=='docs/handoff/transfer-manifest.json' or not (root/file).is_file():
        continue
    if '--full' not in sys.argv and file in old and file not in changed and file not in untracked:
        entries.append(old[file]);continue
    raw=(root/file).read_bytes()
    try:
        raw.decode('utf-8')
        raw=raw.replace(b'\r\n',b'\n')
    except UnicodeDecodeError:
        pass
    entries.append({'file':file,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
data['files']=entries
data['version']='0.33.1'
data['checksum_note']='Repository files excluding this manifest; UTF-8 text LF normalized, binaries preserved. Runtime, OpenSpec, local Gemma responses, checks and handoff for reliable team editing are included. Deployment evidence: outputs/story-action-spacing-2026-12-11/deployment.json.'
manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'files':len(entries),'version':data['version']}))
