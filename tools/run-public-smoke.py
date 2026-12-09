"""Read-only public QA with the existing Git credential, not stored in a browser/file."""
import base64, os, pathlib, subprocess

root = pathlib.Path(__file__).resolve().parents[1]
env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
result = subprocess.run(['git', 'credential', 'fill'],
    input='protocol=https\nhost=github.com\npath=Evgenii42/sales-presenter-demo.git\n\n',
    text=True, capture_output=True, env=env, cwd=root, timeout=20)
if result.returncode:
    raise SystemExit('Existing Git credential unavailable; no public test performed.')
values = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
env['PRESENTER_QA_READ_AUTH'] = 'Basic ' + base64.b64encode(
    (values.get('username', 'git') + ':' + values['password']).encode()).decode()
raise SystemExit(subprocess.run(['node', 'tests/team-public.cjs'], cwd=root, env=env).returncode)
