import {openDB,readJSON,writeJSON,cardText} from './db.mjs';
import {embed} from './embeddings.mjs';
import {retrieveV2} from './retrieval-v2.mjs';
import crypto from 'node:crypto';
const corpus=readJSON('iterations/v2/data/corpus.json');const db=await openDB();
try{
 await db.exec(`CREATE TABLE IF NOT EXISTS examples_v2(
 id text PRIMARY KEY,family text NOT NULL,format text NOT NULL,kind text NOT NULL,role text NOT NULL,
 eligible boolean NOT NULL,card jsonb NOT NULL,search_text text NOT NULL,embedding vector(384) NOT NULL,
 search_tsv tsvector GENERATED ALWAYS AS(to_tsvector('russian',search_text)) STORED);
 CREATE INDEX IF NOT EXISTS examples_v2_fts ON examples_v2 USING gin(search_tsv);`);
 const cached=new Map(readJSON('data/embeddings.json').map(x=>[x.id,x.embedding]));
 for(const c of corpus.cards){
  const search=cardText(c)+'\n'+(c.technique||'');const vector=cached.get(c.id)||await embed(search);
  await db.query(`INSERT INTO examples_v2 VALUES($1,$2,$3,$4,$5,$6,$7::jsonb,$8,$9::vector)
   ON CONFLICT(id) DO UPDATE SET role=EXCLUDED.role,card=EXCLUDED.card,format=EXCLUDED.format,search_text=EXCLUDED.search_text,embedding=EXCLUDED.embedding,eligible=EXCLUDED.eligible`,
   [c.id,c.family,c.format,c.kind,c.role,c.eligible_for_experiment,JSON.stringify(c),search,JSON.stringify(vector)]);
 }
 const meta={version:corpus.version,records:corpus.cards.length,retrievable_examples:corpus.cards.filter(c=>c.retrievable_as_copy).length,
  corpus_sha256:crypto.createHash('sha256').update(JSON.stringify(corpus)).digest('hex'),retrieval_policy:'role + format + relevance threshold; abstain allowed',created_at:new Date().toISOString()};
 writeJSON('iterations/v2/data/index-manifest.json',meta);
 for(const [name,briefs] of [['development',readJSON('data/briefs.json').briefs],['validation',readJSON('iterations/v2/data/validation-briefs.json').briefs]]){
  const rows=[];for(const b of briefs){const context=await retrieveV2(db,b.query,b.format);rows.push({brief_id:b.id,...context});console.log(name,b.id,context.selected.map(x=>x.id).join(',')||'ABSTAIN');}
  writeJSON(`iterations/v2/data/${name}-contexts.json`,{method:meta.retrieval_policy,results:rows});
 }
 console.log(JSON.stringify(meta));
}finally{await db.close();}
