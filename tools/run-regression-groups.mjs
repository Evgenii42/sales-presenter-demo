/* Independent browser suites, bounded concurrency; no shell expansion. */
import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
const out=path.resolve(process.env.REGRESSION_OUTPUT||'test-results/regression-groups');fs.mkdirSync(out,{recursive:true});
const skip=Number(process.env.REGRESSION_SKIP||0),groups=Number(process.env.REGRESSION_GROUPS||3);
if(!Number.isInteger(skip)||skip<0||!Number.isInteger(groups)||groups<1||groups>4)throw Error('Invalid bounded regression options');
const commands=JSON.parse(fs.readFileSync('package.json','utf8')).scripts.test.split(' && ').slice(skip).map(command=>{if(!/^node tests\/[a-z0-9-]+\.cjs$/.test(command))throw Error('Unexpected test command');return command.slice(5);});
const requested=process.env.REGRESSION_FILES?JSON.parse(process.env.REGRESSION_FILES):null;if(requested){if(!Array.isArray(requested)||requested.some(f=>!commands.includes(f)))throw Error('Unknown regression file');commands.splice(0,commands.length,...commands.filter(f=>requested.includes(f)));}
const results=[];await Promise.all(Array.from({length:groups},async(_,group)=>{
 const logfile=path.join(out,'regression-group-'+group+'.log'),fd=fs.openSync(logfile,'w');
 try{for(let index=group;index<commands.length;index+=groups){const file=commands[index],start=Date.now();fs.writeSync(fd,'RUN '+file+'\n');const exit=await new Promise((resolve,reject)=>{const child=spawn(process.execPath,[file],{env:process.env,stdio:['ignore',fd,fd],windowsHide:true});child.on('error',reject);child.on('exit',code=>resolve(code));});results.push({file,exitCode:exit,group,seconds:Math.round((Date.now()-start)/1000)});fs.writeFileSync(path.join(out,'regression-groups.json'),JSON.stringify({skip,groups,expected:commands.length,results},null,2));console.log(file,exit);}}
 finally{fs.closeSync(fd);}
}));if(results.some(r=>r.exitCode!==0))process.exitCode=1;
