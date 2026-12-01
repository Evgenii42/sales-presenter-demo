"""Resume the authorized model download in verified HTTP ranges."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse,hashlib,json,os,shutil,time,urllib.request,urllib.error
from install_local_model import CACHE,MODEL,REPO,REV,get
from n8n_editorial import LAB,save,read

def main(repo=REPO,rev=REV,model=MODEL,manifest='range-download.json'):
    assert Path(model).name==model and '/' in repo and len(rev)==40
    dest=CACHE/'models'/model;prefix=dest.with_suffix(dest.suffix+'.part')
    parts=dest.parent/'segments'/model;parts.mkdir(parents=True,exist_ok=True)
    metadata=get(f'https://huggingface.co/api/models/{repo}/revision/{rev}?blobs=true')
    m=next(x for x in metadata['siblings'] if x['rfilename']==model);size=m['size'];expected=m['lfs'].get('sha256') or m['lfs']['oid']
    if dest.exists() and dest.stat().st_size==size:
        print('Model already downloaded; use saved checksum manifest',flush=True);return
    prefix.touch(exist_ok=True)
    planfile=parts/'plan.json'
    if planfile.exists():plan=read(planfile)
    else:
        start=prefix.stat().st_size if prefix.exists() else 0;step=128*1024**2
        plan={'total_bytes':size,'prefix_bytes':start,'chunks':[{'start':s,'end':min(s+step,size)-1} for s in range(start,size,step)]};save(planfile,plan)
    assert prefix.stat().st_size==plan['prefix_bytes']
    url=f'https://huggingface.co/{repo}/resolve/{rev}/{model}'
    def chunk(i,c):
        path=parts/f'{i:03d}.bin';temp=path.with_suffix('.part');needed=c['end']-c['start']+1
        if path.exists():assert path.stat().st_size==needed;return
        offset=temp.stat().st_size if temp.exists() else 0;start=c['start']+offset
        if start<=c['end']:
            req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{c["end"]}'})
            with urllib.request.urlopen(req,timeout=60) as r:
                assert r.status==206 and r.headers.get('Content-Range')==f'bytes {start}-{c["end"]}/{size}','Range not honored'
                with temp.open('ab') as f:
                    while block:=r.read(1024*1024):f.write(block)
        assert temp.stat().st_size==needed
        temp.replace(path)
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures=[pool.submit(chunk,i,c) for i,c in enumerate(plan['chunks'])]
        for n,f in enumerate(as_completed(futures),1):f.result();print('Verified range',n,'/',len(futures),flush=True)
    merged=dest.with_suffix(dest.suffix+'.merged.part');h=hashlib.sha256()
    with merged.open('wb') as out:
        for src in [prefix]+[parts/f'{i:03d}.bin' for i in range(len(plan['chunks']))]:
            with src.open('rb') as f:
                while block:=f.read(8*1024*1024):out.write(block);h.update(block)
    assert merged.stat().st_size==size and h.hexdigest()==expected,'Model checksum mismatch; do not load'
    merged.replace(dest)
    save(LAB/'iterations/v9'/manifest,{'source_repository':repo,'revision':rev,'file':model,'bytes':size,'sha256':h.hexdigest(),'ranges':len(plan['chunks']),'workers':16,'prefix_reused_bytes':plan['prefix_bytes']})
    print('Complete model checksum verified',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',default=REPO);p.add_argument('--rev',default=REV);p.add_argument('--model',default=MODEL);p.add_argument('--manifest',default='range-download.json');a=p.parse_args();main(a.repo,a.rev,a.model,a.manifest)
