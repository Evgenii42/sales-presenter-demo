import {fileURLToPath} from 'node:url';
import path from 'node:path';
import fs from 'node:fs/promises';
import http from 'node:http';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const source=path.join(root,'outputs','eco-bunino-hugo','static');
try{await fs.copyFile(path.join(root,'presentation-edits.json'),path.join(source,'presentation-edits.json'));}catch(error){if(error.code!=='ENOENT')throw error;}
try{await fs.cp(path.join(root,'workspaces'),path.join(source,'workspaces'),{recursive:true});}catch(error){if(error.code!=='ENOENT')throw error;}
try{await fs.cp(path.join(root,'media','editor'),path.join(source,'media','editor'),{recursive:true});}catch(error){if(error.code!=='ENOENT')throw error;}
for(const name of ['workspace-registry.json','team-state.json']){try{await fs.copyFile(path.join(root,name),path.join(source,name));}catch(e){if(e.code!=='ENOENT')throw e;}}
try{await fs.cp(path.join(root,'team'),path.join(source,'team'),{recursive:true});}catch(e){if(e.code!=='ENOENT')throw e;}
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.webp':'image/webp','.webm':'video/webm','.png':'image/png','.jpg':'image/jpeg','.md':'text/plain; charset=utf-8'};
http.createServer(async(req,res)=>{
 try{
  const requestPath=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
  if(process.env.PRESENTER_TEST_EDITS==='empty'&&requestPath==='/workspace-registry.json'){res.writeHead(200,{'Content-Type':'application/json','X-Presenter-Test-Fixture':'1'});res.end(JSON.stringify({legacy:true}));return;}
  if(process.env.PRESENTER_TEST_EDITS==='empty'&&requestPath==='/presentation-edits.json'){
    res.writeHead(200,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Presenter-Test-Fixture':'1'});res.end(JSON.stringify({schemaVersion:2,revision:'test-fixture',scenes:{},layout:{}}));return;
  }
  const file=path.resolve(source,'.'+(requestPath==='/'?'/index.html':requestPath));
  if(!file.startsWith(source+path.sep)){res.writeHead(403);res.end();return;}
  const data=await fs.readFile(file);res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream','Cache-Control':'no-store'});res.end(data);
 }catch{res.writeHead(404);res.end('Not found');}
}).listen(Number(process.env.PORT)||1315,'127.0.0.1',()=>console.log(`Prototype: http://127.0.0.1:${Number(process.env.PORT)||1315}/?demo=1`));
