"""Apply the sampling example from T-tech's model card; keep the writing task fixed."""
import json
from n8n_editorial import LAB,read,save
from local_v9 import server,call
from structured_local import writer_schema
from research_v4 import WRITER_SYSTEM
from voice_v7 import DIRECT
from minimal_v6 import check

ROOT=LAB/'iterations/v11/author-settings'
def main():
    dest=ROOT/'writer.json'
    if dest.exists():return
    bs=read(LAB/'iterations/v7/validation-briefs.json')['briefs'];answers=[]
    save(ROOT/'protocol.json',{'source':'https://huggingface.co/t-tech/T-lite-it-2.1-GGUF','change':'temperature0.6 + presence_penalty1.0 as shown in author quickstart, compared with temperature0.7 and default penalty','unchanged':'DIRECT prompt, one case, same schema, seed11, Q6_K, limits and N briefs','causality':'Two sampling parameters change together; do not attribute improvement to one parameter','scope':'N development, no new acceptance'})
    with server(LAB/'iterations/v11/local-runtime.json',ROOT):
        for b in bs:
            prompt=DIRECT+'\nРовно одно задание:\n'+json.dumps([{'id':b['id'],'brief':b['brief']}],ensure_ascii=False)
            r=call(prompt,ROOT/f'raw/{b["id"]}',system=WRITER_SYSTEM,temperature=0.6,seed=11,max_tokens=1500,schema=writer_schema(b),model_label='T-lite-it-2.1 Q6_K local',transport='native',presence_penalty=1.0)
            answers.extend(r['answers'])
    checks=check(answers,bs);save(dest,{'generator':'T-lite-it-2.1 Q6_K local','profile':'author quickstart sampling','answers':answers,'formal_checks':checks});print('T-lite author settings formal',sum(c['passed'] for c in checks),'/6',flush=True)

if __name__=='__main__':main()
