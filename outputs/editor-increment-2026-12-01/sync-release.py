from pathlib import Path
import shutil,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'outputs/eco-bunino-hugo/public';target=ROOT.parent/'sales-presenter-demo'
files=['index.html','client.html','show.js','design.js','editor.js','editor.css','EDITOR.md']
if not (target/'presentation-edits.json').exists():files.append('presentation-edits.json')
for name in files:shutil.copy2(source/name,target/name)
manifest={'version':'0.11.0','copied':files,'shared_data_preserved_if_present':True,'hashes':{name:hashlib.sha256((source/name).read_bytes()).hexdigest() for name in files}}
(Path(__file__).parent/'release-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
