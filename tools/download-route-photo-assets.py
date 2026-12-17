"""Download selected reusable destination photographs with complete provenance."""
import hashlib,html,io,json,pathlib,re,urllib.parse,urllib.request
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/route-film-v3-2026-12-18'
SRC=ROOT/'content/meeting-2026-12-16/route-film-v3';(SRC/'photos').mkdir(parents=True,exist_ok=True)
choices={
 'kremlin':'Moscow Kremlin (8281675670).jpg','vdnh':'Moscow. VDNKh DSC 3753 2350.jpg','mgu':'МГУ, вид с воздуха.jpg','rudn':'РУДН 2016.jpg','city':'Moscow-City 04.jpg','gallery':'Moscow 05-2012 TretyakovGallery.jpg',
 'luzhniki':'LuzhnikiStadium.jpg','spartak':'Стадион «Лукойл Арена» в Москве (08.01.2024) 01.jpg','dynamo':'VTB Arena1.jpg','cska':'Arena CSKA.jpg','lokomotiv':'Lokomotiv-stadium.jpg','torpedo':'Torpedo Stadium mos2.jpg',
 'vnukovo':'Vnukovo International Airport1.jpg','sheremetyevo':'SVO Terminal C building.jpg','domodedovo':'DSC-0072-domodedovo-airport-2016.jpg','zhukovsky':'Аэродромы и терминалы-ВПП, Москва - Жуковский (Раменское) RP42968.jpg',
 'kievsky':'Киевский вокзал Москвы в вечерних сумерках.jpg','belorussky':'Vokzal BLR.jpg','kazansky':'Kazansky Rail Terminal (sunlit).jpg','yaroslavsky':'Ярославский вокзал (20220720135756).jpg','leningradsky':'2026-05-22 Открытие Ленинградского вокзала 7284-01.png','paveletsky':'Paveletsky station 09.jpg','kursky':'Kurski.jpg','rizhsky':'Рижский вокзал зимой2.jpg','savyolovsky':'Moscow - 2026 - Savyolovsky Rail Terminal.jpg','vostochny':'Vostochny railway station1.jpg'}
meta={}
for path in ['photo-file-metadata.json','photo-extra-metadata.json','photo-current-stations.json','vtb-exterior-candidates.json']:
    if not (OUT/path).exists():continue
    data=json.loads((OUT/path).read_text(encoding='utf-8'))
    for row in data['query']['pages'].values():meta[row['title'].replace('_',' ')]=row
missing=['File:'+v for v in choices.values() if 'File:'+v.replace('_',' ') not in meta]
if missing:
    query={'action':'query','format':'json','prop':'imageinfo','iiprop':'url|extmetadata','iiurlwidth':960,'titles':'|'.join(missing)}
    req=urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(query),headers={'User-Agent':'SamoletPresentationPrototype/1.0; https://github.com/Evgenii42/sales-presenter-demo'})
    with urllib.request.urlopen(req,timeout=40) as r:data=json.load(r)
    for row in data['query']['pages'].values():meta[row['title'].replace('_',' ')]=row
def clean(s):return html.unescape(re.sub('<[^>]+>','',s)).strip()
rows=[]
for ident,name in choices.items():
    info=meta['File:'+name.replace('_',' ')]['imageinfo'][0];ext=info['extmetadata'];lic=ext['LicenseShortName']['value']
    assert lic in ['CC BY 4.0','CC BY 2.0','CC BY-SA 4.0','CC BY-SA 3.0','CC0','Public domain'],(ident,lic)
    url=info.get('thumburl',info['url']);dest=SRC/'photos'/(ident+'.webp')
    prior=json.loads((SRC/'photo-manifest.json').read_text(encoding='utf-8')) if (SRC/'photo-manifest.json').exists() else []
    prior=next((x for x in prior if x['id']==ident),{})
    if not dest.exists() or prior.get('commonsFile')!=name:
        req=urllib.request.Request(url,headers={'User-Agent':'SamoletPresentationPrototype/1.0; https://github.com/Evgenii42/sales-presenter-demo'})
        with urllib.request.urlopen(req,timeout=25) as r:data=r.read()
        im=Image.open(io.BytesIO(data)).convert('RGB');im.thumbnail((1000,1000));im.save(dest,'WEBP',quality=92)
    im=Image.open(dest)
    rows.append({'id':ident,'file':'photos/'+dest.name,'commonsFile':name,'page':info['descriptionurl'],'source':info['url'],'download':url,'author':clean(ext.get('Artist',{}).get('value','Unknown; see file page')),'license':lic,'licenseUrl':ext.get('LicenseUrl',{}).get('value',info['descriptionurl']),'changes':'Resized to WebP; cropped and gently zoomed in the film.','sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'size':im.size,'date':clean(ext.get('DateTimeOriginal',{}).get('value',''))})
    print(ident,lic,im.size,flush=True)
(SRC/'photo-manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# A contact sheet supports human verification of every selected subject.
sheet=Image.new('RGB',(1400,((len(rows)+5)//6)*180),'white');d=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(ROOT/'content/meeting-2026-12-16/video-kit/kit/fonts/CoFoSans-Medium.otf'),18)
for i,row in enumerate(rows):
    im=Image.open(SRC/row['file']);im.thumbnail((218,145));x=(i%6)*233;y=(i//6)*180;sheet.paste(im,(x,y));d.text((x+3,y+148),row['id'],font=font,fill='#172E58')
sheet.save(OUT/'photo-contact-sheet.jpg',quality=92)
