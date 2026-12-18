const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const out=__dirname,sources=JSON.parse(fs.readFileSync(out+'/sources.json','utf8')),b=await chromium.launch(require('../../tests/browser-options.cjs')()),rendered={};
 try{
  for(const id of Object.keys(sources)){
   const c=await b.newContext({viewport:{width:1600,height:1100}}),p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
   await p.goto(`https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=${id}&v=0.35.2`);await p.waitForSelector('#editor-entry:not([disabled])');await p.locator('#chapters [data-story-stage="3"]').click();await p.waitForSelector('#stage [data-scene=U01]');rendered[id]={sha:sources[id].sha,slides:[],errors};
   for(const scene of ['U01','U02','U03','U04']){
    await p.waitForSelector(`#stage [data-scene=${scene}]`);await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(i=>i.complete&&i.naturalWidth>0));
    const data=await p.evaluate(()=>({scene:document.querySelector('#stage [data-scene]')?.dataset.scene,title:document.querySelector('#stage h1')?.textContent,intro:document.querySelector('#stage .company-intro')?.textContent,context:document.querySelector('#stage [data-scene-context]')?.textContent,captions:[...document.querySelectorAll('#stage .frame-note>span')].map(x=>x.textContent),images:[...document.querySelectorAll('#stage img')].map(x=>x.src),cue:document.querySelector('#cue')?.textContent,action:document.querySelector('#cue-action')?.textContent,proof:document.querySelector('#cue-proof')?.textContent,stageText:document.querySelector('#stage')?.innerText,needs:document.querySelector('#lead-fields')?.innerText,next:document.querySelector('#next-slide-preview')?.textContent}));
    const record=Object.entries(sources[id].records).find(([k])=>JSON.parse(k)[1]===scene&&JSON.parse(k)[4]===0)?.[1];
    if(record?.fields.title&&data.title!==record.fields.title)throw Error(id+' '+scene+' stale title');
    if(record?.images.hero&&!data.images.some(src=>src.includes(record.images.hero.src)))throw Error(id+' '+scene+' stale image');
    rendered[id].slides.push(data);await p.screenshot({path:`${out}/${id}-${scene}.png`,fullPage:true});
    if(scene!=='U04')await p.locator('#next').click();
   }
   console.log(JSON.stringify({workspace:id,slides:rendered[id].slides.map(s=>({scene:s.scene,title:s.title,captions:s.captions,next:s.next})),errors}));await c.close();
  }
 }finally{fs.writeFileSync(out+'/rendered.json',JSON.stringify(rendered,null,2));await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
