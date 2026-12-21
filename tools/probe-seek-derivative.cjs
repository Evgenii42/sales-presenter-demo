/* Fresh metadata-only loads test real local WebM random access, no presenter or mocks. */
const fs=require('fs'),http=require('http'),{chromium}=require('playwright');
(async()=>{
 const src=process.argv[2];if(!src||!fs.existsSync(src))throw Error('Provide an existing derivative relative path');
 const option=name=>{const at=process.argv.indexOf(name);return at<0?undefined:process.argv[at+1]};
 const duration=Number(option('--duration')||20),boundaries=(option('--boundaries')||'4,10,16').split(',').map(Number);
 if(!Number.isFinite(duration)||duration<2||boundaries.some(x=>!Number.isFinite(x)||x<=0||x>=duration))throw Error('Invalid duration/boundaries');
 const nearEnd=duration-1,finalFrame=Number((duration-.04).toFixed(2)),full=process.argv.includes('--chapters');
 const targets=full?[...new Set([0,...boundaries.flatMap(x=>[Number((x-.04).toFixed(2)),x,Number((x+.04).toFixed(2))]),nearEnd,finalFrame])]:[nearEnd],results=[];
 const bytes=fs.readFileSync(src),network=[];
 const server=http.createServer((req,res)=>{let start=0,end=bytes.length-1;const range=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range||'');if(range){if(range[1]){start=+range[1];if(range[2])end=Math.min(+range[2],end);}else start=Math.max(0,bytes.length-(+range[2]));}network.push({range:req.headers.range,start,end});const headers={'Content-Type':'video/webm','Accept-Ranges':'bytes','Cache-Control':'no-store','Content-Length':end-start+1};if(range)headers['Content-Range']=`bytes ${start}-${end}/${bytes.length}`;res.writeHead(range?206:200,headers);res.end(bytes.subarray(start,end+1))});
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const port=server.address().port;
 const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext();
 try{
  for(const at of targets){const p=await c.newPage(),result={target:at};results.push(result);await p.setContent('<video muted playsinline preload="metadata"></video>');
   await p.evaluate(url=>{const v=document.querySelector('video');window.probeEvents=[];for(const type of ['loadedmetadata','loadeddata','seeking','seeked','error','emptied','ended'])v.addEventListener(type,()=>window.probeEvents.push({at:Date.now(),type,time:v.currentTime,readyState:v.readyState,error:v.error?{code:v.error.code,message:v.error.message}:null}));v.src=url;},'http://127.0.0.1:'+port+'/real-derivative.webm?cold='+Date.now()+'-'+at);
   try{
    await p.waitForFunction(()=>document.querySelector('video').readyState>=2,null,{timeout:15000});
    result.metadata=await p.evaluate(()=>{const v=document.querySelector('video');return {duration:v.duration,width:v.videoWidth,height:v.videoHeight}});
    if(Math.abs(result.metadata.duration-duration)>.08)throw Error('Unexpected duration '+result.metadata.duration);
    await p.evaluate(at=>document.querySelector('video').currentTime=at,at);
    await p.waitForFunction(at=>{const v=document.querySelector('video');return v.error||(!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-at)<.1)},at,{timeout:10000});
    // At the last exact frame, HTMLMediaElement.play may deliberately restart at zero.
    // Prove playback to end from duration-1; verify last frame as paused seek only.
    if(at===nearEnd&&!await p.evaluate(()=>!!document.querySelector('video').error)){await p.evaluate(()=>document.querySelector('video').play());await p.waitForFunction(()=>{const v=document.querySelector('video');return v.ended||v.error},null,{timeout:5000});}
   }catch(e){result.waitError=e.message}
   result.final=await p.evaluate(()=>{const v=document.querySelector('video');return {time:v.currentTime,duration:v.duration,seeking:v.seeking,readyState:v.readyState,ended:v.ended,error:v.error?{code:v.error.code,message:v.error.message}:null,quality:v.getVideoPlaybackQuality?.().totalVideoFrames,events:window.probeEvents}});
   result.passed=!result.waitError&&!result.final.error&&!result.final.seeking&&(at===nearEnd?result.final.ended:Math.abs(result.final.time-at)<.1);console.log(at,result.passed?'PASS':'FAIL',JSON.stringify(result.final.error));await p.close();
  }
 }finally{const name=src.split(/[\\/]/).at(-1).replace(/\.webm$/,'');const failed=results.filter(x=>!x.passed).length;fs.writeFileSync('outputs/infrastructure-films-2026-12-18/seek-encoder/'+name+'-browser-seek.json',JSON.stringify({src,expectedDuration:duration,boundaries,realByteRangeServer:true,network,fullChapterProbe:full,passed:results.filter(x=>x.passed).length,failed,exitCode:failed?1:0,results},null,2)+'\n');if(failed)process.exitCode=1;await b.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)});
