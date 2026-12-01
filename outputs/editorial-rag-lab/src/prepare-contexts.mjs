import {openDB,readJSON,writeJSON} from './db.mjs';
import {retrieve} from './retrieval.mjs';
const db=await openDB();const briefs=readJSON('data/briefs.json').briefs;const results=[];
try{
 for(const brief of briefs){
   const found=await retrieve(db,brief.query,brief.format);
   const relevant=new Set(brief.relevant_ids);
   const hit=ids=>ids.some(id=>relevant.has(id));
   const ids=found.selected.map(x=>x.id);
   results.push({brief_id:brief.id,query:brief.query,format:brief.format,...found,checks:{hybrid_hit_at_3:hit(ids),semantic_hit_at_3:hit(found.semantic_ids),lexical_hit_at_3:hit(found.lexical_ids)}});
   console.log(brief.id,ids.join(','));
 }
 writeJSON('data/contexts.json',{created_at:new Date().toISOString(),method:'E5 cosine + Russian full-text RRF; one source family per set',results});
 const metrics=Object.fromEntries(['hybrid','semantic','lexical'].map(method=>[method+'_hit_at_3',results.filter(x=>x.checks[method+'_hit_at_3']).length/results.length]));
 writeJSON('results/retrieval-metrics.json',{briefs:briefs.length,metrics,note:'Авторские релевантные ID, небольшой демонстрационный набор; не независимый бенчмарк.'});
 console.log(metrics);
}finally{await db.close();}
