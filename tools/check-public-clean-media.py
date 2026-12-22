"""Read-only validation of published immutable media against the release manifest."""
import concurrent.futures
import hashlib
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/main-video-copy-cleanup-2026-12-21'
plan = json.loads((OUT / 'plan.json').read_text('utf-8'))
jobs = [('main', f) for f in plan['films']]
jobs += [('codex/edit/friday-789', f) for f in plan['fridayFilms']]

def verify(job):
    ref, film = job
    url = 'https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/' + ref + '/' + film['alias']
    req = urllib.request.Request(url, headers={'User-Agent': 'Codex-public-media-check'})
    with urllib.request.urlopen(req, timeout=90) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    return {'ref': ref, 'scene': film['scene'], 'url': url, 'sha256': digest,
            'bytes': len(data), 'ok': digest == film['sha256'] and len(data) == film['bytes']}

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(verify, jobs))
report = {'passed': all(r['ok'] for r in results), 'checks': results}
(OUT / 'public-media-hashes.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), 'utf-8')
print('Published immutable media:', len(results), 'passed:', report['passed'])
assert report['passed']
