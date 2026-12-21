/* Reuse real two-window acceptance with isolated evidence and added slow sync checks. */
const fs=require('fs');
let source=fs.readFileSync('tools/check-metro-paths-v2.cjs','utf8').replaceAll('outputs/metro-paths-v2-2026-12-19','outputs/metro-label-spacing-2026-12-19').replace('http://127.0.0.1:1343/','http://127.0.0.1:1315/');
source=source.replace('async function seek(t)',`for(const speed of [0.5,0.75]){await p.locator('[data-media-speed="'+speed+'"]').click();await q.waitForFunction(s=>document.querySelector('#stage video')?.playbackRate===s,speed);check('Client receives private slow speed '+speed,await p.locator('#stage video').evaluate((v,s)=>v.playbackRate===s,speed))}
 async function seek(t)`);
eval(source);
