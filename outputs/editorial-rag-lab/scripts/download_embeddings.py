"""Fetch a small local multilingual embedding model with byte-range verification."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import json
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPO = 'Xenova/multilingual-e5-small'

def get_json(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return json.load(response)
        except Exception as error:
            print('Metadata retry',attempt+1,type(error).__name__,flush=True)
            if attempt==3: raise
            time.sleep(10)

def main():
    info = get_json('https://huggingface.co/api/models/' + REPO)
    revision = info['sha']
    wanted = ['config.json', 'tokenizer.json', 'tokenizer_config.json', 'special_tokens_map.json', 'onnx/model_quantized.onnx']
    paths = get_json('https://huggingface.co/api/models/' + REPO + '/tree/' + revision + '?recursive=true')
    catalog = {x['path']: x for x in paths}
    manifest = {'repo':REPO,'revision':revision,'files':[]}
    for name in wanted:
        if name not in catalog:
            continue
        item = catalog[name]
        size = item['size']
        target = ROOT / '.cache/models' / REPO / name
        target.parent.mkdir(parents=True, exist_ok=True)
        url = 'https://huggingface.co/' + REPO + '/resolve/' + revision + '/' + name
        if not target.exists() or target.stat().st_size != size:
            temporary = target.with_suffix(target.suffix + '.part')
            with temporary.open('wb') as stream:
                stream.truncate(size)
            # Resolve once: repeated resolver hits per range cause avoidable rate limits.
            probe = urllib.request.Request(url + '?download=true', headers={'Range':'bytes=0-0'})
            with urllib.request.urlopen(probe, timeout=35) as response:
                direct_url = response.geturl()
                response.read()
            block_size = 2 * 1024 * 1024
            def fetch(start):
                end = min(size, start + block_size) - 1
                for attempt in range(4):
                    try:
                        req = urllib.request.Request(direct_url, headers={'Range':f'bytes={start}-{end}'})
                        with urllib.request.urlopen(req, timeout=35) as response:
                            data = response.read()
                            if response.status != 206 or response.headers.get('Content-Range') != f'bytes {start}-{end}/{size}' or len(data) != end-start+1:
                                raise ValueError('Invalid byte range')
                        with temporary.open('r+b') as stream:
                            stream.seek(start)
                            stream.write(data)
                        return len(data)
                    except Exception:
                        if attempt == 3:
                            raise
                        time.sleep(2 + attempt * 2)
            downloaded = 0
            last = time.monotonic()
            with ThreadPoolExecutor(max_workers=3) as pool:
                jobs = [pool.submit(fetch, s) for s in range(0, size, block_size)]
                for job in as_completed(jobs):
                    downloaded += job.result()
                    if time.monotonic() - last > 15:
                        print(name, downloaded, '/', size, flush=True)
                        last = time.monotonic()
            temporary.replace(target)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        expected = item.get('lfs', {}).get('oid')
        if expected and digest != expected:
            raise ValueError('SHA256 mismatch ' + name)
        manifest['files'].append({'file':name,'bytes':size,'sha256':digest,'verified_against_lfs':bool(expected)})
        print('READY',name,size,flush=True)
    (ROOT/'data').mkdir(exist_ok=True)
    (ROOT/'data/embedding-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

if __name__ == '__main__':
    main()
