/* Fit the authored content, rather than a fixed empty 1000px page tail. */
(() => {
  const stage = document.getElementById('stage');
  if (!stage) return;
  let queued = false;
  const observer = new ResizeObserver(schedule);
  let observed = [];
  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(fit);
  }
  function fit() {
    queued = false;
    const slide = stage.querySelector('.presentation-canvas');
    if (!slide) return;
    // Whole-slide drawings use the original coordinate system. Never reflow them.
    const fixed = document.body.classList.contains('editor-on') ||
      !!slide.querySelector(':scope > .annotation-layer [data-object]');
    slide.classList.toggle('content-fit', !fixed);
    const blocks = [...slide.children].filter(n => n instanceof HTMLElement && getComputedStyle(n).display !== "none");
    if (blocks.length !== observed.length || blocks.some((n, i) => n !== observed[i])) {
      observer.disconnect();
      observed = blocks;
      blocks.forEach(n => observer.observe(n));
      observer.observe(stage);
    }
    const height = fixed ? 1000 : Math.max(100, ...blocks.map(n => n.offsetTop + n.offsetHeight)) + 24;
    const value = `${height}px`;
    if (slide.style.getPropertyValue('--content-height') !== value) slide.style.setProperty('--content-height', value);
    window.sizeSharedSlide?.();
  }
  new MutationObserver(schedule).observe(stage, {subtree:true, childList:true, characterData:true});
  new MutationObserver(schedule).observe(document.body, {attributes:true, attributeFilter:['class']});
  stage.addEventListener('load', schedule, true);
  stage.addEventListener('loadedmetadata', schedule, true);
  // Publication gate dispatches after reconciliation, before revealing the stage.
  window.addEventListener('presenter:publication', fit);
  document.fonts?.ready.then(schedule);
  schedule();
})();
