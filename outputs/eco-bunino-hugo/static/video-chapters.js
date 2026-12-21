/* Private chapter controls; only timestamps travel through the existing media protocol. */
((root,factory)=>{if(typeof module==='object'&&module.exports)module.exports=factory;else root.PresenterVideoChapters=factory(root);})(globalThis,(root)=>{
 'use strict';
 root ||= {};
 const plain=value=>String(value).replace(/ё/g,'е').replace(/Ё/g,'Е');
 const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
 function parse(raw,duration=Infinity){
  if(typeof raw!=='string'||raw.length>1200)throw Error('До 1200 символов для глав.');
  const lines=raw.split(/\r?\n/).map(s=>s.trim()).filter(Boolean);if(lines.length>24)throw Error('Не больше 24 глав.');
  const rows=lines.map(line=>{const m=/^(\d{1,3}):([0-5]\d)\s+(.{1,50})$/.exec(line);if(!m)throw Error('Формат: 00:00 Короткое название. До 50 символов в названии.');return{time:Number(m[1])*60+Number(m[2]),title:plain(m[3].trim())}});
  if(rows.some((r,i)=>!r.title||r.time>=duration||i&&r.time<=rows[i-1].time)||rows.length&&rows[0].time!==0)throw Error('Начните с 00:00. Время глав должно возрастать и быть меньше длины видео.');
  return rows;
 }
 const format=rows=>rows.map(r=>clock(r.time)+' '+r.title).join('\n');
 function defaults(src){return(root.PresenterVideoChapterData?.[src]||[[0,'Начало']]).map(([time,title])=>({time,title:plain(title)}));}
 function resolve(src,raw,duration=Infinity){try{return(raw===undefined?defaults(src):parse(raw)).filter(r=>r.time<duration)}catch{return[]}}
 function bind({panel,seek,jump}){
  const track=document.createElement('div');track.className='media-chapter-track';seek.before(track);track.append(seek);
  const marks=document.createElement('span');marks.className='media-chapter-marks';marks.setAttribute('aria-hidden','true');track.append(marks);
  const row=document.createElement('nav');row.className='media-chapter-buttons';row.setAttribute('aria-label','Главы видео');track.after(row);
  const edit=document.createElement('button');edit.type='button';edit.className='secondary media-chapter-edit';edit.textContent='Главы';edit.hidden=true;panel.querySelector('.manager-media-actions').append(edit);
  let signature='',dialog,video,currentRaw,currentKey;
  function close(){dialog?.close();dialog?.remove();dialog=undefined}
  function clear(){signature='';video=undefined;row.replaceChildren();marks.replaceChildren();row.hidden=true;edit.hidden=true;close()}
  function render(next,raw,policy={}){
   const replaced=video!==next||currentKey!==policy.key;if(replaced||!policy.editing||currentRaw!==raw)close();if(replaced)signature='';video=next;currentRaw=raw;currentKey=policy.key;edit.hidden=!policy.editing;
   const duration=Number.isFinite(video.duration)?video.duration:0,chapters=resolve(video.dataset.editorMediaSrc,raw,duration||Infinity),key=JSON.stringify([video.dataset.editorMediaSrc,raw,duration]);
   edit.disabled=!duration||Boolean(video.error);
   if(signature!==key){signature=key;row.replaceChildren();marks.replaceChildren();row.hidden=!chapters.length;
    for(let i=0;i<chapters.length;i++){const c=chapters[i],button=document.createElement('button');button.type='button';button.dataset.mediaChapter=String(c.time);button.textContent=c.title;button.title=clock(c.time)+' · '+c.title;button.setAttribute('aria-label',clock(c.time)+' '+c.title);button.style.flexGrow=String((chapters[i+1]?.time||duration||c.time+1)-c.time);button.disabled=!duration;button.onclick=()=>{if(video===next)jump(c.time)};row.append(button);
     if(c.time&&duration){const tick=document.createElement('i');tick.style.left=(c.time/duration*100)+'%';marks.append(tick)}
    }
   }
   const at=Math.max(0,chapters.findLastIndex(c=>c.time<=video.currentTime+.02));for(const [i,button]of [...row.children].entries()){if(i===at)button.setAttribute('aria-current','step');else button.removeAttribute('aria-current')}
  }
  edit.onclick=()=>{
   const editor=root.PresenterMediaChapterEditor;if(!video||!editor?.enabled())return;
   close();const target=video.dataset.editorImageTarget,stamp=currentKey,source=video.dataset.editorMediaSrc,selected=video;
   dialog=document.createElement('dialog');dialog.className='editor-dialog media-chapters-dialog';const form=document.createElement('form');
   const heading=document.createElement('h2');heading.textContent='Главы видео';const help=document.createElement('p');help.textContent='Одна глава на строку: 00:00 Короткое название. Первая начинается с 00:00. Пустое поле скроет главы.';
   const input=document.createElement('textarea');input.rows=8;input.maxLength=1200;input.setAttribute('aria-label','Время и названия глав');input.value=currentRaw===undefined?format(defaults(source)):currentRaw;
   const status=document.createElement('p');status.setAttribute('role','status');const buttons=document.createElement('div');buttons.className='media-chapter-dialog-actions';
   const cancel=document.createElement('button');cancel.type='button';cancel.className='secondary';cancel.textContent='Отмена';cancel.onclick=close;
   const reset=document.createElement('button');reset.type='button';reset.className='secondary';reset.textContent='По умолчанию';reset.onclick=()=>{input.value=format(defaults(source));status.textContent='Главы из монтажного плана. Нажмите «Сохранить главы».'};
   const save=document.createElement('button');save.type='submit';save.className='primary';save.textContent='Сохранить главы';buttons.append(reset,cancel,save);form.append(heading,help,input,status,buttons);dialog.append(form);document.body.append(dialog);
   form.onsubmit=e=>{e.preventDefault();try{if(video!==selected||stamp!==currentKey||!editor.enabled())throw Error('Слайд изменился. Откройте главы заново.');parse(input.value,Number.isFinite(video.duration)?video.duration:Infinity);editor.save(target,input.value);close()}catch(error){status.textContent=error.message}};dialog.showModal();input.focus();
  };
  return{render,clear};
 }
 return{parse,format,defaults,resolve,bind};
});
