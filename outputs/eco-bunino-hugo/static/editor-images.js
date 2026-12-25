/* Raster image preparation, local preview and GitHub asset publication. No credentials are stored. */
(() => {
  'use strict';
  const MAX_BYTES=180000,MAX_VIDEO_BYTES=20*1024*1024;
  const stored=new Map(),remoteSources=new Map();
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
  function decodeBase64(value){if(typeof Uint8Array.fromBase64==='function')return Uint8Array.fromBase64(value);const binary=atob(value),bytes=new Uint8Array(binary.length);for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);return bytes;}
  function parseData(data){
    if(typeof data!=='string'||data.length>Math.ceil(MAX_VIDEO_BYTES/3)*4+100)throw Error('Слишком большое изображение в JSON.');
    const match=/^data:(image\/(?:png|jpeg|webp)|video\/webm);base64,([A-Za-z0-9+/]+={0,2})$/.exec(data);
    if(!match||match[2].length%4)throw Error('Допустимы PNG, JPG, WebP и видео WebM.');
    let bytes;try{bytes=decodeBase64(match[2]);}catch{throw Error('Некорректные данные изображения.');}
    const png=bytes.length>=8&&[137,80,78,71,13,10,26,10].every((n,i)=>bytes[i]===n);
    const jpeg=bytes.length>=3&&bytes[0]===255&&bytes[1]===216&&bytes[2]===255;
    const webm=bytes.length>=16&&[26,69,223,163].every((n,i)=>bytes[i]===n)&&new TextDecoder().decode(bytes.slice(0,4096)).includes('webm');
    const webp=bytes.length>=12&&String.fromCharCode(...bytes.slice(0,4))==='RIFF'&&String.fromCharCode(...bytes.slice(8,12))==='WEBP';
    if(bytes.length>(match[1]==='video/webm'?MAX_VIDEO_BYTES:MAX_BYTES)||!({ 'image/png':png,'image/jpeg':jpeg,'image/webp':webp,'video/webm':webm }[match[1]]))throw Error('Формат или размер изображения не соответствует файлу.');
    return {mime:match[1],base64:match[2],bytes};
  }
  function validate(image){
    if(!image||typeof image.src!=='string'||image.src.length>300||!/^media\/(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_.-]+\.(?:png|jpe?g|webp|svg|webm|mp4)$/i.test(image.src)||image.src.split('/').includes('..'))throw Error('Некорректный путь изображения.');
    const out={src:image.src,fit:image.fit==='contain'?'contain':'cover'};const video=/\.(?:webm|mp4)$/i.test(image.src);if(image.kind&&image.kind!==(video?'video':'image'))throw Error('Тип медиа не соответствует файлу.');if(video){out.kind='video';out.muted=image.muted!==false;out.loop=image.loop===true;}
    if(image.dataUrl!==undefined){
      const parsed=parseData(image.dataUrl),ext={'image/png':'png','image/jpeg':'jpg','image/webp':'webp','video/webm':'webm'}[parsed.mime];
      if(!new RegExp(`^media/editor/[a-f0-9-]{36}\\.${ext}$`,'i').test(image.src))throw Error('Загружаемое изображение должно иметь отдельный путь media/editor.');
      out.dataUrl=image.dataUrl;
    }
    return out;
  }
  function ingest(doc,cache){
    doc=JSON.parse(JSON.stringify(doc));
    for(const [src,data]of Object.entries(doc.assets||{}))cache.set(src,data);delete doc.assets;
    for(const scene of Object.values(doc.scenes))for(const image of Object.values(scene.images||{}))if(image.dataUrl){cache.set(image.src,image.dataUrl);delete image.dataUrl;}
    return doc;
  }
  function withData(doc,cache,smallOnly=false){
    const copy=JSON.parse(JSON.stringify(doc));
    const assets={};for(const scene of Object.values(copy.scenes))for(const image of Object.values(scene.images||{}))if(cache.has(image.src)&&(!smallOnly||cache.get(image.src).length<250000))assets[image.src]=cache.get(image.src);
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
    const items=[];const hero=stage.querySelector('.scene-frame>img,.scene-frame>video');
    if(hero)items.push({id:'hero',node:hero,label:'Основная иллюстрация'});
    stage.querySelectorAll('.company-evidence article').forEach((card,i)=>{
      const copy=card.querySelector('.company-evidence-copy'),id=copy?.dataset.editorCardIndex||String(i),node=card.querySelector('.company-evidence-image');
      if(node&&/^[0-9]$/.test(id))items.push({id:`card-${id}`,node,label:copy?.querySelector('h2')?.textContent||`Карточка ${i+1}`});
    });
    for(const item of items){item.node.dataset.editorOriginalTag ||= item.node.tagName;item.node.dataset.editorImageTarget=item.id;item.node.dataset.editorOriginalSrc ||= item.node.getAttribute('src');if(item.node.dataset.editorOriginalFit===undefined)item.node.dataset.editorOriginalFit=item.node.style.objectFit||'';}
    return items;
  }
  function library(doc){
    const entries=new Map();
    if(typeof audienceArt!=='undefined')for(const [id,art]of Object.entries(audienceArt)){
      const src=`media/${art.file||`${id}.${art.type}`}`;if(/\.(png|jpe?g|webp|svg|webm|mp4)$/i.test(src))entries.set(src,id.startsWith('brand-')?art.label:art.alt||art.label||id);
    }
    if(typeof companyEvidence!=='undefined')for(const item of companyEvidence)entries.set(`media/${item.image}`,item.title);
    if(typeof brandContent!=='undefined')for(const item of brandContent.companyCards)entries.set(`media/${item.image}`,item.title);
    for(const scene of Object.values(doc.scenes))for(const image of Object.values(scene.images||{}))if(!entries.has(image.src))entries.set(image.src,image.kind==='video'?'Добавленное видео':'Добавленное изображение');
    return [...entries].filter(([src])=>{try{validate({src});return true;}catch{return false;}}).map(([src,label])=>({src,label}));
  }
  async function prepare(file){
    if(file&&(/\.webm$/i.test(file.name)||file.type==='video/webm'))return prepareVideo(file);
    if(!file||file.size>15000000)throw Error('Выберите изображение размером до 15 МБ.');
    const head=new Uint8Array(await file.arrayBuffer());
    const raster=(head[0]===255&&head[1]===216&&head[2]===255)||[137,80,78,71,13,10,26,10].every((n,i)=>head[i]===n)||(String.fromCharCode(...head.slice(0,4))==='RIFF'&&String.fromCharCode(...head.slice(8,12))==='WEBP');
    if(!raster)throw Error('Выберите JPG, PNG, WebP или видео WebM. SVG и другие форматы не загружаются.');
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
      const result=validate({src:`media/editor/${crypto.randomUUID()}.${ext}`,fit:'cover',dataUrl});await saveAsset(result.src,dataUrl);return result;
    }finally{bitmap.close();}
  }
  async function publish(doc,cache,apiBase,headers,onProgress,ref='main',request=fetch){
    const pending=new Map();
    for(const scene of Object.values(doc.scenes))for(const image of Object.values(scene.images||{}))if(cache.has(image.src))pending.set(image.src,cache.get(image.src));
    let index=0;
    for(const [src,data]of pending){
      const image=validate({src,fit:'cover',dataUrl:data}),parsed=parseData(image.dataUrl);
      if(parsed.mime==='video/webm')await videoMetadata(new Blob([parsed.bytes],{type:parsed.mime}));else checkDimensions(parsed.bytes);
      let bitmap;try{if(parsed.mime!=='video/webm')bitmap=await createImageBitmap(new Blob([parsed.bytes],{type:parsed.mime}));}catch{throw Error('Одно из изображений повреждено. Замените его перед публикацией.');}finally{bitmap?.close();}
      onProgress(`Сохраняем медиа ${++index} из ${pending.size}…`);
      const url=`${apiBase}/${src.split('/').map(encodeURIComponent).join('/')}`;
      const sha=await blobSha(parsed.bytes),matches=file=>file.sha===sha||typeof file.content==='string'&&file.content.replace(/\s/g,'')===parsed.base64;
      const existing=await request(url+'?ref='+encodeURIComponent(ref),{headers,cache:'no-store'});
      if(existing.ok){const file=await existing.json();if(!matches(file))throw Error('В GitHub уже есть другой файл с этим именем. Загрузите медиа заново.');continue;}
      if(existing.status!==404)throw Error(`GitHub: ${existing.status}. Не удалось проверить файл медиа.`);
      const response=await request(url,{method:'PUT',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({message:'Add presentation media',content:parsed.base64,branch:ref})});
      if(response.status===422||response.status===409){const retry=await request(url+'?ref='+encodeURIComponent(ref),{headers,cache:'no-store'});if(retry.ok){const file=await retry.json();if(matches(file))continue;}}
      if(!response.ok)throw Error(`GitHub: ${response.status}. Медиа не опубликовано. Общий JSON не изменен; уже загруженные файлы можно использовать при повторе.`);
    }
    return pending.size;
  }

  function readData(blob){return new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(Error('Не удалось прочитать медиа.'));reader.readAsDataURL(blob);});}
  async function videoMetadata(blob){
    const video=document.createElement('video'),url=URL.createObjectURL(blob);video.muted=true;video.preload='metadata';
    try{return await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Не удалось прочитать WebM. Выберите другой файл.')),10000);video.onloadedmetadata=()=>{clearTimeout(timer);if(!video.videoWidth||!video.videoHeight||video.videoWidth>4096||video.videoHeight>4096)reject(Error('Видео должно быть не больше 4096 пикселей по стороне.'));else resolve();};video.onerror=()=>{clearTimeout(timer);reject(Error('Браузер не смог воспроизвести WebM.'));};video.src=url;});}finally{video.removeAttribute('src');video.load();URL.revokeObjectURL(url);}
  }
  async function saveAsset(src,data){if(stored.get(src)===data)return;await PresenterMediaStore.put(src,data);stored.set(src,data);}
  async function prepareVideo(file){
    if(file.size>MAX_VIDEO_BYTES)throw Error('Выберите WebM размером до 20 МБ.');
    const bytes=new Uint8Array(await file.arrayBuffer());if(![26,69,223,163].every((n,i)=>bytes[i]===n)||!new TextDecoder().decode(bytes.slice(0,4096)).includes('webm'))throw Error('Это не файл WebM. Предыдущее медиа сохранено.');
    const blob=new Blob([bytes],{type:'video/webm'});await videoMetadata(blob);const dataUrl=await readData(blob),src=`media/editor/${crypto.randomUUID()}.webm`;await saveAsset(src,dataUrl);return validate({src,kind:'video',fit:'cover',muted:true,loop:false,dataUrl});
  }
  function checkPending(assets){const entries=Object.entries(assets);if(entries.length>8)throw Error('До 8 новых медиа в одном пакете. Опубликуйте правки, затем продолжите.');const bytes=entries.reduce((sum,[,data])=>sum+Math.ceil((data.length-data.indexOf(',')-1)*3/4),0);if(bytes>24*1024*1024)throw Error('В неопубликованном пакете больше 24 МБ новых медиа. Сначала опубликуйте текущие правки.');}
  function forStorage(assets){const small={};let budget=500000;for(const[src,data]of Object.entries(assets)){saveAsset(src,data).catch(error=>document.dispatchEvent(new CustomEvent('presenter:media-error',{detail:error.message})));if(data.length<250000&&data.length<=budget){small[src]=data;budget-=data.length;}}return small;}
  async function hydrate(doc,cache){const paths=new Set(Object.values(doc.scenes||{}).flatMap(scene=>Object.values(scene.images||{}).map(image=>image.src)));for(const src of paths)if(!cache.has(src)&&/^media\/editor\//.test(src)){try{const data=await PresenterMediaStore.get(src);if(data){validate({src,dataUrl:data});cache.set(src,data);stored.set(src,data);}}catch{}}}
  async function storeAll(cache){for(const[src,data]of cache)await saveAsset(src,data);}
  function apply(target,image,cache,sourceRef,descriptor){
    const video=image?.kind==='video'||/\.webm$/i.test(image?.src||''),tag=video?'VIDEO':target.node.dataset.editorOriginalTag||'IMG';let media=target.node;
    if(media.tagName!==tag){const next=document.createElement(tag.toLowerCase());for(const attribute of media.attributes)if(!['src','controls','playsinline','preload','muted','loop','data-editor-fallback-bound'].includes(attribute.name))next.setAttribute(attribute.name,attribute.value);if(media.tagName==='VIDEO')media.pause();media.replaceWith(next);media=next;}
    const mediaRef=sourceRef||PresenterWorkspace.mediaRef||PresenterWorkspace.ref,key=image?.src||media.dataset.editorOriginalSrc,branchSrc=image&&/^media\/editor\//.test(key)&&mediaRef!=='main'?'https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/'+mediaRef+'/'+key:null,warm=image&&!cache.has(key)&&descriptor?window.PresenterSelectedNextMedia?.acquire(descriptor,media):undefined,src=image?(cache.get(key)||warm||branchSrc||remoteSources.get(key)||key):key;
    media.dataset.editorImageTarget=target.id;if(image)media.dataset.editorMediaSrc=key;else delete media.dataset.editorMediaSrc;
    if(video){media.controls=false;media.disablePictureInPicture=true;media.playsInline=true;media.preload='metadata';media.muted=image.muted!==false;media.loop=image.loop===true;media.setAttribute('aria-label','Видео презентации');}
    media.dataset.editorMediaRef=mediaRef;
    if(!media.dataset.editorFallbackBound){media.dataset.editorFallbackBound='true';media.addEventListener('error',event=>{const path=media.dataset.editorMediaSrc;if(path&&/^media\/editor\/[a-f0-9-]{36}\.(?:webm|webp|png|jpg)$/i.test(path)&&!remoteSources.has(path)){const url='https://raw.githubusercontent.com/Evgenii42/sales-presenter-demo/'+(media.dataset.editorMediaRef||PresenterWorkspace.ref||'main')+'/'+path;remoteSources.set(path,url);media.src=url;event.stopImmediatePropagation();}});}
    if(media.getAttribute('src')!==src)media.setAttribute('src',src);media.style.objectFit=image?.fit||media.dataset.editorOriginalFit;return media;
  }
  async function blobSha(bytes){const prefix=new TextEncoder().encode('blob '+bytes.length+'\0'),all=new Uint8Array(prefix.length+bytes.length);all.set(prefix);all.set(bytes,prefix.length);return [...new Uint8Array(await crypto.subtle.digest('SHA-1',all))].map(x=>x.toString(16).padStart(2,'0')).join('');}
  window.PresenterImages={validate,ingest,withData,referenced,targets,library,prepare,publish,forStorage,hydrate,storeAll,checkPending,apply,blobSha};
})();
