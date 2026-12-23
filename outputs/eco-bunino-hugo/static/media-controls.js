/* Manager-only controls; presentation canvases contain media without native chrome. */
(() => {
  if(document.body.dataset.role!=='manager')return;
  const stage=document.getElementById('stage'),panel=document.getElementById('media-controls');
  if(!stage||!panel)return;
  const play=panel.querySelector('[data-media-play]'),replay=panel.querySelector('[data-media-replay]'),seek=panel.querySelector('[data-media-seek]'),time=panel.querySelector('[data-media-time]'),rate=panel.querySelector('[data-media-rate]'),select=panel.querySelector('[data-media-target]'),status=panel.querySelector('[data-media-status]');
  const bound=new WeakSet(),shown=new Set();let active,dragging=false,queued=false,policy={},automatic;
  const speeds=document.createElement('span');speeds.className='manager-media-speeds';speeds.hidden=true;speeds.setAttribute('aria-label','Скорость видео');rate.after(speeds);
  for(const value of [0.5,0.75,1,1.5]){const button=document.createElement('button');button.type='button';button.className='secondary';button.dataset.mediaSpeed=String(value);button.textContent=String(value).replace('.',',')+'×';button.onclick=()=>{if(active)active.playbackRate=value;update();};speeds.append(button);}
  const chapters=window.PresenterVideoChapters?.bind({panel,seek,jump:time=>{if(!active||!Number.isFinite(active.duration)||active.seeking)return;cancelAutomatic(true);active.currentTime=Math.min(time,active.duration);update();}});
  function cancelAutomatic(manual=false){if(automatic&&manual)automatic.manual=true;}
  function markComplete(job){
    const video=job.video,buffer=video.buffered;
    const complete=/^(data:|blob:)/.test(job.src)||Number.isFinite(video.duration)&&video.duration>0&&buffer.length===1&&buffer.start(0)<=.05&&buffer.end(0)>=video.duration-.05;
    if(!complete||video.readyState<2||video.dataset.autoReadyAt)return;
    video.dataset.autoReadyAt=String(performance.now());video.dispatchEvent(new Event('presenter:full-media-ready'));
  }
  function maybeAutomatic(){
    if(!policy.review||!active){automatic=undefined;return;}
    const src=active.getAttribute('src')||active.currentSrc;
    if(!automatic||automatic.video!==active||automatic.key!==policy.key||automatic.src!==src){
      delete active.dataset.autoReadyAt;automatic={video:active,key:policy.key,src,manual:false,started:false};
    }
    if(policy.editing){cancelAutomatic(true);return;}
    markComplete(automatic);
    if(automatic.manual||automatic.started||active.error||active.ended||!active.paused)return;
    if(policy.once&&shown.has(active.dataset.editorMediaSrc)){status.textContent='Этот ролик уже показан. Можно повторить его или перейти дальше.';return;}
    if(active.readyState<3&&!(active.readyState>=2&&/^(data:|blob:)/.test(src))){status.textContent='Видео загружается…';return;}
    if(!active.isConnected)return;
    automatic.started=true;start(active);
  }
  const clock=value=>{const seconds=Math.max(0,Math.floor(value||0));return Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');};
  function update(){
    if(!active?.isConnected){refresh();return;}
    const duration=Number.isFinite(active.duration)?active.duration:0;
    play.textContent=active.paused?'Воспроизвести':'Пауза';
    play.disabled=active.seeking;replay.disabled=!duration||active.seeking;seek.disabled=!duration||active.seeking;
    seek.max=String(duration);if(!dragging)seek.value=String(active.currentTime||0);
    time.textContent=clock(dragging?Number(seek.value):active.currentTime)+' / '+clock(duration);
    chapters?.render(active,policy.chapterOverrides?.[active.dataset.editorImageTarget],policy);
    rate.value=String(active.playbackRate);
    rate.hidden=Boolean(policy.review);speeds.hidden=!policy.review;
    for(const button of speeds.children)button.setAttribute('aria-pressed',String(Number(button.dataset.mediaSpeed)===active.playbackRate));
    const message=active.error?'Не удалось воспроизвести видео. Попробуйте открыть слайд заново.':active.seeking?'Переходим к выбранному моменту…':!duration?'Загружаем видео…':'';
    if(status.textContent!==message)status.textContent=message;
    maybeAutomatic();
  }
  function refresh(){
    const videos=[...stage.querySelectorAll('video[data-editor-media-src]')];panel.hidden=!videos.length;
    if(!videos.length){active=undefined;cancelAutomatic();automatic=undefined;chapters?.clear();return;}
    if(!videos.includes(active))active=videos.find(v=>v.dataset.editorImageTarget===active?.dataset.editorImageTarget)||videos[0];
    const signature=JSON.stringify(videos.map(v=>v.dataset.editorImageTarget));
    if(select.dataset.items!==signature){select.replaceChildren(...videos.map((v,i)=>new Option('Видео '+(i+1),v.dataset.editorImageTarget)));select.dataset.items=signature;}
    select.hidden=videos.length<2;select.value=active.dataset.editorImageTarget;
    for(const video of videos){
      if(bound.has(video))continue;bound.add(video);
      video.addEventListener('play',()=>{if(video===active&&policy.once)shown.add(video.dataset.editorMediaSrc);});
      for(const event of ['loadedmetadata','loadeddata','progress','canplay','canplaythrough','durationchange','play','pause','timeupdate','seeking','seeked','ended','ratechange','error'])video.addEventListener(event,()=>{if(video===active)update();});
    }
    update();
  }
  function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh();});}
  async function start(video){try{await video.play();}catch(error){if(video===active&&error.name!=='AbortError')status.textContent='Не удалось запустить видео. Нажмите «Воспроизвести» еще раз.';}}
  play.onclick=()=>{const video=active;if(!video)return;cancelAutomatic(true);if(video.paused)start(video);else video.pause();};
  replay.onclick=()=>{const video=active;if(!video||video.seeking)return;cancelAutomatic(true);video.pause();if(video.currentTime<.05){start(video);return;}video.addEventListener('seeked',()=>{if(video===active)start(video);},{once:true});video.currentTime=0;update();};
  seek.oninput=()=>{dragging=true;time.textContent=clock(Number(seek.value))+' / '+clock(active?.duration);};
  seek.onchange=()=>{dragging=false;cancelAutomatic(true);if(active&&!active.seeking&&Number.isFinite(active.duration))active.currentTime=Math.max(0,Math.min(active.duration,Number(seek.value)));update();};
  rate.onchange=()=>{if(active)active.playbackRate=Number(rate.value);};
  select.onchange=()=>{active=[...stage.querySelectorAll('video[data-editor-media-src]')].find(v=>v.dataset.editorImageTarget===select.value);update();};
  new MutationObserver(schedule).observe(stage,{childList:true,subtree:true});
  document.addEventListener('presenter:media-policy',event=>{policy=event.detail||{};refresh();});
  refresh();
})();
