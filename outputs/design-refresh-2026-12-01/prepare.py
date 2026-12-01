from pathlib import Path
import re,json,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[2]
LAB=Path(__file__).parent
STATIC=ROOT/'outputs/eco-bunino-hugo/static'
assets=STATIC/'media/ui'
assets.mkdir(parents=True,exist_ok=True)
text=(LAB/'reference/start-0.txt').read_text(encoding='utf-8-sig')
mapping={'imgVLogoUrbanRu':'brand','img05System27Clock':'clock','img03Map13Pin':'pin','img12Infrastructure11School':'school','img05System14External':'external','img05System13Info':'info','img01Arrows02ChevronDown':'chevron','img13FinanceBusiness22ComprasionSuccess':'projects','img13FinanceBusiness10Presentation':'presentation'}
manifest=[]
for key,name in mapping.items():
    url=re.search(r'const '+key+r' = "([^"]+)"',text)[1]
    dest=assets/(name+'.svg')
    if not dest.exists():subprocess.run(['curl.exe','-f','-L','-s','--max-time','35','-o',str(dest),url],check=True)
    head=dest.read_text(encoding='utf8')[:600]
    manifest.append({'asset':name,'file':str(dest.relative_to(STATIC)),'bytes':dest.stat().st_size,'dimensions':re.findall(r'(?:width|height)="[^"]+"',head),'source_constant':key,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
(LAB/'asset-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
baseline={str(p.relative_to(STATIC)):hashlib.sha256(p.read_bytes()).hexdigest() for p in STATIC.glob('*.js')}
(LAB/'baseline-content-hashes.json').write_text(json.dumps(baseline,indent=2),encoding='utf8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
