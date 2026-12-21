"""Discover article illustrations; retain file metadata before choosing assets."""
import json,pathlib,urllib.parse,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/route-film-v3-2026-12-18';OUT.mkdir(exist_ok=True)
titles=['Kremlin','VDNKh','Moscow State University','RUDN University','Tretyakov Gallery','Moscow International Business Center','Luzhniki Stadium','Otkritie Arena','VTB Arena','VEB Arena','RZD Arena','Eduard Streltsov Stadium','Kiyevsky railway terminal','Belorussky railway terminal','Kazansky railway terminal','Yaroslavsky railway terminal','Leningradsky railway terminal','Paveletsky railway terminal','Kursky railway terminal','Rizhsky railway terminal','Savyolovsky railway terminal','Vostochny railway terminal','Vnukovo International Airport','Domodedovo International Airport','Sheremetyevo International Airport','Zhukovsky International Airport']
params={'action':'query','titles':'|'.join(titles),'redirects':'1','prop':'pageimages|images','imlimit':'500','pithumbsize':'600','format':'json'}
request=urllib.request.Request('https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params),headers={'User-Agent':'SamoletPresentationPrototype/1.0; https://github.com/Evgenii42/sales-presenter-demo'})
with urllib.request.urlopen(request,timeout=30) as r:data=json.load(r)
(OUT/'article-image-candidates.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for page in data.get('query',{}).get('pages',{}).values():
    candidates=[x['title'] for x in page.get('images',[]) if x['title'].lower().endswith(('.jpg','.jpeg','.png','.webp')) and not any(s in x['title'].lower() for s in ['logo','icon','flag','commons','coat of','map','diagram','pictogram'])]
    print(page['title'],':',json.dumps(candidates[:10],ensure_ascii=False))
