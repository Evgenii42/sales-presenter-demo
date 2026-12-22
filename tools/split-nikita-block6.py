"""Split the owner's six MP4 masters into independent native-size WebM scenes.

No publication or authored-document changes. Inputs are 01.mp4 through 06.mp4
in --sources (opening, children, active, parents, dog, quiet).
"""
import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import subprocess
import video_ffmpeg as video

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROUPS = [
    ('01', ['B06'], [0, 251], ['Вечер рядом с домом']),
    ('02', [f'S61.{i}' for i in range(1, 7)], [0, 189, 441, 630, 819, 1008, 1197],
     ['Качели и отдых под перголой', 'Канатная паутина и горки', 'Игры с мячом во дворе', 'Прогулки и игры всей семьей', 'Игровой парк «Зоополис»', 'Двор без машин и вечернее освещение']),
    ('03', [f'S62.{i}' for i in range(1, 5)], [0, 189, 315, 441, 567],
     ['Разминка рядом с домом', 'Прогулка или поездка на самокате', 'Лесной маршрут выходного', 'Совместное катание на льду']),
    ('04', ['S63.1', 'S63.2'], [0, 252, 378], ['Прогулка и отдых в тени', 'Разговор и партия в шахматы']),
    ('05', ['S64.1', 'S64.2', 'S64.3'], [0, 126, 252, 441], ['Занятия с собакой', 'Длинная прогулка по лесу', 'Все для питомца рядом с домом']),
    ('06', ['S65.1', 'S65.2'], [0, 126, 252], ['Тихое место с книгой', 'Вечер в своем ритме']),
]


def render(job):
    source, scene, start, end, title, source_hash, streams = job
    target = ROOT / 'media/editor' / f'nikita-b6-r02-{scene.lower().replace(".", "-")}.webm'
    target.parent.mkdir(parents=True, exist_ok=True)
    args = [video.binary('ffmpeg'), '-v', 'error', '-n', '-threads', '1', '-i', str(source),
            '-map', '0:v:0', '-map', '0:a?', '-vf', f'trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS',
            '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '28', '-cpu-used', '3', '-row-mt', '1', '-threads', '2', '-pix_fmt', 'yuv420p']
    audio = any(s['codec_type'] == 'audio' for s in streams)
    if audio:
        args += ['-af', f'atrim=start={start/25}:end={end/25},asetpts=PTS-STARTPTS', '-c:a', 'libopus', '-b:a', '160k']
    subprocess.run(args + [str(target)], check=True)
    digest = video.sha(target)
    final = target.with_name(target.stem + '-' + digest[:12] + '.webm')
    if final.exists():
        raise ValueError(f'Existing output: {final}')
    target.rename(final)
    info = video.probe(final, count=True)
    stream = next(s for s in info['streams'] if s['codec_type'] == 'video')
    assert int(stream['nb_read_frames']) == end-start
    assert any(s['codec_type'] == 'audio' for s in info['streams']) == audio
    subprocess.run([video.binary('ffmpeg'), '-v', 'error', '-i', str(final), '-f', 'null', '-'], check=True)
    print(scene, end-start, final.stat().st_size, flush=True)
    return {'scene': scene, 'title': title, 'source': source.name, 'sourceSha256': source_hash,
            'inFrame': start, 'outFrame': end, 'frames': end-start, 'fps': 25,
            'width': stream['width'], 'height': stream['height'], 'hasAudio': audio,
            'src': final.relative_to(ROOT).as_posix(), 'sha256': digest, 'bytes': final.stat().st_size}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources', type=pathlib.Path, required=True)
    options = p.parse_args()
    jobs = []
    for name, scenes, boundaries, titles in GROUPS:
        source = options.sources / (name + '.mp4')
        streams = video.probe(source)['streams']
        stream = next(s for s in streams if s['codec_type'] == 'video')
        assert stream['avg_frame_rate'] == '25/1'
        assert int(stream['nb_frames']) == boundaries[-1]
        for i, (scene, title) in enumerate(zip(scenes, titles)):
            # Ten crossfade frames show the preceding photo at each joined cut.
            # Drop this transition only; all holds, labels and arrows stay intact.
            start = boundaries[i] + (10 if i else 0)
            jobs.append((source, scene, start, boundaries[i+1], title, video.sha(source), streams))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        clips = list(pool.map(render, jobs))
    video.save(ROOT/'content/meeting-2026-12-22/nikita-b6-parts/manifest.json', {
        'version': 2, 'source': 'Owner attachment: Эко Бунино — весь блок 6.zip',
        'transitionFramesRemovedAtEachJoin': 10, 'nativeSizePreserved': True, 'clips': clips})
