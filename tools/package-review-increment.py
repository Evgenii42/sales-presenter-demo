"""Public review gallery and small portable source bundles. No author changes."""
import hashlib,html,json,pathlib,shutil
R=pathlib.Path(__file__).resolve().parents[1];O=R/'outputs/review-increment-2026-12-21';P='content/meeting-2026-12-21/review-increment/'
def read(p):return json.loads(p.read_bytes())
def write(name,data):
 for pre in ['', 'outputs/eco-bunino-hugo/static/']:
  p=R/(pre+P+name);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data if isinstance(data,bytes)else data.encode('utf8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 plan=read(O/'plan.json');manifest={k:plan[k]for k in ['version','candidateRevision','newFilms','summary','closing']}
 write('manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 articles=[]
 for f in plan['newFilms']:
  ident=f['scene'];rows=' · '.join(f'{t:g}с {html.escape(label)}'for t,label in f['chapters'])
  articles.append(f'<article id="{html.escape(ident)}"><h2>{html.escape(ident)} · {f["seconds"]:g} с</h2><video controls preload="none" playsinline src="../../../{html.escape(f["alias"])}"></video><p class="chapters">{rows}</p><p><a href="../../../{html.escape(f["alias"])}">Открыть WebM</a></p></article>')
 page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Самолет · Обновленные ролики</title><link rel="stylesheet" href="../../../brand-system.css"><style>body{margin:0 auto;padding:32px;max-width:1280px}h1{font-size:32px}a{color:#007BFC}main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}article{min-width:0;background:white;border-radius:16px;padding:24px}video{display:block;width:100%;height:auto;background:white}h2{font-size:20px}.chapters{font-size:14px;line-height:1.6}header{margin-bottom:32px}@media(max-width:800px){main{grid-template-columns:1fr}body{padding:16px}}</style><header><h1>Обновленная история</h1><p><a href="../../../?demo=1&amp;workspace=final&amp;v=0.42-review-increment1">Открыть основную презентацию</a> · <a href="credits.html">Источники и пояснения</a></p><p>Для замечаний укажите код ролика и время. Управление в этой галерее предназначено для просмотра; на встрече клиентский экран остается без кнопок.</p></header><main>'''+''.join(articles)+'</main></html>'
 write('index.html',page)
 credits='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Самолет · Источники обновления</title><link rel="stylesheet" href="../../../brand-system.css"><style>body{margin:32px auto;padding:0 24px;max-width:960px}a{color:#007BFC}</style><h1>Источники и пояснения</h1><p><a href="index.html">К роликам</a></p><p>Фотографии проекта, планы и стрелки — переданные материалы бренда и опубликованная рабочая версия Марии. Планы квартир — архивные примеры от 19 декабря 2026 года; наличие и стоимость выбранного лота уточняются в каталоге.</p><p>Парк на правом берегу Десны: <a href="https://um.mos.ru/places/park-na-pravom-beregu-reki-desny/">«Узнай Москву», программа «Мой район»</a>, фотографии по CC BY 4.0. В этом выпуске фотографии парков Троицка оставлены в теме новых станций; карта направления не подтверждает точную трассу будущего тоннеля или входы.</p><p>Пункт самовывоза кормов: <a href="https://mokryinos.ru/shop/prospekt-kuprina-34k2">официальный «Мокрый нос», Куприна, 34к2</a>. Фотографии фасада, вывески и помещения — официальный сайт. Самовывоз после подтверждения готовности заказа; это не ветеринарная клиника.</p><p>Медицинские учреждения показаны раздельно: <a href="https://pt.mos.ru/">Троицкая поликлиника</a> и <a href="https://mmccdzm.ru/departments/kdo-kommunarka/">ММКЦ «Коммунарка»</a>. Фотография приемной — официальный ранее сохраненный материал; открытая лицензия не заявляется. <a href="sources/caption-r02/photo-credits.json">Пообъектная атрибуция фотографий</a>.</p><p>Два инвестиционных фильма переданы пользователем и сохранены без перекодирования. Цены — исторические медианы объявлений из переданного исследования, а не цены сделок или обещание доходности. Итог 1,39 млн ₽ в арендном ролике — условная модель 2026–2028 годов, до расходов и налогов. Уточнение также показано под фильмом и в справке менеджера.</p><p>Схемы строительства и передачи звука условные. Конструкция, размеры и параметры проверяются по выбранному корпусу и документам квартиры. Художественные персонажные эксперименты остаются в рабочей версии Евгения.</p><p>Сведения и доступность XFIT подтверждены по официальной странице клуба, но новые фотографии клуба в этот пакет не добавлялись: исходные изображения не удалось получить. Чужой зал не подставлялся.</p>'''
 write('credits.html',credits)
 # Existing portable chapter and clean-photo recipe, retained as the source chain.
 src=R/'outputs/main-caption-cleanup-2026-12-21/sourcepack'
 for p in src.iterdir():
  if p.is_file():write('sources/caption-r02/'+p.name,p.read_bytes())
 src=R/'outputs/main-ordinary-brand-r03-2026-12-21/sourcepack'
 for p in src.rglob('*'):
  if p.is_file()and '__pycache__'not in p.parts:write('sources/ordinary-brand/'+p.relative_to(src).as_posix(),p.read_bytes())
 # Architecture producer provides an explicit, hashed public allowlist.
 src=R/'outputs/main-architecture-brand-r03-2026-12-21'
 portability=[]
 for item in read(src/'PUBLIC_SAFE_FILES.json'):
  data=(src/item['file']).read_bytes();assert sha(data)==item['sha256']
  if item['file']=='build.py':
   data=data.decode('utf8').replace("ROOT=P.parents[1]","ROOT=P.parents[4]").replace("FF=Path(os.environ.get('FFMPEG_BIN')or'C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/ffmpeg.exe');FP=FF.with_name('ffprobe.exe')","FF=Path(os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg')or'ffmpeg');FP=Path(os.environ.get('FFPROBE_BIN')or shutil.which('ffprobe')or'ffprobe')").encode('utf8')
  write('sources/architecture/'+item['file'],data);portability.append({'file':item['file'],'acceptedSourceSha256':item['sha256'],'publicCopySha256':sha(data),'change':'Resolve FFmpeg through environment/PATH and repository root relatively'if sha(data)!=item['sha256']else'none'})
 write('sources/architecture/portability.json',json.dumps(portability,indent=2)+'\n')
 write('sources/architecture/README.md','Use build.py with FFMPEG_BIN and FFPROBE_BIN set to your installed binaries. Fonts and source assets are included. The four mastered movies retain their exact chapters; software-version differences can change encoded bytes. All schemes are illustrative, not specifications for a particular lot.\n')
 # Pet renderer made portable without changing or rerendering its accepted master.
 src=R/'outputs/main-pet-brand-r03-2026-12-21';code=(src/'build.py').read_text('utf8').replace('import json,subprocess,hashlib,math','import json,subprocess,hashlib,math,os,shutil').replace("O=Path(__file__).resolve().parent;R=O.parents[1];PRE=O.parent/'main-pet-life-r02-2026-12-21'","O=Path(__file__).resolve().parent;R=O.parents[4];PRE=O")
 code=code.replace("FF=next(Path('C:/Users/ZEA/AppData/Local/Temp/samolet-video-audit-deps/imageio_ffmpeg/binaries').glob('*.exe'))","FF=os.environ.get('FFMPEG_BIN')or shutil.which('ffmpeg');assert FF,'Set FFMPEG_BIN or install ffmpeg in PATH'")
 write('sources/pet/build.py',code);old=R/'outputs/main-pet-life-r02-2026-12-21';write('sources/pet/direction-packet.json',(old/'direction-packet.json').read_bytes())
 for name in ['door.webp','walk.webp','forest-maria.webp','pickup-0.jpg','pickup-1.jpg','pickup-2.jpg']:write('sources/pet/sources/'+name,(old/'sources'/name).read_bytes())
 write('sources/pet/README.md','Run in the Git repository with Pillow and FFmpeg (FFMPEG_BIN or PATH). CoFo files are referenced from the existing repository video-kit. No GPU or new image generation is needed. The forest photo is a project source, not a verified exact metro ecotrail. Pickup requires prior order and confirmation.\n')
 write('README.md','This review package belongs to main only. manifest.json freezes the31 accepted movies, hashes and chapter times. index.html is a review gallery; client playback remains manager-controlled. sources contains small reconstruction bundles, with no raw meeting transcripts, client notes, credentials or local absolute input paths. Shared runtime styling follows docs/design/samolet-design/SKILL.md. Author documents and refs are not synchronized by this release.\n')
 print('Public31-movie gallery, credits and hashed source bundles prepared')
if __name__=='__main__':main()
