/* Export the real author DOM as registered layers for native Resolve montage. */
const fs=require('fs'),path=require('path'),crypto=require('crypto'),{chromium}=require('playwright');
(async()=>{
 const out='outputs/maria-courtyard-film-rebuild-2026-12-19',src='content/meeting-2026-12-19/maria-courtyard-rebuild',plan=JSON.parse(fs.readFileSync(src+'/story-plan.json')),source=JSON.parse(fs.readFileSync(out+'/maria-source.json'));
 fs.mkdirSync(src+'/layers',{recursive:true});const b=await chromium.launch(require('../tests/browser-options.cjs')()),c=await b.newContext({viewport:{width:2400,height:1500}});
 await c.route('**/presentation-edits.json*',r=>r.fulfill({json:source,headers:{'X-Presenter-Test-Fixture':'1'}}));
 const p=await c.newPage();await p.goto('http://127.0.0.1:1315/?demo=1&workspace=marial');await p.waitForSelector('#editor-entry:not([disabled])');const manifest=[];
 for(const film of plan.films)for(const shot of film.shots){
  await p.evaluate(id=>PresenterSlideController.open(id),shot.scene);await p.waitForSelector('#stage [data-scene="'+shot.scene+'"]');
  if(shot.scene==='B06'){await p.locator('#authored-answers [data-answer="0"]').click();await p.locator('#authored-answers [data-answer="'+shot.answer+'"]').click();}
  await p.waitForFunction(()=>[...document.querySelectorAll('#stage img')].every(x=>x.complete&&x.naturalWidth));
  const tag=film.id+'-'+shot.id,authorPhoto=shot.photo;
  const geometry=await p.evaluate(({shot,film})=>{
   const source=document.querySelector('#stage .scene-frame'),bounds=source.getBoundingClientRect(),scale=1920/bounds.width;
   const wrapper=document.createElement('div');wrapper.id='movie-export';Object.assign(wrapper.style,{position:'fixed',zIndex:'2147483647',left:'0',top:'0',width:'1920px',height:'1080px',overflow:'hidden',background:'#EEF4F9',visibility:'visible'});
   const frame=source.cloneNode(true);frame.classList.add('export-source');Object.assign(frame.style,{position:'absolute',left:'0',top:'126px',width:bounds.width+'px',height:bounds.height+'px',transformOrigin:'0 0',transform:'scale('+scale+')',margin:'0',maxWidth:'none'});wrapper.append(frame);
   const originalLabels=[...source.querySelectorAll('.frame-note')],labels=[...frame.querySelectorAll('.frame-note')];
   labels.forEach((e,i)=>{const from=originalLabels[i]?.querySelector('span'),to=e.querySelector('span');if(from&&to){const s=getComputedStyle(from);for(const key of ['font-size','font-family','font-weight','line-height','background','padding','border-radius','color','box-shadow'])to.style.setProperty(key,s.getPropertyValue(key),'important');}if(!shot.keepCaptions.includes(i)||shot.factualCard)e.remove()});
   // In the universal editor SVGs are siblings on the full presentation canvas.
   // Register them to the photographed rectangle rather than assuming photo-local coordinates.
   frame.querySelectorAll('.annotation-layer').forEach(e=>e.remove());
   const svgs=[...new Set([...document.querySelectorAll('#stage [data-object]')].map(e=>e.closest('svg')))];
   for(const original of svgs){const s=original.getBoundingClientRect(),copy=original.cloneNode(true);Object.assign(copy.style,{position:'absolute',left:(s.left-bounds.left)+'px',top:(s.top-bounds.top)+'px',width:s.width+'px',height:s.height+'px'});frame.append(copy);}
   if(shot.factualCard)frame.querySelectorAll('.annotation-layer').forEach(e=>e.remove());
   const text=(value,style)=>{const d=document.createElement('div');d.textContent=value;Object.assign(d.style,{position:'absolute',fontFamily:'CoFo Sans,Arial,sans-serif',color:'#172E58',whiteSpace:'pre-wrap',...style});wrapper.append(d);return d};
   const header=document.createElement('div');header.className='movie-header';wrapper.append(header);
   const h1=text(shot.title,{left:'64px',top:'44px',fontSize:'44px',fontWeight:'600',lineHeight:'1.1',maxWidth:'1770px'});h1.className='movie-header';
   const kicker=text('Эко Бунино · '+({family:'Семейный вечер',active:'Движение у дома',calm:'Время для себя',pet:'С питомцем'}[film.id]),{left:'66px',top:'12px',fontSize:'20px',color:'#56708C'});kicker.className='movie-header';
   const footer=text(shot.detail,{left:'64px',top:'1034px',fontSize:'27px',maxWidth:'1790px',lineHeight:'1.15'});footer.className='movie-header';
   if(shot.illustration){const x=text('Иллюстрация сценария',{right:'48px',top:'12px',fontSize:'22px',padding:'8px 14px',borderRadius:'12px',background:'#172E58',color:'white'});x.className='movie-header';}
   if(shot.factualCard){
    const card=text('Забрать заказ в квартале\n\n«Мокрый нос»\nКуприна, 34к2\n\nПункт выдачи заказов\n\nАссортимент и режим работы\nуточняйте у оператора',{right:'72px',top:'198px',width:'660px',fontSize:'38px',lineHeight:'1.25',padding:'44px',borderRadius:'28px',background:'rgba(255,255,255,.97)',boxShadow:'0 12px 48px #142B4D33'});card.className='movie-header';
   }
   const style=document.createElement('style');style.id='movie-export-style';style.textContent='html,body{background:transparent!important}body>*:not(#movie-export):not(#movie-export-style){visibility:hidden!important}#movie-export,#movie-export *{animation:none!important;transition:none!important}';document.body.append(style,wrapper);
   return {width:bounds.width,height:bounds.height,scale,photo:source.querySelector('img')?.getAttribute('src'),captions:labels.length,arrowCount:frame.querySelectorAll('[data-object]').length,sourceSvgCount:svgs.length};
  },{shot,film});
  const locator=p.locator('#movie-export');await p.evaluate(()=>document.fonts.ready);
  await locator.screenshot({path:out+'/source-frames/'+tag+'-preview.png'});
  const saved={};
  for(const mode of ['photo','annotations','header']){
   await p.evaluate(mode=>{const w=document.getElementById('movie-export'),frame=w.querySelector('.export-source');w.style.background=mode==='photo'?'#EEF4F9':'transparent';frame.style.background=mode==='photo'?'#EEF4F9':'transparent';frame.style.visibility=mode==='header'?'hidden':'visible';frame.querySelectorAll('img').forEach(x=>x.style.visibility=mode==='photo'?'visible':'hidden');frame.querySelectorAll('.frame-notes,.frame-note,.annotation-layer').forEach(x=>x.style.visibility=mode==='annotations'?'visible':'hidden');w.querySelectorAll('.movie-header').forEach(x=>x.style.visibility=mode==='header'?'visible':'hidden');},mode);
   const filename=src+'/layers/'+tag+'-'+mode+'.png';await locator.screenshot({path:filename,omitBackground:true});saved[mode]=filename;
  }
  Object.assign(shot,saved);const data=fs.readFileSync(authorPhoto);manifest.push({film:film.id,shot:shot.id,sourceKey:shot.sourceKey,actualPhoto:authorPhoto,photoSha256:crypto.createHash('sha256').update(data).digest('hex'),geometry,layers:saved});
  await p.evaluate(()=>{document.getElementById('movie-export').remove();document.getElementById('movie-export-style').remove()});
 }
 fs.writeFileSync(src+'/motion-plan.json',JSON.stringify(plan,null,2));fs.writeFileSync(src+'/source-manifest.json',JSON.stringify(manifest,null,2));await b.close();console.log('Exported '+manifest.length+' registered photo/annotation/header sets');
})().catch(e=>{console.error(e);process.exit(1)});
