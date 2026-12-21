/* Logical three-way merge. No mutation of inputs and no last-writer-wins conflicts. */
((root,factory)=>{const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PresenterMerge=api;})(globalThis,()=>{
  'use strict';
  const MISSING=Symbol('missing'),unsafe=new Set(['__proto__','constructor','prototype']);
  const copy=v=>v===MISSING?MISSING:JSON.parse(JSON.stringify(v));
  function canonical(v){if(v===MISSING)return'!missing';if(Array.isArray(v))return'['+v.map(canonical).join(',')+']';if(v&&typeof v==='object')return'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canonical(v[k])).join(',')+'}';return JSON.stringify(v);}
  const equal=(a,b)=>canonical(a)===canonical(b),object=v=>v!==MISSING&&v!==null&&typeof v==='object'&&!Array.isArray(v),at=(v,k)=>object(v)&&Object.hasOwn(v,k)?v[k]:MISSING;
  const payload=d=>({schemaVersion:2,scenes:d.scenes||{},layout:d.layout||{}});
  function merge(base,versions,resolutions={}){
    const conflicts=[],labels=versions.map(v=>v.label),docs=versions.map(v=>payload(v.doc));
    function conflict(path,b,values,reason='Один и тот же элемент изменен по-разному'){
      const key=JSON.stringify(path),chosen=resolutions[key],options=[{label:'base',title:'Общая база',value:b},...values.map((value,i)=>({label:labels[i],title:labels[i],value}))];
      const selected=options.find(o=>o.label===chosen);
      conflicts.push({key,path,reason,resolved:Boolean(selected),options:options.map(o=>({label:o.label,title:o.title,exists:o.value!==MISSING,...(o.value===MISSING?{}:{value:copy(o.value)})}))});
      return copy(selected?selected.value:b);
    }
    function walk(path,b,values){
      const changed=values.filter(v=>!equal(v,b)),unique=changed.filter((v,i)=>!changed.slice(0,i).some(other=>equal(v,other)));
      if(!unique.length)return copy(b);if(unique.length===1)return copy(unique[0]);
      if(unique.includes(MISSING))return conflict(path,b,values,'Удаление пересекается с изменением');
      if(path.at(-2)==='images')return conflict(path,b,values,'Разные медиа или настройки одного визуала');
      if(unique.every(object)&&(b===MISSING||object(b))){
        const out={},keys=new Set([...(object(b)?Object.keys(b):[]),...values.filter(object).flatMap(Object.keys)]);
        for(const key of keys){if(unsafe.has(key))throw Error('Недопустимый ключ в документе');const v=walk([...path,key],at(b,key),values.map(x=>at(x,key)));if(v!==MISSING)out[key]=v;}return out;
      }
      if(unique.every(Array.isArray)&&(b===MISSING||Array.isArray(b))){
        const arrays=[b===MISSING?[]:b,...values.map(v=>v===MISSING?[]:v)],last=path.at(-1);
        if(['objects','captions'].includes(last)&&arrays.every(a=>a.every(x=>object(x)&&typeof x.id==='string')&&new Set(a.map(x=>x.id)).size===a.length)){
          const maps=arrays.map(a=>Object.fromEntries(a.map(x=>[x.id,x]))),merged=walk([...path,'$items'],maps[0],maps.slice(1));
          const original=arrays[0].map(x=>x.id),orders=arrays.slice(1).map(a=>a.map(x=>x.id)),existing=new Set(original);
          const relative=order=>order.filter(id=>existing.has(id)&&Object.hasOwn(merged,id));
          const changedOrders=orders.filter(order=>!equal(relative(order),relative(original))),distinct=changedOrders.filter((v,i)=>!changedOrders.slice(0,i).some(x=>equal(relative(x),relative(v))));
          let order=distinct.length>1?conflict([...path,'$order'],original,orders,'Разный порядок одних и тех же объектов'):distinct[0]||original;
          order=[...new Set([...order,...orders.flat(),...Object.keys(merged)])].filter(id=>Object.hasOwn(merged,id));return order.map(id=>merged[id]);
        }
        if(path[0]==='layout'&&(last==='route-links'||last.startsWith('story-links-'))&&arrays.every(a=>a.every(x=>typeof x==='string'&&x.split('|').length===3))){
          const group=a=>{const out={};for(const line of a){const[from,to,mode]=line.split('|'),key=from+'|'+mode;(out[key]||=[]).push(to);}for(const key in out)out[key].sort();return out;};
          const grouped=walk([...path,'$transitions'],group(arrays[0]),arrays.slice(1).map(group));return Object.entries(grouped).flatMap(([key,targets])=>{const[from,mode]=key.split('|');return targets.map(to=>from+'|'+to+'|'+mode);});
        }
        if(path[0]==='layout'&&['hidden-slides','skipped-slides'].includes(last)){
          const ids=[...new Set(arrays.flat())],sets=arrays.map(a=>new Set(a));return ids.filter(id=>walk([...path,id],sets[0].has(id),sets.slice(1).map(s=>s.has(id))));
        }
      }
      return conflict(path,b,values);
    }
    const candidate=walk([],payload(base),docs);
    // A caption's text and position are separate JSON fields but one visible object.
    for(const[key,scene]of Object.entries(base.scenes||{})){
      const crossed=(scene.captions||[]).some(c=>{
        const values=docs.map(d=>at(d.scenes,key)),removed=values.map(v=>object(v)&&Array.isArray(v.captions)&&!v.captions.some(item=>item.id===c.id));
        const moved=values.map(v=>object(v)&&!equal(at(v.positions||{},'caption:'+c.id),at(scene.positions||{},'caption:'+c.id)));
        return removed.some((r,i)=>r&&moved.some((m,j)=>m&&j!==i&&!removed[j]));
      });
      if(crossed){const selected=conflict(['scenes',key,'$caption-placement'],scene,docs.map(d=>at(d.scenes,key)),'Один автор удаляет плашку, другой перемещает ее. Выберите вариант слайда.');if(selected===MISSING)delete candidate.scenes[key];else candidate.scenes[key]=selected;}
    }
    // Hiding a screen must not silently conceal the other author's edits to it.
    for(const visibilityKey of ['hidden-slides','skipped-slides']){
    const hidden=new Set(base.layout?.[visibilityKey]||[]),allHidden=new Set(docs.flatMap(d=>d.layout[visibilityKey]||[]));
    for(const id of allHidden){
      if(hidden.has(id))continue;
      const relevant=key=>{if(key===('$slide:'+id)||key===('$node:'+id)||key===('$screen:'+id)||key===('$label:'+id))return true;try{return JSON.parse(key)[1]===id;}catch{return false;}};
      const hides=docs.map(d=>(d.layout[visibilityKey]||[]).includes(id)),edits=docs.map(d=>[...new Set([...Object.keys(base.scenes||{}),...Object.keys(d.scenes)])].filter(relevant).some(key=>!equal(at(d.scenes,key),at(base.scenes||{},key))));
      if(hides.some((value,i)=>value&&edits.some((edited,j)=>edited&&j!==i&&!hides[j]))){
        const value=conflict(['layout',visibilityKey,'$screen:'+id],false,hides,'Один автор удаляет экран, другой меняет его');
        const out=new Set(candidate.layout[visibilityKey]||[]);if(value)out.add(id);else out.delete(id);candidate.layout[visibilityKey]=[...out];
      }
    }
    }
    return{doc:{...candidate,revision:'merge-preview'},conflicts,unresolved:conflicts.filter(c=>!c.resolved).length};
  }
  function changes(base,doc){
    const rows=[];function visit(path,a,b){if(equal(a,b))return;if(object(a)&&object(b)){for(const key of new Set([...Object.keys(a),...Object.keys(b)]))visit([...path,key],at(a,key),at(b,key));}else rows.push({path,kind:a===MISSING?'added':b===MISSING?'removed':'changed'});}visit([],payload(base),payload(doc));return rows;
  }
  return{merge,changes,equal,payload};
});
