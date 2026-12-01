import {embed} from './embeddings.mjs';
export async function retrieve(db,query,format,limit=3){
  const embedding=await embed(query,true);
  const semantic=(await db.query(`SELECT id,card,embedding <=> $1::vector AS distance
    FROM examples WHERE eligible ORDER BY embedding <=> $1::vector LIMIT 20`,[JSON.stringify(embedding)])).rows;
  const tokens=[...new Set(query.toLowerCase().match(/[\p{L}\p{N}]+/gu)||[])].slice(0,35);
  const lexical=tokens.length ? (await db.query(`SELECT id,card,ts_rank_cd(search_tsv,to_tsquery('russian',$1)) AS rank
    FROM examples WHERE eligible AND search_tsv @@ to_tsquery('russian',$1)
    ORDER BY rank DESC,id LIMIT 20`,[tokens.join(' | ')])).rows : [];
  const ranked=new Map();
  for(const [list,signal] of [[semantic,'semantic'],[lexical,'lexical']]) list.forEach((row,i)=>{
    const entry=ranked.get(row.id)||{id:row.id,card:row.card,score:0,signals:{}};
    entry.score+=1/(60+i+1);entry.signals[signal]={rank:i+1,...(row.distance===undefined?{}:{distance:Number(row.distance)})};ranked.set(row.id,entry);
  });
  const sorted=[...ranked.values()].map(x=>({...x,score:x.score+(x.card.format===format?0.003:0)})).sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id));
  const selected=[];const families=new Set();
  // One card per source family: avoid three near-duplicate examples from one article.
  for(const item of sorted){if(families.has(item.card.family))continue;selected.push(item);families.add(item.card.family);if(selected.length===limit)break;}
  return {selected,semantic_ids:semantic.slice(0,3).map(x=>x.id),lexical_ids:lexical.slice(0,3).map(x=>x.id)};
}
