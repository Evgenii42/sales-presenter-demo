"""Read public response metadata only. No cookies or access credentials."""
import json, urllib.request, urllib.error
from pathlib import Path
result=[]
for url in ['https://samolet.ru/', 'https://samolet.ru/company/']:
    try:
        request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'},method='HEAD')
        with urllib.request.urlopen(request,timeout=25) as response:
            result.append({'url':url,'status':response.status,'finalUrl':response.url,'xFrameOptions':response.headers.get('X-Frame-Options'),'contentSecurityPolicy':response.headers.get('Content-Security-Policy')})
    except Exception as error:
        result.append({'url':url,'error':str(error)})
path=Path(__file__).with_name('embedding-response.json');path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,ensure_ascii=False))
