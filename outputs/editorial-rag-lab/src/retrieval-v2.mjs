import {embed} from './embeddings.mjs';
const compatible={opening:['opening'],company:['company'],known:['known'],scenario:['scenario'],caption:['caption'],explanation:['explanation'],objection:['objection'],crossgoal:['crossgoal'],segmentation:['segmentation'],transition:['transition']};
export async function retrieveV2(db,query,format,limit=2){
 if(format && !compatible[format])return {selected:[],abstained:true,format,reason:'unsupported_function'};
 const embedding=await embed(query,true),formats=compatible[format]||[];
 // Format and role are eligibility rules. Similar topic alone is insufficient.
 const params=[JSON.stringify(embedding),formats];
 const semantic=(await db.query(`SELECT id,card,embedding <=> $1::vector AS distance FROM examples_v2
   WHERE eligible AND role='client_example' AND (card->>'retrievable_as_copy')::boolean
   AND (cardinality($2::text[])=0 OR format=ANY($2::text[]))
   ORDER BY embedding <=> $1::vector LIMIT 16`,params)).rows;
 const tokens=[...new Set(query.toLowerCase().match(/[\p{L}\p{N}]+/gu)||[])].slice(0,35);
 const lexical=tokens.length?(await db.query(`SELECT id,card,ts_rank_cd(search_tsv,to_tsquery('russian',$1)) AS rank FROM examples_v2
   WHERE eligible AND role='client_example' AND (card->>'retrievable_as_copy')::boolean
   AND (cardinality($2::text[])=0 OR format=ANY($2::text[])) AND search_tsv @@ to_tsquery('russian',$1)
   ORDER BY rank DESC,id LIMIT 16`,[tokens.join(' | '),formats])).rows:[];
 const ranked=new Map();
 for(const [list,name] of [[semantic,'semantic'],[lexical,'lexical']])list.forEach((r,i)=>{
   const item=ranked.get(r.id)||{id:r.id,card:r.card,score:0,signals:{}};
   item.score+=1/(60+i+1);item.signals[name]={rank:i+1,...(r.distance===undefined?{}:{distance:Number(r.distance)})};ranked.set(r.id,item);
 });
 const selected=[];
 for(const item of [...ranked.values()].sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id))){
  const distance=item.signals.semantic?.distance;
  if(distance===undefined||distance>0.27)continue;
  selected.push(item);if(selected.length===limit)break;
 }
 return {selected,abstained:selected.length===0,format,role:'client_example',policy:'role + exact function + cosine distance <= 0.27 + RRF; up to 2 cards'};
}
