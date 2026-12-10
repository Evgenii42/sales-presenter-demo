/* Descriptions of meeting choices only. No user values or DOM are stored in the shared document. */
((root,factory)=>{if(typeof module==='object'&&module.exports)module.exports=factory();else root.PresenterMeetingChoices=factory();})(globalThis,()=>{
 function catalog({doc,stages,visuals,infrastructure,experiences,overview,definition,key,titles}){
  const groups=[],configs=[infrastructure,...Object.values(experiences||{})].filter(Boolean);
  const title=id=>{for(const[k,r]of Object.entries(doc.scenes||{})){try{const p=JSON.parse(k);if(p[1]===id&&p[4]===0&&r.fields?.title)return r.fields.title;}catch{}}return doc.scenes?.['$slide:'+id]?.fields.title||doc.scenes?.['$node:'+id]?.fields.title||titles?.[id]?.title||id;};
  for(const stage of stages){
   const graph=definition(doc,stage.number),links=(doc.layout?.[key(stage.number)]||graph.links).map(line=>{const[from,to,mode]=line.split('|');return{from,to,mode};});
   for(const id of stage.scenes){
    const fields=doc.scenes?.[(id.startsWith('C-')?'$slide:':'$screen:')+id]?.fields;
    let options=[],question=title(id);
    if(fields){if(fields.needsMode==='question'){question=fields.question||question;options=Object.entries(fields).filter(([k,v])=>/^choice-\d+$/.test(k)&&v.trim()).map(([k,label])=>{const n=Number(k.slice(7));return{value:n,label,target:fields['next-'+n],transport:fields['transport-'+n],need:fields['import-need-'+n]};}).sort((a,b)=>a.value-b.value);}}
    else{
     const config=configs.find(c=>c.entry===id);
     if(config?.choices.length)options=config.choices.map(c=>({value:c.index,label:c.title,target:c.first,topic:c.topic}));
     else if(!overview(id)&&!config&&!['P04','U15'].includes(id))options=(visuals[id]||[]).flatMap((c,i)=>c?[{value:i+1,label:c.control,topic:c.topic,transport:id==='U05'?({1:'mt',2:'auto'})[i+1]:undefined}]:[]);
    }
    const outgoing=links.filter(e=>e.from===id);options=options.map(o=>({...o,target:o.target||outgoing.find(e=>e.mode==='answer'+o.value||o.transport&&e.mode===o.transport)?.to}));
    if(options.length)groups.push({id:'answer:'+id,kind:'answers',scene:id,stage:stage.number,title:question,options});
    const represented=new Set(options.map(o=>o.target).filter(Boolean));
    const extra=[...new Set(outgoing.filter(e=>outgoing.length>1&&!represented.has(e.to)).map(e=>e.to))];
    if(extra.length)groups.push({id:'target:'+id,kind:'targets',scene:id,stage:stage.number,title:question+' · дополнительные истории',options:extra.map(to=>({value:to,label:title(to),target:to}))});
   }
   for(const node of graph.choiceNodes){const targets=[...new Set(links.filter(e=>e.from===node.id).map(e=>e.to))];if(targets.length)groups.push({id:'target:'+node.id,kind:'targets',scene:node.id,stage:stage.number,title:node.title,options:targets.map(to=>({value:to,label:title(to),target:to}))});}
  }
  return groups;
 }
 return{catalog};
});
