"""Trim actual existing material and retain the original construction animation."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'content/pilot-2026-12-24/evgenii-panel-review'
OUT = PACK / 'montage'
FF = 'C:/Users/ZEA/Documents/Codex/2026-12-11/emtalk-article-media/work/tools/ffmpeg.exe'


def src(sid):
    d = json.loads(subprocess.check_output(['git', 'show', '993b3af:workspaces/evgeniiz/presentation-edits.json'], cwd=ROOT))
    v = next(v for k, v in d['scenes'].items() if k.startswith('[') and json.loads(k)[1] == sid and json.loads(k)[4] == 0)
    name = v['images']['hero']['src']
    p = ROOT / 'outputs/eco-bunino-hugo/static' / name
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(subprocess.check_output(['git', 'show', '993b3af:' + name], cwd=ROOT))
    return p


def render(name, inputs, filters):
    dst = OUT / (name + '.webm')
    if dst.exists():
        raise RuntimeError('Immutable output exists: ' + name)
    cmd = [FF, '-hide_banner', '-v', 'error', '-n']
    for p in inputs:
        cmd += ['-i', str(p)]
    cmd += ['-filter_complex_threads', '2', '-filter_complex', filters, '-map', '[v]', '-an', '-c:v', 'libvpx-vp9', '-crf', '31', '-b:v', '0', '-deadline', 'realtime', '-cpu-used', '7', '-threads', '4', '-row-mt', '1', '-pix_fmt', 'yuv420p', str(dst)]
    subprocess.run(cmd, check=True)
    print(name, dst.stat().st_size)


def main():
    OUT.mkdir(exist_ok=True)
    render('b06-clean-opening-r01', [src('B06')], '[0:v]trim=start_frame=42,setpts=PTS-STARTPTS[v]')
    render('t02-2-routes-only-r01', [src('T02.2')], '[0:v]trim=end_frame=474,setpts=PTS-STARTPTS[v]')
    # Crop credits only on the three city photographs. Metro maps are untouched.
    # The complete original author/license list remains accessible in credits.html.
    render('t01-2-routes-only-r01', [src('T01.2')],
           '[0:v]split=3[a][b][c];[a]trim=end_frame=186,setpts=PTS-STARTPTS[a1];'
           '[b]trim=start_frame=186:end_frame=505,setpts=PTS-STARTPTS,crop=iw:ih-24:0:0,scale=1280:622:force_original_aspect_ratio=increase,crop=1280:622,setsar=1[b1];'
           '[c]trim=start_frame=505:end_frame=877,setpts=PTS-STARTPTS[c1];[a1][b1][c1]concat=n=3:v=1:a=0[v]')
    render('b07-facades-views-r01', [PACK / 'lobby/architecture-facades-panel-r01.webm', src('B07'), PACK / 'lobby/architecture-views-panel-r01.webm'],
           '[0:v]fps=25,setsar=1[a];[1:v]trim=start_frame=350:end_frame=1220,setpts=PTS-STARTPTS,fps=25,scale=1600:778,setsar=1[b];'
           '[2:v]fps=25,setsar=1[c];[a][b][c]concat=n=3:v=1:a=0[v]')


if __name__ == '__main__':
    main()
