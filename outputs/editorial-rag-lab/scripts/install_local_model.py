"""Portable pinned llama.cpp + official Russian model, no service/PATH changes."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import hashlib,json,os,time,urllib.request,zipfile
from n8n_editorial import LAB,save

CACHE=Path(os.environ['USERPROFILE'])/'.cache/samolet-editorial-lab'
TAG='b12428';REPO='ai-sage/GigaChat3.1-10B-A1.8B-GGUF';REV='97045b260251cfa86f5ad25638fa2dd074153446'
MODEL='GigaChat3.1-10B-A1.8B-q6_K.gguf'

def get(u):return json.load(urllib.request.urlopen(u,timeout=45))
def download(item):
    dest=Path(item['destination']);dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists() or dest.stat().st_size!=item['bytes']:
        part=dest.with_suffix(dest.suffix+'.part');offset=part.stat().st_size if part.exists() else 0
        req=urllib.request.Request(item['url'],headers={'Range':f'bytes={offset}-'} if offset else {})
        with urllib.request.urlopen(req,timeout=60) as response:
            append=offset>0 and response.status==206
            if not append:offset=0
            last=offset//(1024**3)
            with part.open('ab' if append else 'wb') as out:
                while chunk:=response.read(4*1024*1024):
                    out.write(chunk);offset+=len(chunk)
                    if offset//(1024**3)>last:last=offset//(1024**3);print(dest.name,round(offset/1e9,1),'GB',flush=True)
        assert part.stat().st_size==item['bytes'],'Incomplete download retained for resume'
        part.replace(dest)
    h=hashlib.sha256()
    with dest.open('rb') as f:
        while block:=f.read(8*1024*1024):h.update(block)
    actual=h.hexdigest()
    assert not item.get('sha256') or actual==item['sha256'],'Checksum mismatch: do not execute'
    return {**item,'actual_sha256':actual}

def main():
    release=get('https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/'+TAG)
    names=[f'llama-{TAG}-bin-win-cuda-13.5-x64.zip','cudart-llama-bin-win-cuda-13.5-x64.zip']
    items=[]
    for name in names:
        a=next(a for a in release['assets'] if a['name']==name)
        items.append({'url':a['browser_download_url'],'bytes':a['size'],'sha256':(a.get('digest') or '').removeprefix('sha256:'),'destination':str(CACHE/'downloads'/name)})
    m=get(f'https://huggingface.co/api/models/{REPO}/revision/{REV}?blobs=true')
    s=next(s for s in m['siblings'] if s['rfilename']==MODEL)
    items.append({'url':f'https://huggingface.co/{REPO}/resolve/{REV}/{MODEL}','bytes':s['size'],'sha256':s.get('lfs',{}).get('sha256') or s.get('lfs',{}).get('oid'),'destination':str(CACHE/'models'/MODEL)})
    done=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for future in as_completed([pool.submit(download,item) for item in items]):done.append(future.result());print('Verified',Path(done[-1]['destination']).name,flush=True)
    target=(CACHE/f'llama-{TAG}').resolve();target.mkdir(parents=True,exist_ok=True)
    for item in done:
        if not item['destination'].endswith('.zip'):continue
        with zipfile.ZipFile(item['destination']) as z:
            for name in z.namelist():assert (target/name).resolve().is_relative_to(target),'Archive traversal'
            z.extractall(target)
    save(LAB/'iterations/v9/local-runtime.json',{'runtime_tag':TAG,'runtime_directory':str(target),'model_repository':REPO,'model_revision':REV,'license':'MIT per official model card','model_file':str(CACHE/'models'/MODEL),'quantization':'Q6_K','downloads':done,'network_binding':'127.0.0.1 only','system_changes':'None: portable binaries and model in user cache, no service or PATH change'})
    print('Portable runtime ready',target,flush=True)

if __name__=='__main__':main()
