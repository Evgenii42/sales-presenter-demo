"""Bounded calls to the installed native Resolve MCP, with atomic request receipts."""
import argparse, json, os, pathlib, queue, subprocess, threading, time, tempfile, zipfile

parser=argparse.ArgumentParser()
parser.add_argument('requests',type=pathlib.Path)
parser.add_argument('output',type=pathlib.Path)
args=parser.parse_args()
requests=json.loads(args.requests.read_text(encoding='utf-8'))
args.output.parent.mkdir(exist_ok=True,parents=True)
assert not args.output.exists(), 'Inspect previous receipt instead of repeating mutations'
native=pathlib.Path('C:/Program Files/Blackmagic Design/DaVinci Resolve')
# Use Blackmagic's shipped transport: it initializes the binary with its native
# handshake and bounds initialization to 30 seconds. No downloaded dependency.
bridge=pathlib.Path(tempfile.gettempdir())/'samolet-resolve-native-transport'
bridge.mkdir(exist_ok=True)
with zipfile.ZipFile(native/'DaVinciResolve.mcpb') as package:
    (bridge/'server.mjs').write_bytes(package.read('server/index.js'))
proc=subprocess.Popen(['node',str(bridge/'server.mjs')],env={**os.environ,'RESOLVE_MCP_PATH':str(native/'ResolveMCP.exe')},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',creationflags=subprocess.CREATE_NO_WINDOW)
messages=queue.Queue();sequence=0;rows=[];diagnostics=[]

def reader():
    for line in proc.stdout:
        try:messages.put(json.loads(line))
        except ValueError:pass

threading.Thread(target=reader,daemon=True).start()
def read_errors():
    for line in proc.stderr:
        diagnostics.append(line.rstrip())
threading.Thread(target=read_errors,daemon=True).start()

def rpc(method,params):
    global sequence
    sequence+=1
    proc.stdin.write(json.dumps({'jsonrpc':'2.0','id':sequence,'method':method,'params':params})+'\n');proc.stdin.flush()
    deadline=time.monotonic()+70
    while time.monotonic()<deadline:
        message=messages.get(timeout=max(1,deadline-time.monotonic()))
        if message.get('id')==sequence:return message
    raise TimeoutError(method)

try:
    init=rpc('initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'Samolet-stage-four','version':'1'}})
    assert 'error' not in init,init
    proc.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n');proc.stdin.flush()
    for request in requests:
        response=rpc('tools/call',request);rows.append({'request':request,'response':response})
        temp=args.output.with_suffix('.tmp');temp.write_text(json.dumps({'calls':rows},ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(args.output)
        assert 'error' not in response,response
        result=response['result'];assert not result.get('isError'),result
        for item in result.get('content',[]):
            if item.get('type')=='text':
                try:payload=json.loads(item.get('text',''))
                except ValueError:continue
                assert not (isinstance(payload,dict) and payload.get('error')),payload
        print(json.dumps({'tool':request['name'],'isError':bool(result.get('isError')),'receipt':str(args.output)},ensure_ascii=False),flush=True)
except Exception:
    args.output.with_suffix('.diagnostic.txt').write_text('\n'.join(diagnostics[-80:]),encoding='utf-8')
    raise
finally:
    proc.terminate()
