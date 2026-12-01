import {PGlite} from '@electric-sql/pglite';
import {vector} from '@electric-sql/pglite-pgvector';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import fs from 'node:fs';
export const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
export function readJSON(name){return JSON.parse(fs.readFileSync(path.join(root,name),'utf8'));}
export function writeJSON(name,data){fs.mkdirSync(path.dirname(path.join(root,name)),{recursive:true});fs.writeFileSync(path.join(root,name),JSON.stringify(data,null,2));}
export async function openDB(){
  fs.mkdirSync(path.join(root,'.data'),{recursive:true});
  const db=new PGlite(path.join(root,'.data/postgres'),{extensions:{vector}});
  await db.exec(`CREATE EXTENSION IF NOT EXISTS vector;
    CREATE TABLE IF NOT EXISTS examples (
      id text PRIMARY KEY, family text NOT NULL, format text NOT NULL, kind text NOT NULL,
      status text NOT NULL, eligible boolean NOT NULL, card jsonb NOT NULL,
      search_text text NOT NULL, embedding vector(384) NOT NULL,
      search_tsv tsvector GENERATED ALWAYS AS (to_tsvector('russian',search_text)) STORED
    );
    CREATE INDEX IF NOT EXISTS examples_fts ON examples USING gin(search_tsv);
    CREATE TABLE IF NOT EXISTS lab_metadata (key text PRIMARY KEY,value jsonb NOT NULL);`);
  return db;
}
export function cardText(c){return [c.title,c.format,...c.tags,c.before||'',c.example,c.analysis,c.limits].join('\n');}
