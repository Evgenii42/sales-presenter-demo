const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const code=fs.readFileSync('outputs/eco-bunino-hugo/static/selected-next-media.js','utf8'),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function harness(fetch){const revoked=[],events={},connection=new EventTarget(),ctx={navigator:{connection},URL:{createObjectURL:()=>`blob:${Math.random()}`,revokeObjectURL:u=>revoked.push(u)},Blob,AbortController,setTimeout,clearTimeout,fetch,addEventListener:(n,f)=>events[n]=f};ctx.window=ctx;vm.runInNewContext(code,ctx);return{pool:ctx.PresenterSelectedNextMedia,connection,revoked,events};}
const descriptor=(path='media/editor/a.webm',workspace='final',ref='main',revision='rev1')=>({path,workspace,ref,revision});
(async()=>{
 let calls=0;const h=harness(async()=>{calls++;return new Response(new Uint8Array(1024),{headers:{'Content-Type':'video/webm'}})}),p=h.pool;
 p.plan(descriptor());await sleep(300);assert.equal(calls,1);assert.equal(p.snapshot().retainedBytes,1024);
 const node={isConnected:true},src=p.acquire(descriptor(),node);assert.match(src,/^blob:/);assert.equal(p.acquire(descriptor(),node),src);
 h.events.pagehide({persisted:true});assert.equal(h.revoked.length,0);assert.equal(p.acquire(descriptor(),node),src,'BFCache preserves current player URL');p.plan(descriptor('media/editor/paused.webm'));await sleep(300);assert.equal(calls,1,'no speculation while page is frozen');h.events.pageshow({persisted:true});assert.equal(p.acquire(descriptor(),node),src);
 assert.equal(p.acquire(descriptor('media/editor/a.webm','nikitas'),{isConnected:true}),undefined);
 assert.equal(p.acquire(descriptor('media/editor/a.webm','final','main','rev2'),{isConnected:true}),undefined);
 p.plan(descriptor('media/editor/b.webm'));await sleep(300);assert.equal(p.snapshot().entries,2);assert.equal(h.revoked.length,0);
 p.plan();assert.equal(h.revoked.length,1);assert.equal(p.acquire(descriptor(),node),src,'changing route cannot revoke current player');
 node.isConnected=false;p.sweep();assert.equal(p.snapshot().retainedBytes,0);assert.equal(h.revoked.length,2);
 assert.equal(p.acquire(descriptor('media/editor/a.webm','nikitas'),{isConnected:true}),undefined);
 p.plan(descriptor());p.plan(descriptor('media/editor/b.webm'));await sleep(300);assert.equal(calls,3,'debounce only starts last chosen file');
 h.connection.saveData=true;h.connection.dispatchEvent(new Event('change'));assert.equal(p.snapshot().entries,0);p.plan(descriptor());await sleep(300);assert.equal(calls,3);
 h.connection.saveData=false;h.connection.effectiveType='3g';p.plan(descriptor());await sleep(300);assert.equal(calls,3);
 assert.equal(p.valid(descriptor('../media/x.webm')),false);assert.equal(p.valid(descriptor('media/../x.webm')),false);
 h.events.pagehide();assert.equal(p.snapshot().retainedBytes,0);
 const big=harness(async()=>new Response(new Uint8Array(9*1024*1024)));big.pool.plan(descriptor());await sleep(350);assert.equal(big.pool.snapshot().entries,0);big.pool.dispose();
 let signal;const pending=harness((url,options)=>new Promise((resolve,reject)=>{signal=options.signal;signal.addEventListener('abort',()=>reject(Object.assign(Error('aborted'),{name:'AbortError'})));}));pending.pool.plan(descriptor());await sleep(300);pending.pool.plan(descriptor('media/editor/c.webm'));assert.equal(signal.aborted,true);pending.pool.dispose();
 const errors=harness(async()=>{throw Error('offline')});errors.pool.plan(descriptor());await sleep(300);assert.equal(errors.pool.snapshot().errors,1);assert.equal(errors.pool.acquire(descriptor(),{isConnected:true}),undefined);errors.pool.dispose();
 const count=harness(async()=>new Response(new Uint8Array(10)));for(const name of ['a','b']){const d=descriptor('media/editor/'+name+'.webm');count.pool.plan(d);await sleep(300);count.pool.acquire(d,{isConnected:true});}count.pool.plan(descriptor('media/editor/c.webm'));await sleep(300);assert.equal(count.pool.snapshot().entries,2);assert.equal(count.pool.snapshot().requests,2);count.pool.dispose();
 const cap=harness(async()=>new Response(new Uint8Array(8*1024*1024)));cap.pool.plan(descriptor());await sleep(350);const n={isConnected:true};cap.pool.acquire(descriptor(),n);cap.pool.plan(descriptor('media/editor/b.webm'));await sleep(350);const m={isConnected:true};cap.pool.acquire(descriptor('media/editor/b.webm'),m);cap.pool.plan(descriptor('media/editor/c.webm'));await sleep(350);assert.equal(cap.pool.snapshot().requests,2);assert.equal(cap.pool.snapshot().retainedBytes,16*1024*1024);cap.pool.dispose();
 const mp4=harness(async()=>new Response(new Uint8Array(1024))),mp4desc=descriptor('media/stage9/compatible.mp4');assert(mp4.pool.valid(mp4desc));mp4.pool.plan(mp4desc);await sleep(300);assert.equal(mp4.pool.snapshot().entries,1);assert(mp4.pool.acquire(mp4desc,{isConnected:true}));assert.equal(mp4.pool.packet(mp4desc).blob.type,'video/mp4');mp4.pool.dispose();
 console.log('Selected next media: route cancellation, leases, isolation, saver, errors, byte cap, MP4 and cleanup passed.');
})().catch(e=>{console.error(e);process.exitCode=1});
