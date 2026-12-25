"""Stage and audit an explicit allowlist; author data/runtime are excluded."""
import hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
P='content/review-2026-12-25/promote-evgenii-panel'
r=json.loads((R/P/'receipt.json').read_bytes())
paths=['AGENTS.md','presentation-edits.json','outputs/eco-bunino-hugo/static/presentation-edits.json','docs/handoff/PROMOTE_EVGENII_PANEL_2026_12_25.md','tools/promote-panel-review.py','tools/stage-panel-promotion.py','tests/promote-evgenii-panel.cjs']
paths += [p.relative_to(R).as_posix() for p in (R/P).iterdir() if p.is_file()]
paths += [p.relative_to(R).as_posix() for p in (R/'openspec/changes/promote-evgenii-panel').rglob('*.md')]
for a in r['assets']:
    for pre in ['', 'outputs/eco-bunino-hugo/static/']:
        p=R/(pre+a['src']);assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256'];paths.append(pre+a['src'])
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==r['base']
subprocess.run(['git','add','--sparse','-f','--',*paths],cwd=R,check=True)
actual=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).splitlines()
assert set(actual)<=set(paths),sorted(set(actual)-set(paths))
assert not any(p.startswith(('workspaces/','team/','outputs/eco-bunino-hugo/static/workspaces/')) for p in actual)
assert not any(p.endswith(('.js','.css','.html')) for p in actual)
assert not subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).strip(),'Unstaged tracked edits'
audit={'base':r['base'],'author':r['author'],'stagedCount':len(actual),'staged':actual,'protectedDataAndRuntimeUntouched':True}
out=Path('C:/Users/ZEA/Documents/ChatGPT/Самолет/outputs/promote-evgenii-panel');out.mkdir(parents=True,exist_ok=True)
(out/'publication-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'staged':len(actual),'assetFiles':sum(p.startswith(('media/','outputs/eco-bunino-hugo/static/media/')) for p in actual),'protectedDataAndRuntimeUntouched':True}))
