"""Read-only Friday movie contact review. Identical hold frames are not auto-deleted."""
import concurrent.futures,hashlib,importlib.util,json,pathlib,subprocess
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parents[1];sp=importlib.util.spec_from_file_location('clean',R/'tools/clean-main-video-copy.py');c=importlib.util.module_from_spec(sp);sp.loader.exec_module(c);O=R/'outputs/friday-showcase-2026-12-21/duplicate-audit';O.mkdir(exist_ok=True,parents=True);doc=c.read(O.parent/'candidate.private.json');plan=c.read(O.parent/'plan.json');hidden=set(doc['layout'].get('hidden-slides',[])+doc['layout'].get('skipped-slides',[]));movies={}
for key,rec in doc['scenes'].items():
 if not key.startswith('['):continue
 scene=json.loads(key)[1];src=rec.get('images',{}).get('hero',{}).get('src','')
 if scene not in hidden and scene not in plan['highIds']and src.endswith('.webm'):movies.setdefault(src,[]).append(scene)
def audit(item):
 src,scenes=item;folder=O/scenes[0];folder.mkdir(exist_ok=True);data=json.loads(c.run([c.FP,'-v','error','-show_streams','-show_format','-of','json',R/src]));duration=float(data['format']['duration']);c.run([c.FF,'-v','error','-y','-threads','1','-i',R/src,'-vf','fps=1/2,scale=480:270','-frames:v','40','-threads','1',folder/'%03d.jpg']);pics=sorted(folder.glob('[0-9][0-9][0-9].jpg'));assert pics;board=Image.new('RGB',(1920,300*((len(pics)+3)//4)),'white');d=ImageDraw.Draw(board)
 for i,p in enumerate(pics):x=i%4*480;y=i//4*300;board.paste(Image.open(p),(x,y));d.text((x+5,y+271),scenes[0]+' ~'+str(i*2+1)+'s',font=ImageFont.truetype(str(c.FONT),20),fill='black')
 board.save(folder/'contact.jpg',quality=92);print('AUDIT',scenes,duration,flush=True);return{'scenes':scenes,'src':src,'sha256':c.sha(R/src),'seconds':duration,'samples':len(pics),'contact':str((folder/'contact.jpg').relative_to(O.parent)),'note':'Sampling guides semantic review. Equal static holds are not automatically duplicate content.'}
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:results=list(pool.map(audit,movies.items()))
c.save(O/'inventory.json',{'movies':results,'sameFileAcrossBranches':[x for x in results if len(set(x['scenes']))>1]})
