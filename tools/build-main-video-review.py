"""Build a review-only snapshot from the real active-main DOM inventory."""
import json
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
inventory = json.loads((root / os.environ.get('REVIEW_INVENTORY', 'test-results/active-main-media-final/manifest.json')).read_text(encoding='utf-8'))
doc = json.loads((root / 'presentation-edits.json').read_text(encoding='utf-8'))
assert inventory['revision'] == doc['revision']
assert not inventory['errors']
folder = root / 'outputs/eco-bunino-hugo/static/video-review/main'
(folder / 'posters').mkdir(parents=True, exist_ok=True)
ffmpeg = __import__('os').environ.get('FFMPEG_BIN', 'ffmpeg')
rows = []
for row in inventory['frames']:
    if row['kind'] != 'video':
        continue
    poster = 'posters/' + row['scene'] + '.webp'
    duration = float(row['probe']['format']['duration'])
    subprocess.run([ffmpeg, '-v', 'error', '-y', '-ss', str(min(3, duration / 3)),
                    '-i', str(root / row['source']), '-frames:v', '1',
                    '-vf', 'scale=480:270:force_original_aspect_ratio=decrease',
                    '-c:v', 'libwebp', '-quality', '82', str(folder / poster)], check=True)
    rows.append({key: row[key] for key in ['scene', 'stage', 'title', 'source', 'bytes', 'sha256']} |
                {'seconds': duration, 'poster': poster})
(folder / 'manifest.json').write_text(json.dumps({'workspace': 'final', 'revision': doc['revision'], 'videos': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Built main review snapshot:', len(rows), 'videos')
