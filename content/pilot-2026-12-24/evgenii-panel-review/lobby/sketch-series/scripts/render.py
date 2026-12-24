import argparse, base64, json, mimetypes, os, shutil, subprocess as sp, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, Error

def tool(name):
    for p in (os.getenv(name.upper()),shutil.which(name),'/Applications/Shutter Encoder.app/Contents/app/Library/'+name):
        if p and Path(p).is_file(): return p
    raise SystemExit('Не найден '+name)

def main():
    parser=argparse.ArgumentParser(description='Ролик из фотографий с белыми рисунками')
    parser.add_argument('plan',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    out=args.out.resolve()
    if out.suffix.lower()!='.webm' or out.exists():raise SystemExit('Укажите новое имя с расширением .webm')
    ff,probe=tool('ffmpeg'),tool('ffprobe')
    def url(file):
        p=args.plan.parent/file
        return 'data:'+(mimetypes.guess_type(p)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode()
    f=json.loads(args.plan.read_text(encoding='utf-8'))
    w,h=f.setdefault('width',1280),f.setdefault('height',622)
    if any(type(x)!=int or x<2 or x%2 for x in (w,h)) or not f['scenes']:raise ValueError('Нужны четные размеры и хотя бы одна сцена')
    if f.get('font'):f['font']=url(f['font'])
    total=0
    for scene in f['scenes']:
        scene['src']=url(scene['src'])
        labels=scene.get('labels',[])
        last=max([l.get('start',i*2.52+.26)+2.26 for i,l in enumerate(labels)]+[0])
        dur=scene.get('duration',max(3,last,max([a.get('start',0)+a.get('duration',2.3) for a in scene.get('art',[])]+[0])))
        if dur<max(.8,last-.85):raise ValueError('Увеличьте длительность сцены для чтения плашек')
        scene['frames']=round(dur*25)
        total+=scene['frames']
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp,sync_playwright() as pw:
        file=Path(tmp)/'video.webm'
        try:b=pw.chromium.launch(channel='chrome',headless=True)
        except Error:b=pw.chromium.launch(headless=True)
        page=b.new_page()
        page.add_script_tag(path=str(Path(__file__).resolve().parents[1]/'assets/render.js'))
        page.evaluate('f=>init(f)',f)
        for n,s in enumerate(f['scenes']):page.evaluate('n=>render(n,film.scenes[n].frames-1)',n)
        cmd=[ff,'-v','error','-f','image2pipe','-vcodec','mjpeg','-framerate','25','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an','-c:v','libvpx-vp9','-row-mt','1','-threads','6','-cpu-used','4','-crf','29','-b:v','0','-f','webm',str(file)]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for n,s in enumerate(f['scenes']):
                for j in range(s['frames']):
                    proc.stdin.write(base64.b64decode(page.evaluate('([n,j])=>render(n,j)',[n,j])))
        b.close()
        if proc.returncode:raise SystemExit('Ошибка кодирования')
        meta=json.loads(sp.check_output([probe,'-v','error','-count_frames','-show_streams','-show_format','-of','json',file]))
        v,=meta['streams']
        if 'webm' not in meta['format']['format_name'] or (v['codec_name'],v['width'],v['height'],int(v['nb_read_frames']),v['pix_fmt'])!=('vp9',w,h,total,'yuv420p'):raise ValueError('Проверка WebM не пройдена')
        sp.run([ff,'-v','error','-xerror','-i',file,'-f','null','-'],check=True)
        os.link(file,out)
        print(f'Готово — {out}, {total/25:.2f} с, {w} × {h}, VP9')
if __name__=='__main__':main()
