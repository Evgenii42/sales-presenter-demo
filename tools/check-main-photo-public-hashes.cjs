/* Verify the actual published movie bytes, with bounded parallel downloads. */
const fs=require('fs'),crypto=require('crypto');
(async()=>{
 const root='outputs/main-photo-closing-release-2026-12-21/';
 const plan=JSON.parse(fs.readFileSync(root+'plan.json')),pending=[...plan.newFilms],checks=[];
 async function worker(){
  while(pending.length){
   const film=pending.shift(),url='https://evgenii42.github.io/sales-presenter-demo/'+film.alias;
   try{
    const r=await fetch(url+'?verify='+plan.candidateRevision,{signal:AbortSignal.timeout(180000)});
    if(!r.ok)throw Error('HTTP '+r.status);
    const hash=crypto.createHash('sha256');let bytes=0;
    for await(const part of r.body){hash.update(part);bytes+=part.length}
    const digest=hash.digest('hex'),ok=digest===film.sha256&&bytes===film.bytes;
    checks.push({scene:film.scene,url,bytes,sha256:digest,ok});console.log(film.scene,ok,bytes);
   }catch(e){checks.push({scene:film.scene,url,ok:false,error:String(e)});console.log(film.scene,String(e))}
  }
 }
 await Promise.all([worker(),worker(),worker()]);checks.sort((a,b)=>a.scene.localeCompare(b.scene));
 const result={checkedAt:new Date().toISOString(),checks,passed:checks.length===28&&checks.every(x=>x.ok)};
 fs.writeFileSync(root+'public-media-hashes.json',JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify({checks:checks.length,passed:result.passed}));if(!result.passed)process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1});
