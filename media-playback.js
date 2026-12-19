/* Video control state contains no manager answers and is scoped to the current frame. */
(() => {
  'use strict';
  const bound=new WeakSet(),pending=new Map(),owned=new Set();
  const slot=value=>JSON.stringify([value.key,value.target]);
  function state(stage,key,source){const video=source||stage.querySelector('video[data-editor-media-src]');return video?{key,target:video.dataset.editorImageTarget,src:video.dataset.editorMediaSrc,time:video.currentTime||0,paused:video.paused,rate:video.playbackRate,loop:video.loop,at:Date.now()}:null;}
  function apply(stage,key,value){
    if(!value||value.key!==key||typeof value.src!=='string'||!Number.isFinite(value.time)||value.time<0||value.time>86400||!Number.isFinite(value.rate)||value.rate<.25||value.rate>4||typeof value.paused!=='boolean')return;
    for(const[id,item]of pending)if(item.key!==key)pending.delete(id);
    pending.set(slot(value),value);const video=[...stage.querySelectorAll('video[data-editor-media-src]')].find(v=>v.dataset.editorMediaSrc===value.src&&v.dataset.editorImageTarget===value.target);if(!video)return;
    const update=()=>{if(pending.get(slot(value))!==value||!video.isConnected)return;const reviewed=video.dataset.playbackReview==='v1';let time=value.time;if(!value.paused&&Number.isFinite(value.at))time+=Math.max(0,Math.min(10,(Date.now()-value.at)/1000))*value.rate;if(Number.isFinite(video.duration))time=video.loop&&video.duration?time%video.duration:Math.min(time,video.duration);const final=reviewed&&!value.loop&&Number.isFinite(video.duration)&&time>=video.duration-.03;if(Math.abs(video.currentTime-time)>.35||final)try{video.currentTime=time;}catch{}video.playbackRate=value.rate;video.loop=Boolean(value.loop);if(value.paused||final)video.pause();else video.play().catch(error=>{if(reviewed&&(error.name!=='NotAllowedError'||pending.get(slot(value))!==value||!video.isConnected))return;video.muted=true;video.play().catch(()=>{});});};
    if(video.readyState)update();else video.addEventListener('loadedmetadata',update,{once:true});
  }
  function bind(stage,config){
    // Removing a video from the slide does not unload its decoder or network.
    // Release only detached nodes; current/reparented media keeps its state.
    for(const video of owned)if(!video.isConnected){
      owned.delete(video);video.pause();video.removeAttribute('src');video.load();
    }
    for(const video of stage.querySelectorAll('video[data-editor-media-src]')){
      owned.add(video);
      video.dataset.playbackReview=config.review?'v1':'';
      if(!config.manager&&config.review){const signature=slot({key:config.key(),target:video.dataset.editorImageTarget})+video.dataset.editorMediaSrc;if(video.dataset.playbackReadyKey!==signature){video.dataset.playbackReadyKey=signature;config.request?.();video.addEventListener('loadedmetadata',()=>{if(video.isConnected&&video.dataset.playbackReadyKey===signature)config.request?.();},{once:true});}}
      if(bound.has(video))continue;bound.add(video);
      video.addEventListener('error',()=>{if(!video.isConnected)return;video.setAttribute('aria-label','Видео не удалось воспроизвести. Проверьте файл WebM.');document.dispatchEvent(new CustomEvent('presenter:media-error',{detail:'Видео не удалось воспроизвести. Проверьте файл WebM.'}));});
      if(config.manager){let last=0;const send=event=>{if(!video.isConnected)return;if(event.type==='timeupdate'&&performance.now()-last<500)return;last=performance.now();const value=state(stage,config.key(),video);if(value)config.send(value);};for(const event of ['play','pause','seeked','ratechange','ended','timeupdate'])video.addEventListener(event,send);}
      else {const value=pending.get(slot({key:config.key(),target:video.dataset.editorImageTarget}));if(value)apply(stage,config.key(),value);}
    }
  }
  window.PresenterMediaPlayback={state,apply,bind};
})();
