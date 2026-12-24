"""Rebuild derivatives into a new output directory; never replace the frozen files."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit('Usage: python reencode.py NEW_OUTPUT_DIRECTORY')
root = Path(__file__).resolve().parents[3]
output = Path(sys.argv[1]).resolve()
output.mkdir(parents=True, exist_ok=True)
rows = json.loads(Path(__file__).with_name('release.json').read_text(encoding='utf-8'))
for row in rows:
    source = (root / row['originalPath']).resolve()
    assert source.is_relative_to(root)
    assert hashlib.sha256(source.read_bytes()).hexdigest() == row['originalSha256']
    destination = output / row['file']
    assert not destination.exists(), 'Choose a new immutable output version'
    subprocess.run([os.environ.get('FFMPEG_BIN', 'ffmpeg'), '-v', 'error', '-n', '-i', str(source),
                    '-map', '0:v:0', '-map', '0:a?', '-c:v', 'libvpx-vp9', '-b:v', '0',
                    '-crf', str(row['crf']), '-cpu-used', '4', '-row-mt', '1', '-threads', '3',
                    '-c:a', 'copy', str(destination)], check=True)
    print(row['scene'], destination.stat().st_size, hashlib.sha256(destination.read_bytes()).hexdigest())
