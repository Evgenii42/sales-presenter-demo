const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const code=fs.readFileSync('outputs/eco-bunino-hugo/static/selected-next-media.js','utf8'),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function harness(fetch){const revoked=[],events={},connection=new EventTarget(),ctx={navigator:{connection},URL:{createObjectURL:()=>`blob:${Math.random()}`,revokeObjectURL:u=>revoked.push(u)},Blob,AbortController,setTimeout,clearTimeout,fetch,addEventListener:(n,f)=>events[n]=f};ctx.window=ctx;vm.runInNewContext(code,ctx);return{pool:ctx.PresenterSelectedNextMedia,connection,revoked,events};}
const d=(path='media/editor/a.webm',revision='rev')=>({workspace:'final',ref:'main',revision,path});
(async()=>{
 let managerRequests=0,clientRequests=0;const m=harness(async()=>{managerRequests++;return new Response(new Uint8Array(1024),{headers:{'Content-Type':'video/webm'}})}),c=harness(async()=>{clientRequests++;throw Error('Client must not speculate')});
 const next=d();m.pool.plan(next);c.pool.plan(next,{fetch:false});await sleep(300);assert.equal(managerRequests,1);assert.equal(clientRequests,0);
 const packet=m.pool.packet(next);assert.equal(packet.blob.size,1024);assert.equal(c.pool.adopt({...next,revision:'old'},packet.blob),false);assert.equal(c.pool.adopt(d('media/editor/other.webm'),packet.blob),false);
 assert.equal(c.pool.adopt(next,new Blob([new Uint8Array(9*1024*1024)])),false);assert.equal(c.pool.adopt(next,new Blob(['bad'],{type:'text/html'})),false);
 assert.equal(c.pool.adopt(next,packet.blob),true);assert.equal(c.pool.adopt(next,packet.blob),true);assert.equal(c.pool.snapshot().received,1);assert.equal(c.pool.snapshot().entries,1);
 const node={isConnected:true},src=c.pool.acquire(next,node);assert.match(src,/^blob:/);c.pool.plan(d('media/editor/b.webm'),{fetch:false});assert.equal(c.revoked.length,0);assert.equal(c.pool.adopt(next,packet.blob),false);
 assert.equal(c.pool.adopt(d('media/editor/b.webm'),new Blob([new Uint8Array(1024)])),true);assert.equal(c.pool.snapshot().entries,2);
 c.events.pagehide({persisted:true});assert.equal(c.revoked.length,1);assert.equal(c.pool.acquire(next,node),src);assert.equal(c.pool.adopt(d('media/editor/b.webm'),packet.blob),false);c.events.pageshow({persisted:true});
 c.connection.saveData=true;c.connection.dispatchEvent(new Event('change'));assert.equal(c.pool.adopt(next,packet.blob),false);assert.equal(c.pool.snapshot().requests,0);
 const nav={current:'start',next:{id:'intro'},slides:[{id:'start'},{id:'intro'},{id:'movie'},{id:'other'}]},resolve=id=>({path:id,video:id==='movie',eligible:true});
 assert.equal(m.pool.select(nav,resolve).path,'movie');assert.equal(m.pool.select({...nav,next:null},resolve),undefined);
 assert.equal(m.pool.select({...nav,next:{id:'cross-stage'}},resolve).path,'cross-stage','cross-stage Next does not scan old stage');
 assert.equal(m.pool.select(nav,id=>id==='intro'?undefined:resolve(id)),undefined,'unresolved frame stops lookup');
 assert.equal(m.pool.select(nav,id=>({...resolve(id),eligible:id!=='movie'})),undefined,'do not skip an ineligible first movie for another branch');
 const long={current:'start',next:{id:'i0'},slides:[{id:'start'},...Array.from({length:20},(_,i)=>({id:'i'+i}))]};let scans=0;m.pool.select(long,id=>{scans++;return{path:id,eligible:true,video:false}});assert.equal(scans,12);
 let oversizedRequests=0;const oversized=harness(async()=>{oversizedRequests++;return new Response(new Uint8Array(1),{headers:{'Content-Length':String(9*1024*1024)}})});oversized.pool.plan(next);await sleep(300);oversized.pool.plan(next,{fetch:false});oversized.pool.plan(next);await sleep(300);assert.equal(oversizedRequests,1,'known oversized files are not retried through prologue readiness changes');oversized.pool.dispose();
 m.pool.dispose();c.pool.dispose();console.log('Selected next sharing: one downloader, stale/type/size/lease/BFCache/saver guards and selected-video lookahead passed.');
})().catch(e=>{console.error(e);process.exitCode=1});
