/* Manager-only controls; presentation canvases contain media without native chrome. */
(() => {
  if(document.body.dataset.role!=='manager')return;
  const stage=document.getElementById('stage'),panel=document.getElementById('media-controls');
  if(!stage||!panel)return;
  const play=panel.querySelector('[data-media-play]'),replay=panel.querySelector('[data-media-replay]'),seek=panel.querySelector('[data-media-seek]'),time=panel.querySelector('[data-media-time]'),rate=panel.querySelector('[data-media-rate]'),select=panel.querySelector('[data-media-target]'),status=panel.querySelector('[data-media-status]');
  const bound=new WeakSet();let active,dragging=false,queued=false;
  const clock=value=>{const seconds=Math.max(0,Math.floor(value||0));return Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');};
  function update(){
    if(!active?.isConnected){refresh();return;}
    const duration=Number.isFinite(active.duration)?active.duration:0;
    play.textContent=active.paused?'Воспроизвести':'Пауза';
    play.disabled=active.seeking;replay.disabled=!duration||active.seeking;seek.disabled=!duration||active.seeking;
    seek.max=String(duration);if(!dragging)seek.value=String(active.currentTime||0);
    time.textContent=clock(dragging?Number(seek.value):active.currentTime)+' / '+clock(duration);
    rate.value=String(active.playbackRate);
    const message=active.error?'Не удалось воспроизвести видео. Попробуйте открыть слайд заново.':active.seeking?'Переходим к выбранному моменту…':!duration?'Загружаем видео…':'';
    if(status.textContent!==message)status.textContent=message;
  }
  function refresh(){
    const videos=[...stage.querySelectorAll('video[data-editor-media-src]')];panel.hidden=!videos.length;
    if(!videos.length){active=undefined;return;}
    if(!videos.includes(active))active=videos.find(v=>v.dataset.editorImageTarget===active?.dataset.editorImageTarget)||videos[0];
    const signature=JSON.stringify(videos.map(v=>v.dataset.editorImageTarget));
    if(select.dataset.items!==signature){select.replaceChildren(...videos.map((v,i)=>new Option('Видео '+(i+1),v.dataset.editorImageTarget)));select.dataset.items=signature;}
    select.hidden=videos.length<2;select.value=active.dataset.editorImageTarget;
    for(const video of videos){
      if(bound.has(video))continue;bound.add(video);
      for(const event of ['loadedmetadata','loadeddata','durationchange','play','pause','timeupdate','seeking','seeked','ended','ratechange','error'])video.addEventListener(event,()=>{if(video===active)update();});
    }
    update();
  }
  function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh();});}
  async function start(video){try{await video.play();}catch(error){if(video===active&&error.name!=='AbortError')status.textContent='Не удалось запустить видео. Нажмите «Воспроизвести» еще раз.';}}
  play.onclick=()=>{const video=active;if(!video)return;if(video.paused)start(video);else video.pause();};
  replay.onclick=()=>{const video=active;if(!video||video.seeking)return;video.pause();if(video.currentTime<.05){start(video);return;}video.addEventListener('seeked',()=>{if(video===active)start(video);},{once:true});video.currentTime=0;update();};
  seek.oninput=()=>{dragging=true;time.textContent=clock(Number(seek.value))+' / '+clock(active?.duration);};
  seek.onchange=()=>{dragging=false;if(active&&!active.seeking&&Number.isFinite(active.duration))active.currentTime=Math.max(0,Math.min(active.duration,Number(seek.value)));update();};
  rate.onchange=()=>{if(active)active.playbackRate=Number(rate.value);};
  select.onchange=()=>{active=[...stage.querySelectorAll('video[data-editor-media-src]')].find(v=>v.dataset.editorImageTarget===select.value);update();};
  new MutationObserver(schedule).observe(stage,{childList:true,subtree:true});
  refresh();
})();
