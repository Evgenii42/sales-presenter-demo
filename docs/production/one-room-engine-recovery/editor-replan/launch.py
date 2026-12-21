"""Static checks by default. Launch only the phase covered by the new root grant."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / 'Project/CoatHook.uproject'
EDITOR = Path('C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe')
RUN = HERE / 'run'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_inputs():
    manifest = json.loads((HERE/'inputs.json').read_text('utf8'))
    for item in manifest['files']:
        path = HERE.parent/item['path']
        if sha(path) != item['sha256']:
            raise ValueError(f'Input changed: {path}')
    if not EDITOR.is_file():
        raise FileNotFoundError(EDITOR)
    return manifest

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage',choices=['build','render'],required=True)
    parser.add_argument('--execute',action='store_true')
    args = parser.parse_args()
    manifest = validate_inputs()
    stage = args.stage
    script = HERE/('build.py' if stage == 'build' else 'reload_and_render.py')
    argv = [EDITOR.as_posix(),PROJECT.as_posix(),'-unattended','-RenderOffscreen',
            '-NoTextureStreaming','-NoSound','-ExecutePythonScript='+script.as_posix(),
            '-abslog='+(RUN/(stage+'.log')).as_posix()]
    if not args.execute:
        print(json.dumps(dict(stage=stage,argv=argv,inputs=len(manifest['files']),started=False),ensure_ascii=False))
        return
    if stage == 'build' and (RUN.exists() or (PROJECT.parent/'Content/CoatHookS3Close').exists()):
        raise RuntimeError('Existing run; reconcile before dispatch')
    if stage == 'render' and (not (RUN/'build.json').is_file() or (RUN/'frames').exists()):
        raise RuntimeError('Check build receipt and previous render state')
    RUN.mkdir(exist_ok=True)
    with (RUN/(stage+'-dispatch.json')).open('x',encoding='utf8') as fp:
        json.dump(dict(argv=argv,risk='coat-hook',inputs_sha256=sha(HERE/'inputs.json')),fp,indent=2)
    result = subprocess.run(argv,cwd=HERE,check=False)
    (RUN/(stage+'-exit.json')).write_text(json.dumps({'exit_code':result.returncode}),'utf8')
    result.check_returncode()
    if stage=='build':
        receipt=json.loads((RUN/'build.json').read_text('utf8'))
        assert receipt['frames']==61 and len(receipt['actors'])==9
        return
    json.loads((RUN/'reload.json').read_text('utf8'))
    native=json.loads((RUN/'frames/native-receipt.json').read_text('utf8'))
    assert native['callback_success'] and native['fps']==25 and native['frame_count']==61
    assert native['files']==[f'{i:04d}.png' for i in range(61)]

if __name__=='__main__':
    main()

