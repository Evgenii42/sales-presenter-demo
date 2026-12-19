/* An editorial comparison desk, deliberately separate from the customer screen. */
(async()=>{
 const response=await fetch('story-review-data.json');if(!response.ok)throw Error('Не удалось загрузить исследование');
 const data=await response.json(),nav=document.querySelector('#stages'),pathChoices=new Map();let selected=1,mode='current';
 const text=(id,value)=>document.getElementById(id).textContent=value;
 function render(){
  const b=data.blocks.find(b=>b.stage===selected);
  for(const btn of nav.children)btn.setAttribute('aria-pressed',String(Number(btn.dataset.stage)===selected));
  text('stage-title',b.stage+'. '+b.name);text('priority',b.priority+' · РЕДАКТОРСКИЙ ПРИОРИТЕТ');
  for(const key of ['job','keep','problem','bridge','visual'])text(key,b[key]);
  text('copy',b[mode]);text('next',b.nextAction);text('known',b.knownNeed);
  document.querySelector('#screenshot').src='media/story-review/stage-'+selected+'.jpg';
  const list=document.querySelector('#alternatives');list.replaceChildren();for(const a of b.alternatives){const li=document.createElement('li');li.textContent=a;list.append(li)}
  const paths=(data.paths||[]).filter(p=>p.stage===selected),pathView=document.querySelector('#path-view'),pathSelect=document.querySelector('#path-choice');pathView.hidden=!paths.length;pathSelect.replaceChildren();
  const names={4:{1:'Общественный транспорт',2:'Автомобиль'},5:{1:'Для детей',2:'Спорт',3:'Магазины и сервисы',4:'Медицина'},6:{1:'С детьми',2:'Активный отдых',3:'Спокойный отдых',4:'С питомцем'}};
  for(const [i,path]of paths.entries()){const option=document.createElement('option');option.value=i;option.textContent=path.choices.map(n=>names[selected][n]).join(' + ');pathSelect.append(option)}
  const showPath=()=>{const path=paths[Number(pathSelect.value)];if(!path)return;pathChoices.set(selected,Number(pathSelect.value));const sec=Math.round(path.distinctFilmSeconds);text('path-time',path.slides.length+' экранов · '+Math.floor(sec/60)+' мин '+String(sec%60).padStart(2,'0')+' с разных фильмов. Повторный ручной просмотр добавит время.');const flow=document.querySelector('#path-slides');flow.replaceChildren();for(const slide of path.slides){const tag=document.createElement('span');tag.textContent=slide.title||slide.id;flow.append(tag)}};
  pathSelect.value=String(pathChoices.get(selected)||0);pathSelect.onchange=showPath;showPath();
  document.querySelectorAll('[data-mode]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode)));
 }
 for(const b of data.blocks){const button=document.createElement('button');button.type='button';button.dataset.stage=b.stage;button.textContent=b.stage+'. '+b.name;button.addEventListener('click',()=>{selected=b.stage;render()});nav.append(button)}
 for(const button of document.querySelectorAll('[data-mode]'))button.addEventListener('click',()=>{mode=button.dataset.mode;render()});render();
 for(const m of data.media){
  const article=document.createElement('article');article.className='film';const h=document.createElement('h3');h.textContent=m.title;article.append(h);
  const p=document.createElement('p');p.textContent=m.description;article.append(p);
  const grid=document.createElement('div');grid.className='grid';
  for(const variant of [{name:m.beforeName||'Раньше',path:m.before,seconds:m.beforeSeconds,kind:m.beforeKind},{name:'Новый вариант',path:m.path,seconds:m.seconds,chapters:m.chapters}]){
   const box=document.createElement('div'),label=document.createElement('p');label.textContent=variant.name+(variant.seconds===null?' · статичный кадр':' · '+variant.seconds+' с');box.append(label);
   if(variant.kind==='image'){const img=document.createElement('img');img.src=variant.path;img.alt='Исходное фото акустического экрана';img.className='shot';box.append(img);grid.append(box);continue}
   const video=document.createElement('video');video.controls=true;video.preload='metadata';video.playsInline=true;video.muted=true;video.src=variant.path;video.setAttribute('aria-label',m.title+' - '+variant.name);box.append(video);
   video.addEventListener('play',()=>document.querySelectorAll('video').forEach(v=>{if(v!==video)v.pause()}));
   if(variant.chapters){const chapters=document.createElement('div');chapters.className='chapters';for(const row of variant.chapters){const btn=document.createElement('button');btn.type='button';btn.textContent=row[1];btn.dataset.seek=row[0];btn.title=row[0]+' с';btn.addEventListener('click',()=>{if(Number.isFinite(video.duration))video.currentTime=row[0]});chapters.append(btn)}box.append(chapters)}
   grid.append(box);
  }
  article.append(grid);const note=document.createElement('p');note.className='subtle';note.textContent=m.limitations;article.append(note);document.querySelector('#films').append(article);
 }
})().catch(error=>{const p=document.createElement('p');p.setAttribute('role','alert');p.textContent=error.message;document.querySelector('main').append(p)});
