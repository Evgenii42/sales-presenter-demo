import {fileURLToPath} from 'node:url';
import path from 'node:path';
import fs from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const source=path.join(root,'outputs','eco-bunino-hugo','static');
const shared=path.join(root,'presentation-edits.json');
try{await fs.copyFile(shared,path.join(source,'presentation-edits.json'));}catch(error){if(error.code!=='ENOENT')throw error;}
try{await fs.cp(path.join(root,'workspaces'),path.join(source,'workspaces'),{recursive:true});}catch(error){if(error.code!=='ENOENT')throw error;}
try{await fs.cp(path.join(root,'media','editor'),path.join(source,'media','editor'),{recursive:true});}catch(error){if(error.code!=='ENOENT')throw error;}
for(const name of ['workspace-registry.json','team-state.json']){try{await fs.copyFile(path.join(root,name),path.join(source,name));}catch(e){if(e.code!=='ENOENT')throw e;}}
try{await fs.cp(path.join(root,'team'),path.join(source,'team'),{recursive:true});}catch(e){if(e.code!=='ENOENT')throw e;}
let input=source;
if(process.argv.includes('--hugo')){
  const result=spawnSync(process.env.HUGO_BIN||'hugo',['--source',path.join(root,'outputs','eco-bunino-hugo')],{stdio:'inherit'});
  if(result.error)throw result.error;if(result.status)process.exit(result.status);
  input=path.join(root,'outputs','eco-bunino-hugo','public');
}
async function copy(directory,relative=''){
  for(const item of await fs.readdir(directory,{withFileTypes:true})){
    const next=path.join(relative,item.name),from=path.join(directory,item.name),to=path.join(root,next);
    if(item.isDirectory()){await fs.mkdir(to,{recursive:true});await copy(from,next);}
    else if(item.isFile()){
      if(next.startsWith('workspaces'+path.sep)&&next.endsWith('.json')){try{await fs.access(to);continue;}catch{}}
      if(['presentation-edits.json','workspace-registry.json','team-state.json'].includes(next)||next.startsWith('team'+path.sep)){try{await fs.access(shared);continue;}catch{}}
      await fs.copyFile(from,to);
    }
  }
}
await copy(input);
console.log('Runtime built. Existing shared presentation-edits.json preserved.');
