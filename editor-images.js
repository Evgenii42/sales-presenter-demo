/* Raster image preparation, local preview and GitHub asset publication. No credentials are stored. */
(() => {
  'use strict';
  const MAX_BYTES=180000;
  function dimensions(bytes){
    const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),text=(a,b)=>String.fromCharCode(...bytes.slice(a,b));
    if(bytes.length>=24&&text(1,4)==='PNG')return [view.getUint32(16),view.getUint32(20)];
    if(bytes[0]===255&&bytes[1]===216){
      let offset=2;
      while(offset+4<=bytes.length){
        if(bytes[offset++]!==255)break;while(bytes[offset]===255)offset++;const marker=bytes[offset++];
        if(marker===217||marker===218)break;if(marker===1||(marker>=208&&marker<=215))continue;
        if(offset+2>bytes.length)break;const size=view.getUint16(offset);if(size<2||offset+size>bytes.length)break;
        if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker)&&size>=7)return [view.getUint16(offset+5),view.getUint16(offset+3)];offset+=size;
      }
    }
    if(text(0,4)==='RIFF'&&text(8,12)==='WEBP')for(let offset=12;offset+8<=bytes.length;){
      const kind=text(offset,offset+4),size=view.getUint32(offset+4,true),start=offset+8;if(start+size>bytes.length)break;
      const u24=n=>bytes[n]+bytes[n+1]*256+bytes[n+2]*65536;
      if(kind==='VP8X'&&size>=10)return [1+u24(start+4),1+u24(start+7)];
      if(kind==='VP8 '&&size>=10&&text(start+3,start+6)==='\u009d\u0001\u002a')return [view.getUint16(start+6,true)&16383,view.getUint16(start+8,true)&16383];
      if(kind==='VP8L'&&size>=5&&bytes[start]===47)return [1+bytes[start+1]+((bytes[start+2]&63)<<8),1+(bytes[start+2]>>6)+(bytes[start+3]<<2)+((bytes[start+4]&15)<<10)];offset=start+size+(size%2);
    }
    throw Error('Не удалось прочитать размеры изображения. Выберите другой JPG, PNG или WebP.');
  }
  function checkDimensions(bytes){const [width,height]=dimensions(bytes);if(!width||!height||width>12000||height>12000||width*height>50000000)throw Error('Изображение слишком большое по разрешению.');}
  function parseData(data){
    if(typeof data!=='string'||data.length>250000)throw Error('Слишком большое изображение в JSON.');
    const match=/^data:(image\/(?:png|jpeg|webp));base64,([A-Za-z0-9+/]+={0,2})$/.exec(data);
    if(!match||match[2].length%4)throw Error('Допустимы только растровые PNG, JPG и WebP.');
    let bytes;try{bytes=Uint8Array.from(atob(match[2]),c=>c.charCodeAt(0));}catch{throw Error('Некорректные данные изображения.');}
    const png=bytes.length>=8&&[137,80,78,71,13,10,26,10].every((n,i)=>bytes[i]===n);
    const jpeg=bytes.length>=3&&bytes[0]===255&&bytes[1]===216&&bytes[2]===255;
    const webp=bytes.length>=12&&String.fromCharCode(...bytes.slice(0,4))==='RIFF'&&String.fromCharCode(...bytes.slice(8,12))==='WEBP';
    if(bytes.length>MAX_BYTES||!({ 'image/png':png,'image/jpeg':jpeg,'image/webp':webp }[match[1]]))throw Error('Формат или размер изображения не соответствует файлу.');
    return {mime:match[1],base64:match[2],bytes};
  }
  function validate(image){
    if(!image||typeof image.src!=='string'||image.src.length>300||!/^media\/(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_.-]+\.(?:png|jpe?g|webp|svg)$/i.test(image.src)||image.src.split('/').includes('..'))throw Error('Некорректный путь изображения.');
    const out={src:image.src,fit:image.fit==='contain'?'contain':'cover'};
    if(image.dataUrl!==undefined){
      const parsed=parseData(image.dataUrl),ext={'image/png':'png','image/jpeg':'jpg','image/webp':'webp'}[parsed.mime];
      if(!new RegExp(`^media/editor/[a-f0-9-]{36}\\.${ext}$`,'i').test(image.src))throw Error('Загружаемое изображение должно иметь отдельный путь media/editor.');
      out.dataUrl=image.dataUrl;
    }
    return out;
  }
  function ingest(doc,cache){
    for(const [src,data]of Object.entries(doc.assets||{}))cache.set(src,data);delete doc.assets;
    for(const scene of Object.values(doc.scenes))for(const image of Object.values(scene.images||{}))if(image.dataUrl){cache.set(image.src,image.dataUrl);delete image.dataUrl;}
    return doc;
  }
  function withData(doc,cache){
    const copy=JSON.parse(JSON.stringify(doc));
    const assets={};for(const scene of Object.values(copy.scenes))for(const image of Object.values(scene.images||{}))if(cache.has(image.src))assets[image.src]=cache.get(image.src);
    if(Object.keys(assets).length)copy.assets=assets;
    return copy;
  }
  function referenced(drafts,cache,published){
    const assets={};
    const known=new Set(Object.values(published?.scenes||{}).flatMap(scene=>Object.values(scene.images||{}).map(image=>image.src)));
    for(const entry of Object.values(drafts.scenes))for(const image of Object.values(entry.after?.images||{}))if(cache.has(image.src)&&!known.has(image.src))assets[image.src]=cache.get(image.src);
    return assets;
  }
  function targets(stage){
    const items=[];const hero=stage.querySelector('.scene-frame>img');
    if(hero)items.push({id:'hero',node:hero,label:'Основная иллюстрация'});
    stage.querySelectorAll('.company-evidence article').forEach((card,i)=>{
      const copy=card.querySelector('.company-evidence-copy'),id=copy?.dataset.editorCardIndex||String(i),node=card.querySelector('.company-evidence-image');
      if(node&&/^[0-9]$/.test(id))items.push({id:`card-${id}`,node,label:copy?.querySelector('h2')?.textContent||`Карточка ${i+1}`});
    });
    for(const item of items){item.node.dataset.editorOriginalSrc ||= item.node.getAttribute('src');if(item.node.dataset.editorOriginalFit===undefined)item.node.dataset.editorOriginalFit=item.node.style.objectFit||'';}
    return items;
  }
  function library(doc){
    const entries=new Map();
    if(typeof audienceArt!=='undefined')for(const [id,art]of Object.entries(audienceArt)){
      const src=`media/${art.file||`${id}.${art.type}`}`;if(/\.(png|jpe?g|webp|svg)$/i.test(src))entries.set(src,id.startsWith('brand-')?art.label:art.alt||art.label||id);
    }
    if(typeof companyEvidence!=='undefined')for(const item of companyEvidence)entries.set(`media/${item.image}`,item.title);
    if(typeof brandContent!=='undefined')for(const item of brandContent.companyCards)entries.set(`media/${item.image}`,item.title);
    for(const scene of Object.values(doc.scenes))for(const image of Object.values(scene.images||{}))if(!entries.has(image.src))entries.set(image.src,'Добавленное изображение');
    return [...entries].filter(([src])=>{try{validate({src});return true;}catch{return false;}}).map(([src,label])=>({src,label}));
  }
  async function prepare(file){
    if(!file||file.size>15000000)throw Error('Выберите изображение размером до 15 МБ.');
    const head=new Uint8Array(await file.arrayBuffer());
    const raster=(head[0]===255&&head[1]===216&&head[2]===255)||[137,80,78,71,13,10,26,10].every((n,i)=>head[i]===n)||(String.fromCharCode(...head.slice(0,4))==='RIFF'&&String.fromCharCode(...head.slice(8,12))==='WEBP');
    if(!raster)throw Error('Выберите JPG, PNG или WebP. SVG и другие форматы не загружаются.');
    checkDimensions(head);
    let bitmap;try{bitmap=await createImageBitmap(file);}catch{throw Error('Браузер не смог открыть изображение.');}
    try{
      if(bitmap.width>12000||bitmap.height>12000||bitmap.width*bitmap.height>50000000)throw Error('Изображение слишком большое по разрешению.');
      let factor=Math.min(1,1920/Math.max(bitmap.width,bitmap.height)),blob;
      const canvas=document.createElement('canvas');
      for(let attempt=0;attempt<4;attempt++){
        canvas.width=Math.max(1,Math.round(bitmap.width*factor));canvas.height=Math.max(1,Math.round(bitmap.height*factor));
        canvas.getContext('2d').drawImage(bitmap,0,0,canvas.width,canvas.height);
        for(const quality of [.86,.72,.58,.42]){blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/webp',quality));if(blob&&blob.size<=MAX_BYTES)break;}
        if(blob&&blob.size<=MAX_BYTES)break;factor*=.75;
      }
      if(!blob||blob.size>MAX_BYTES)throw Error('Не удалось подготовить изображение. Попробуйте уменьшить исходный файл.');
      const dataUrl=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(Error('Не удалось прочитать изображение.'));reader.readAsDataURL(blob);});
      const ext={'image/webp':'webp','image/png':'png','image/jpeg':'jpg'}[blob.type];if(!ext)throw Error('Браузер не поддерживает этот формат.');
      return validate({src:`media/editor/${crypto.randomUUID()}.${ext}`,fit:'cover',dataUrl});
    }finally{bitmap.close();}
  }
  async function publish(doc,cache,apiBase,headers,onProgress){
    const pending=new Map();
    for(const scene of Object.values(doc.scenes))for(const image of Object.values(scene.images||{}))if(cache.has(image.src))pending.set(image.src,cache.get(image.src));
    let index=0;
    for(const [src,data]of pending){
      const image=validate({src,fit:'cover',dataUrl:data}),parsed=parseData(image.dataUrl);
      checkDimensions(parsed.bytes);
      let bitmap;try{bitmap=await createImageBitmap(new Blob([parsed.bytes],{type:parsed.mime}));}catch{throw Error('Одно из изображений повреждено. Замените его перед публикацией.');}finally{bitmap?.close();}
      onProgress(`Сохраняем изображение ${++index} из ${pending.size}…`);
      const url=`${apiBase}/${src.split('/').map(encodeURIComponent).join('/')}`;
      const existing=await fetch(url+'?ref=main',{headers,cache:'no-store'});
      if(existing.ok){const file=await existing.json();if(typeof file.content!=='string'||file.content.replace(/\s/g,'')!==parsed.base64)throw Error('В GitHub уже есть другой файл с этим именем. Загрузите картинку заново.');continue;}
      if(existing.status!==404)throw Error(`GitHub: ${existing.status}. Не удалось проверить файл изображения.`);
      const response=await fetch(url,{method:'PUT',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({message:'Add presentation image',content:parsed.base64,branch:'main'})});
      if(response.status===422||response.status===409){const retry=await fetch(url+'?ref=main',{headers,cache:'no-store'});if(retry.ok){const file=await retry.json();if(typeof file.content==='string'&&file.content.replace(/\s/g,'')===parsed.base64)continue;}}
      if(!response.ok)throw Error(`GitHub: ${response.status}. Картинка не опубликована. Общий JSON не изменен; уже загруженные файлы можно использовать при повторе.`);
    }
    return pending.size;
  }
  window.PresenterImages={validate,ingest,withData,referenced,targets,library,prepare,publish};
})();
