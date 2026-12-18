/* Ordered visits to selected DAG branches; convergence is emitted once. No session data here. */
((root,factory)=>{if(typeof module==='object'&&module.exports)module.exports=factory();else root.PresenterStorySequence=factory();})(globalThis,()=>{
 function plan(root,exit,edges,targets){
  const result=[],visited=new Set(),all=new Set(edges.flatMap(e=>[e.from,e.to]));
  function distances(start){const d=new Map([[start,0]]),queue=[start];for(let i=0;i<queue.length;i++){const selected=targets(queue[i])||[],next=selected.length?selected:edges.filter(e=>e.from===queue[i]).map(e=>e.to);for(const id of next)if(!d.has(id)){d.set(id,d.get(queue[i])+1);queue.push(id);}}return d;}
  function merge(roots){const maps=roots.map(distances);return [...maps[0].keys()].filter(id=>maps.every(m=>m.has(id))).sort((a,b)=>Math.max(...maps.map(m=>m.get(a)))-Math.max(...maps.map(m=>m.get(b)))||maps.reduce((s,m)=>s+m.get(a)-m.get(b),0))[0];}
  function walk(id,stop,depth=0){
   if(id===stop||visited.has(id))return true;if(depth>all.size+1)return false;
   visited.add(id);result.push(id);if(id===exit)return true;
   const next=[...new Set(targets(id)||[])];if(!next.length)return false;
   if(next.length===1)return walk(next[0],stop,depth+1);
   const common=merge(next);if(!common)return false;
   for(const start of next)if(!walk(start,common,depth+1))return false;
   return walk(common,stop,depth+1);
  }
  walk(root);return result;
 }
 return{plan};
});
