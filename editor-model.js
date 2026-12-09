/* Shared presentation document validation for editor and merge dashboard. */
((root,factory)=>{if(typeof module==='object'&&module.exports)module.exports=factory;else root.PresenterEditsModel=factory;})(globalThis,(imageTools,getRouteModel=()=>globalThis.RouteGraphModel)=>{
  const emptyRecord=()=>({fields:{},objects:[],images:{}}),emptyDoc=()=>({schemaVersion:2,revision:'initial',scenes:{},layout:{}});
  const bounded=(value,min,max)=>Math.max(min,Math.min(max,value));
  function textValue(value,max=1200){if(typeof value!=='string'||value.length>max)throw Error('Слишком длинный или некорректный текст.');return value;}
  function validateRecord(input) {
    if (!input || typeof input !== 'object' || Array.isArray(input)) throw Error('Некорректная запись слайда.');
    const out=emptyRecord();
    for (const [key,value] of Object.entries(input.fields||{})) {
      if (!/^[a-zA-Z0-9_.:-]{1,120}$/.test(key)||['__proto__','constructor','prototype'].includes(key)) throw Error('Некорректный идентификатор текста.');
      out.fields[key]=textValue(value);
      if(key.startsWith('overlay-layer-')&&(!/^overlay-layer-(?:(?:object|caption):[A-Za-z0-9_.:-]{1,80}|card-[0-9])$/.test(key)||!/^\d{1,5}$/.test(value)||Number(value)<1||Number(value)>10000))throw Error('Некорректный слой объекта.');
    }
    if(input.positions!==undefined){
      if(!input.positions||typeof input.positions!=='object'||Array.isArray(input.positions)||Object.keys(input.positions).length>50)throw Error('Некорректные позиции плашек.');
      out.positions={};
      for(const [key,p]of Object.entries(input.positions)){
        if(!/^(?:caption:[A-Za-z0-9_.:-]{1,80}|card-[0-9])$/.test(key)||!p||!Number.isFinite(p.x)||!Number.isFinite(p.y)||p.x<0||p.x>100||p.y<0||p.y>100)throw Error('Некорректная позиция плашки.');
        out.positions[key]={x:p.x,y:p.y};
      }
    }
    if (Object.keys(out.fields).length>250 || !Array.isArray(input.objects||[]) || (input.objects||[]).length>150) throw Error('Слишком много объектов.');
    for (const shape of input.objects||[]) {
      if (!['rect','circle','arrow','pencil','text'].includes(shape.kind)) throw Error('Неизвестный тип фигуры.');
      const item={id:textValue(shape.id,80),kind:shape.kind,color:/^#[0-9a-f]{6}$/i.test(shape.color)?shape.color:'#ff4b4b',stroke:bounded(Number(shape.stroke)||3,1,12)};
      for (const key of ['x','y','w','h']) {
        const value=shape[key]??0;if (!Number.isFinite(value)||Math.abs(value)>10000) throw Error('Некорректные координаты.');item[key]=value;
      }
      if (shape.kind==='text') {item.text=textValue(shape.text||'',600);item.fontSize=bounded(Number(shape.fontSize)||28,10,160);}
      if (shape.kind==='pencil') {
        if (!Array.isArray(shape.points)||shape.points.length<2||shape.points.length>1000) throw Error('Некорректная линия.');
        item.points=shape.points.map(p=>{if(!Array.isArray(p)||p.length!==2||p.some(n=>!Number.isFinite(n)||Math.abs(n)>10000))throw Error('Некорректная точка.');return [...p]});
      }
      out.objects.push(item);
    }
    if(out.objects.some(o=>!o.id)||new Set(out.objects.map(o=>o.id)).size!==out.objects.length)throw Error('Некорректные или повторяющиеся идентификаторы объектов.');
    if (input.captions!==undefined) {
      if (!Array.isArray(input.captions)||input.captions.length>30) throw Error('Допустимо до 30 плашек на слайде.');
      out.captions=input.captions.map(c=>{
        if(c.target!==undefined&&!/^card-[0-9]$/.test(c.target))throw Error('Некорректная картинка для плашки.');
        return {id:textValue(c.id,80),text:textValue(c.text,600),...(c.target?{target:c.target}:{})};
      });
      if(new Set(out.captions.map(c=>c.id)).size!==out.captions.length)throw Error('Повторяются идентификаторы плашек.');
    }
    const images=Object.entries(input.images||{});if(images.length>11)throw Error('Слишком много изображений в одном кадре.');
    for(const [key,image]of images){if(!/^(hero|card-[0-9])$/.test(key))throw Error('Неизвестное изображение кадра.');out.images[key]=imageTools.validate(image);}
    return out;
  }
  function validateDoc(input,options={}) {
    if (!input || ![1,2].includes(input.schemaVersion) || !input.scenes || typeof input.scenes!=='object' || Array.isArray(input.scenes)) throw Error('Это не файл правок презентации.');
    const out=emptyDoc();out.revision=typeof input.revision==='string'?input.revision.slice(0,120):'import';
    if (Object.keys(input.scenes).length>400) throw Error('Слишком много слайдов.');
    for (const [key,value] of Object.entries(input.scenes)) {
      if(key.length>1200 || ['__proto__','constructor','prototype'].includes(key))throw Error('Некорректный ключ.');
      out.scenes[key]=validateRecord(value);
      if(key.startsWith('$slide:')){
        const fields=out.scenes[key].fields;
        if(!/^C-[a-f0-9-]{36}$/i.test(key.slice(7))||!/^([1-9]|10)$/.test(fields.stage))throw Error('Некорректный добавленный слайд.');
        if(fields.needsMode!==undefined&&!['common','question','none'].includes(fields.needsMode))throw Error('Неизвестный режим потребностей.');
        for(const[name,label]of Object.entries(fields))if(name.startsWith('choice-')&&(!/^choice-([1-9]|1[0-9]|20)$/.test(name)||label.length>120))throw Error('Некорректный вариант ответа.');
        if(fields.needsMode==='question'&&(!fields.question?.trim()||!Object.entries(fields).some(([k,v])=>k.startsWith('choice-')&&v.trim())))throw Error('Добавьте вопрос и хотя бы один ответ.');
      }
      if(key.startsWith('$screen:')){
        if(!/^[A-Z][A-Z0-9.]{1,30}$/.test(key.slice(8)))throw Error('Некорректный экран.');
        const f=out.scenes[key].fields;
        if(!['none','common','question'].includes(f.needsMode||'none'))throw Error('Некорректный тип экрана.');
        if(f.needsMode==='question'&&(!f.question?.trim()||!Object.entries(f).some(([k,v])=>/^choice-/.test(k)&&v.trim())))throw Error('Добавьте вопрос и хотя бы один ответ.');
      }
      if(key.startsWith('$node:')){
        const f=out.scenes[key].fields;if(!/^N-[a-f0-9-]{36}$/i.test(key.slice(6))||!/^([1-9]|10)$/.test(f.stage)||f.kind!=='choice'||!f.title?.trim())throw Error('Некорректная развилка.');
      }
    }
    for (const [key,value] of Object.entries(input.layout||{})) {
      if(!/^[a-z-]{1,50}$/.test(key)||!Array.isArray(value)||value.length>200||value.some(v=>typeof v!=='string'||v.length>120))throw Error('Некорректный порядок блоков.');
      out.layout[key]=[...new Set(value)];
    }
    // Graph roots depend on hidden-slides too, regardless of JSON property order.
    if(!options.deferGraph&&getRouteModel())for(const key of Object.keys(out.layout))if(key==='route-links'||key.startsWith('story-links-'))out.layout[key]=getRouteModel().validate(out.layout[key],out,getRouteModel().stageFromKey(key));
    const assets=Object.entries(input.assets||{});if(assets.length>400)throw Error('Слишком много файлов изображений.');
    if(assets.length){out.assets={};for(const [src,dataUrl]of assets)out.assets[src]=imageTools.validate({src,dataUrl}).dataUrl;}
    return out;
  }
  return {validateRecord,validateDoc};
});
