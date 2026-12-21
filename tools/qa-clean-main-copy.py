"""Verify encoded derivatives and create contact sheets from actual decoded samples."""
import importlib.util,json,pathlib,subprocess
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parents[1];sp=importlib.util.spec_from_file_location('clean',R/'tools/clean-main-video-copy.py');c=importlib.util.module_from_spec(sp);sp.loader.exec_module(c);O=c.O;films=[c.read(p)for p in sorted(O.glob('*/delivery.json'))];assert len(films)==25;checks=[]
for f in films:
 path=O/f['file'];assert c.sha(path)==f['sha256'];probe=json.loads(c.run([c.FP,'-v','error','-show_streams','-show_chapters','-of','json',path]));v=next(x for x in probe['streams']if x['codec_type']=='video');assert v['width']==1920 and v['height']==1080 and v['r_frame_rate']=='25/1';assert len(probe['chapters'])==len(f['chapters']);assert all(abs(float(x['start_time'])-t)<.001 for x,(t,_)in zip(probe['chapters'],f['chapters']));assert f['edl'][0]['start']==0 and f['edl'][-1]['end']==f['frames']and all(a['end']==b['start']for a,b in zip(f['edl'],f['edl'][1:]));assert f['fullDecodedFrames']==f['frames'];checks.append({'scene':f['scene'],'frames':f['frames'],'chapters':len(f['chapters']),'passed':True})
for offset in range(0,len(films),5):
 page=Image.new('RGB',(1920,430*len(films[offset:offset+5])),'white');d=ImageDraw.Draw(page)
 for row,f in enumerate(films[offset:offset+5]):
  mids=[x for x in f['samples']if x['tag']=='mid'];chosen=[mids[0],mids[len(mids)//2],mids[-1]];d.text((12,row*430),f['scene']+'  '+str(f['frames']/25)+' sec',font=ImageFont.truetype(str(c.FONT),26),fill='black')
  for j,x in enumerate(chosen):page.paste(Image.open(O/f['scene']/x['file']),(j*640,row*430+48))
 page.save(O/f'overview-{offset//5+1}.jpg',quality=93)
c.save(O/'technical-checks.json',{'passed':True,'films':checks,'decodedFrames':sum(f['frames']for f in films),'chapters':sum(len(f['chapters'])for f in films)});c.save(O/'release.json',{'scope':'main only; original media and author refs retained','films':films});print('Verified',len(films),'films',sum(f['frames']for f in films),'frames')
