import {openDB,readJSON,writeJSON,cardText} from './db.mjs';
import {embed} from './embeddings.mjs';
import crypto from 'node:crypto';
const corpus=readJSON('data/corpus.json');
const manifest=readJSON('data/embedding-manifest.json');
const db=await openDB();
const vectors=[];
try {
  for(const card of corpus.cards){
    const text=cardText(card),embedding=await embed(text);
    await db.query(`INSERT INTO examples(id,family,format,kind,status,eligible,card,search_text,embedding)
      VALUES($1,$2,$3,$4,$5,$6,$7::jsonb,$8,$9::vector)
      ON CONFLICT(id) DO UPDATE SET family=EXCLUDED.family,format=EXCLUDED.format,kind=EXCLUDED.kind,
      status=EXCLUDED.status,eligible=EXCLUDED.eligible,card=EXCLUDED.card,search_text=EXCLUDED.search_text,embedding=EXCLUDED.embedding`,
      [card.id,card.family,card.format,card.kind,card.status,card.eligible_for_experiment,JSON.stringify(card),text,JSON.stringify(embedding)]);
    vectors.push({id:card.id,embedding});console.log('Indexed',card.id);
  }
  const meta={corpus_version:corpus.version,corpus_sha256:crypto.createHash('sha256').update(JSON.stringify(corpus)).digest('hex'),
    embedding_model:manifest.repo,embedding_revision:manifest.revision,dimensions:384,records:corpus.cards.length,
    database:(await db.query('SELECT version() AS version')).rows[0].version,
    pgvector:(await db.query("SELECT extversion FROM pg_extension WHERE extname='vector'")).rows[0].extversion,
    created_at:new Date().toISOString()};
  await db.query(`INSERT INTO lab_metadata(key,value) VALUES('index',$1::jsonb) ON CONFLICT(key) DO UPDATE SET value=EXCLUDED.value`,[JSON.stringify(meta)]);
  writeJSON('data/index-manifest.json',meta);writeJSON('data/embeddings.json',vectors);
  console.log(JSON.stringify(meta));
} finally {await db.close();}
