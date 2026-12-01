import {pipeline,env} from '@huggingface/transformers';
import path from 'node:path';
import {root} from './db.mjs';
env.allowRemoteModels=false;
env.localModelPath=path.join(root,'.cache/models')+path.sep;
env.cacheDir=path.join(root,'.cache/transformers');
let instance;
export async function embed(text,query=false){
  instance??=pipeline('feature-extraction','Xenova/multilingual-e5-small',{
    dtype:'q8',device:'cpu',local_files_only:true,
    session_options:{intra_op_num_threads:4,inter_op_num_threads:1}
  });
  const extractor=await instance;
  const output=await extractor((query?'query: ':'passage: ')+text,{pooling:'mean',normalize:true,truncation:true,max_length:512});
  const values=Array.from(output.data);
  if(values.length!==384 || values.some(x=>!Number.isFinite(x))) throw new Error('Invalid embedding');
  return values;
}
