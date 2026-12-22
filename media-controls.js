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
  function cancelAutomatic(manual=false){if(!automatic)return;clearTimeout(automatic.timer);automatic.timer=undefined;automatic.download?.abort();if(manual)automatic.manual=true;}
  function downloadCompleteFile(job){
    if(job.loading||job.complete||job.downloadError)return;
    job.loading=true;job.download=new AbortController();const src=job.video.getAttribute('src')||job.video.currentSrc;
    (async()=>{
      try{
        if(!/^(data:|blob:)/.test(src)){const response=await fetch(src,{cache:'force-cache',credentials:'omit',signal:job.download.signal});if(!response.ok)throw Error('HTTP '+response.status);const bytes=await response.arrayBuffer();if(!bytes.byteLength||bytes.byteLength>20*1024*1024)throw Error('Invalid video size');}
        if(automatic!==job||job.manual||job.download.signal.aborted)return;
        job.complete=true;job.readyAt=performance.now();job.video.dataset.autoReadyAt=String(job.readyAt);job.video.dispatchEvent(new Event('presenter:full-media-ready'));update();
      }catch(error){if(error.name!=='AbortError'&&automatic===job){job.downloadError=true;update();}}
      finally{job.loading=false;}
    })();
  }
  function maybeAutomatic(){
    if(!policy.review||policy.delay!==2000||!active){cancelAutomatic();automatic=undefined;return;}
    if(!automatic||automatic.video!==active||automatic.key!==policy.key){cancelAutomatic();automatic={video:active,key:policy.key,manual:false,started:false};}
    if(policy.editing){cancelAutomatic(true);return;}
    if(automatic.manual||automatic.started||active.error||!active.paused)return;
    if(policy.once&&shown.has(active.dataset.editorMediaSrc)){status.textContent='Этот ролик уже показан. Можно повторить его или перейти дальше.';return;}
    if(!automatic.complete){downloadCompleteFile(automatic);status.textContent=automatic.downloadError?'Полная загрузка не подтверждена. Нажмите «Воспроизвести», чтобы начать.':'Видео загружается. Можно нажать «Воспроизвести», чтобы начать раньше.';return;}
    if(active.readyState<2){status.textContent='Файл загружен. Подготавливаем видео…';return;}
    if(automatic.timer){status.textContent='Видео загружено. Автозапуск через 2 секунды.';return;}
    const job=automatic;
    status.textContent='Видео загружено. Автозапуск через 2 секунды.';
    job.timer=setTimeout(()=>{job.timer=undefined;if(automatic!==job||active!==job.video||!active.isConnected||policy.editing||job.manual||policy.key!==job.key)return;job.started=true;start(active);},Math.max(0,2000-(performance.now()-job.readyAt)));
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
      for(const event of ['loadedmetadata','loadeddata','progress','canplaythrough','durationchange','play','pause','timeupdate','seeking','seeked','ended','ratechange','error'])video.addEventListener(event,()=>{if(video===active)update();});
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
