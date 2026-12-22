module.exports=()=>{
  window.visibleFrames=[];
  function sample(){
    const stage=document.querySelector('#stage'),title=stage?.querySelector('h1')?.textContent;
    if(title&&stage.getBoundingClientRect().width&&getComputedStyle(stage).visibility!=='hidden'&&window.visibleFrames.at(-1)?.title!==title)
      window.visibleFrames.push({title,ms:Math.round(performance.now())});
    requestAnimationFrame(sample);
  }
  requestAnimationFrame(sample);
};
