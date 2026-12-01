from pathlib import Path
import json,shutil,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];REPO=ROOT.parent/'sales-presenter-demo'
checks={};folder=REPO/'docs/handoff/verification'
for suite,file in [('prototype','verification.json'),('layout','extra-verification.json'),('editor','verification.json'),('editor-publish','publication-tests.json'),('editor-edge','edge-tests.json'),('editor-images','verification.json')]:
 path=REPO/'test-results'/suite/file;data=json.loads(path.read_text(encoding='utf8'));assert all(item['ok'] for item in data['checks']);checks[suite]=len(data['checks']);shutil.copy2(path,folder/f'{suite}-{file}')
for name in ['image-dialog.png','image-editor.png']:shutil.copy2(REPO/'test-results/editor-images'/name,folder/name)
summary=json.loads((folder/'summary.json').read_text(encoding='utf8'));summary.update(version='0.12.0',openspec_validation={'passed':8,'failed':0},browser_checks=checks,total_browser_checks=sum(checks.values()),review_order=['Gemma image pipeline 95','Gemma image UI 95','Together via OpenCode GLM-5.3-Flash 90'],published_url='https://evgenii42.github.io/sales-presenter-demo/?demo=1&v=0.12.0')
summary.pop('public_editor_checks',None);summary['deployment_status']='Pending verification for v0.12.0; prior v0.11.0 deployment verified.'
if '--deployed' in sys.argv:
 public=REPO/'test-results/public-images/verification.json';data=json.loads(public.read_text(encoding='utf8'));assert all(item['ok'] for item in data['checks']);shutil.copy2(public,folder/'public-image-verification.json');summary['public_image_checks']=len(data['checks']);summary['deployment_status']='v0.12.0 runtime deployed and checked on GitHub Pages';summary['verified_runtime_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO).decode().strip()
(folder/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for base in [ROOT,REPO]:
 path=base/'openspec/changes/replace-presentation-images/tasks.md';text=path.read_text(encoding='utf8').replace('- [ ] 1.6','- [x] 1.6').replace('- [ ] 1.7','- [x] 1.7');text=text.replace('- [ ] 1.8','- [x] 1.8') if '--deployed' in sys.argv else text;path.write_text(text,encoding='utf8')
path=REPO/'docs/handoff/ARTIFACTS.md';text=path.read_text(encoding='utf8');
if 'image-editor-2026-12-01' not in text:text+='\nЗамена изображений v0.12: `outputs/image-editor-2026-12-01/REPORT.md`, исходные ответы Gemma и внешнего GLM, OpenSpec `replace-presentation-images`, переносимый тест `tests/editor-images.cjs`.\n'
path.write_text(text,encoding='utf8')
manifest_path=REPO/'docs/handoff/transfer-manifest.json';manifest=json.loads(manifest_path.read_text(encoding='utf8'));files=[]
for name in subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=REPO).decode('utf8').split('\0'):
 path=REPO/name
 if name=='docs/handoff/transfer-manifest.json' or not path.is_file():continue
 raw=path.read_bytes()
 if path.suffix.lower() in ['.md','.txt','.json','.jsonl','.js','.mjs','.cjs','.py','.ps1','.html','.yaml','.yml','.toml','.css']:
  try:raw=raw.decode('utf8').replace('\r\n','\n').encode('utf8')
  except UnicodeDecodeError:pass
 files.append({'file':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
manifest['files']=files;manifest['checksum_note']='Repository files excluding this manifest; text uses LF normalization, binaries preserved. Includes v0.12 image editor, specs and verification.'
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'checks':checks,'total':sum(checks.values()),'manifest_files':len(files)}))
