/* Display policy only: keep authored snapshots, URLs and object IDs intact. */
(() => {
  'use strict';
  const plain = text => text.replace(/\u0451/g, '\u0435').replace(/\u0401/g, '\u0415');
  window.PresenterText = Object.freeze({plain});
  const attrs = ['title', 'alt', 'placeholder', 'aria-label'];
  const excluded = element => element?.closest('script,style,noscript,code,pre') ||
    (element?.isContentEditable && element.contains(document.activeElement));
  function normalize(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      if (!excluded(node.parentElement)) {
        const next = plain(node.data);
        if (next !== node.data) node.data = next;
      }
      return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE || excluded(node)) return;
    for (const attr of attrs) {
      const current = node.getAttribute(attr);
      if (current !== null && plain(current) !== current) node.setAttribute(attr, plain(current));
    }
    for (const child of node.childNodes) normalize(child);
  }
  normalize(document.documentElement);
  new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'childList') for (const node of record.addedNodes) normalize(node);
      else normalize(record.target);
    }
  }).observe(document.documentElement, {subtree:true, childList:true, characterData:true, attributes:true, attributeFilter:attrs});
  document.addEventListener('focusout', event => normalize(event.target));
})();
