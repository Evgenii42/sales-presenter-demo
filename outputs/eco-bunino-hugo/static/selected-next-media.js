/* One selected successor, never a library scan. Completed blobs are leased to DOM nodes. */
(()=>{
 'use strict';
 const MAX_FILE=8*1024*1024,MAX_BYTES=16*1024*1024,entries=new Map(),leases=new Map(),failed=new Set();
 let desired,job,timer,scope='',disposed=false,canFetch=true;
 const stats={requests:0,bytes:0,hits:0,received:0,errors:0,cancelled:0,peakBytes:0};
 const retained=()=>[...entries.values()].reduce((n,e)=>n+e.size,0);
 const allowed=()=>{const c=navigator.connection;return !c?.saveData&&!['slow-2g','2g','3g'].includes(c?.effectiveType)&&!disposed;};
 const key=d=>JSON.stringify([d.workspace,d.ref,d.revision,d.path]);
 function valid(d){return d&&typeof d.workspace==='string'&&typeof d.revision==='string'&&d.revision.length>0&&typeof d.ref==='string'&&/^(main|codex\/edit\/[a-z0-9-]+|[a-f0-9]{40})$/.test(d.ref)&&/^media\/(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_.-]+\.(webm|mp4|webp|png|jpg|jpeg)$/i.test(d.path)&&!d.path.split('/').includes('..');}
 function url(d){return /^media\/editor\//.test(d.path)&&d.ref!=='main'?'https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/'+d.ref+'/'+d.path:d.path+'?publication='+encodeURIComponent(d.workspace+':'+d.revision);}
 function drop(k){const e=entries.get(k);if(!e||e.users)return;URL.revokeObjectURL(e.url);entries.delete(k);}
 function reject(k){if(failed.size>=32)failed.delete(failed.values().next().value);failed.add(k);}
 function sweep(){for(const[node,k]of leases)if(!node.isConnected){leases.delete(node);const e=entries.get(k);if(e)e.users--;}
  for(const[k,e]of entries)if(!e.users&&k!==(desired&&key(desired)))drop(k);
 }
 function cancel(){clearTimeout(timer);timer=undefined;if(job){job.controller.abort();job=undefined;stats.cancelled++;}}
 function plan(d,{fetch:fetchAllowed=true}={}){
  const changedOwner=canFetch!==fetchAllowed;canFetch=fetchAllowed;
  d=valid(d)&&allowed()&&(d.ref==='main'||/^[a-f0-9]{40}$/i.test(d.ref))?d:undefined;
  const nextScope=d?JSON.stringify([d.workspace,d.ref,d.revision]):scope;
  if(d&&nextScope!==scope){scope=nextScope;cancel();desired=undefined;failed.clear();for(const k of entries.keys())drop(k);}
  if((d&&key(d))===(desired&&key(desired))&&!changedOwner){sweep();return;}
  cancel();desired=d;sweep();if(!d||entries.has(key(d))||failed.has(key(d)))return;
  if(canFetch)timer=setTimeout(()=>warm(d),250);
 }
 async function warm(d){
  timer=undefined;sweep();if(!canFetch||!allowed()||desired!==d||entries.size>=2||retained()+MAX_FILE>MAX_BYTES)return;
  const current={controller:new AbortController()};job=current;
  try{
   stats.requests++;
   const response=await fetch(url(d),{cache:'force-cache',credentials:'omit',priority:'low',signal:current.controller.signal});
   if(!response.ok||!response.body)throw Error('Prefetch HTTP '+response.status);
   const type=response.headers.get('Content-Type')||'';if(type&&!/^(video\/|image\/|application\/octet-stream)/i.test(type)){await response.body.cancel();throw Error('Prefetch media type');}
   if(Number(response.headers.get('Content-Length'))>MAX_FILE){reject(key(d));await response.body.cancel();return;}
   const reader=response.body.getReader(),chunks=[];let size=0;
   try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;stats.bytes+=value.byteLength;if(size>MAX_FILE){reject(key(d));await reader.cancel();return;}chunks.push(value);}}
   finally{reader.releaseLock();}
   if(job!==current||desired!==d||!size||!allowed())return;
   const blob=new Blob(chunks,{type:response.headers.get('Content-Type')||(/\.webm$/i.test(d.path)?'video/webm':/\.mp4$/i.test(d.path)?'video/mp4':'image/webp')});
   entries.set(key(d),{blob,url:URL.createObjectURL(blob),size,users:0});stats.peakBytes=Math.max(stats.peakBytes,retained());
   if(typeof CustomEvent==='function')window.dispatchEvent?.(new CustomEvent('presenter:selected-next-ready'));
  }catch(error){if(error.name!=='AbortError')stats.errors++;}
  finally{if(job===current)job=undefined;}
 }
 function packet(d){
  if(!valid(d)||!desired||key(d)!==key(desired)||failed.has(key(d)))return;
  const entry=entries.get(key(d));return entry?{descriptor:d,blob:entry.blob}:undefined;
 }
 function adopt(d,blob){
  if(!valid(d)||!allowed()||!desired||key(d)!==key(desired)||failed.has(key(d))||!(blob instanceof Blob)||!blob.size||blob.size>MAX_FILE||blob.type&&!/^(video\/|image\/|application\/octet-stream)/i.test(blob.type))return false;
  if(entries.has(key(d)))return true;
  sweep();if(entries.size>=2||retained()+blob.size>MAX_BYTES)return false;
  entries.set(key(d),{blob,url:URL.createObjectURL(blob),size:blob.size,users:0});stats.received++;stats.peakBytes=Math.max(stats.peakBytes,retained());return true;
 }
 function select(nav,resolve){
  if(!nav?.next?.id)return;
  const index=nav.slides?.findIndex(s=>s.id===nav.current)??-1;
  let future=index>=0?nav.slides.slice(index+1):[];
  if(future[0]?.id!==nav.next.id)future=[nav.next];
  let immediate;
  for(const [i,item]of future.slice(0,12).entries()){
   const candidate=resolve(item.id);if(!candidate)return;
   if(i===0&&candidate.eligible)immediate=candidate;
   if(candidate.video)return candidate.eligible?candidate:undefined;
  }
  return immediate;
 }
 function acquire(d,node){
  if(!valid(d))return;const k=key(d),old=leases.get(node);
  if(old===k)return entries.get(k)?.url;
  if(old){const e=entries.get(old);if(e)e.users--;leases.delete(node);}
  const e=entries.get(k);if(!e||failed.has(k))return;e.users++;leases.set(node,k);stats.hits++;
  node.addEventListener?.('error',()=>{if(leases.get(node)!==k)return;leases.delete(node);e.users--;reject(k);drop(k);if(node.getAttribute('src')===e.url)node.setAttribute('src',url(d));},{once:true});
  return e.url;
 }
 function dispose(){disposed=true;cancel();desired=undefined;leases.clear();for(const e of entries.values())URL.revokeObjectURL(e.url);entries.clear();}
 navigator.connection?.addEventListener('change',()=>{if(!allowed())plan();});
 addEventListener('pagehide',event=>{if(!event?.persisted){dispose();return;}disposed=true;cancel();desired=undefined;sweep();});
 addEventListener('pageshow',()=>{disposed=false;});
 window.PresenterSelectedNextMedia={plan,acquire,sweep,dispose,url,valid,packet,adopt,select,snapshot:()=>({...stats,entries:entries.size,retainedBytes:retained(),inflight:!!job,desired:desired?.path,limits:{files:2,bytes:MAX_BYTES,fileBytes:MAX_FILE,concurrency:1}})};
})();
