const fs=require('node:fs'),assert=require('node:assert/strict'),{plan}=require('../story-sequence.js');
const doc=JSON.parse(fs.readFileSync('workspaces/nikitas/presentation-edits.json')),
 clips=JSON.parse(fs.readFileSync('content/meeting-2026-12-22/nikita-b6-parts/manifest.json')).clips;
assert.equal(clips.length,18);
const branches=[6,4,2,3,2].map((n,i)=>Array.from({length:n},(_,k)=>'S6'+(i+1)+'.'+(k+1))),skipped=new Set(doc.layout['skipped-slides']);
const edges=doc.layout['story-links-six'].map(s=>{const [from,to,mode]=s.split('|');return {from,to,mode}});
for(let mask=1;mask<32;mask++){
 const selected=branches.flatMap((b,i)=>mask&(1<<i)?[i+1]:[]);
 const targets=id=>id==='B06'?selected.map(n=>edges.find(e=>e.from===id&&e.mode==='answer'+n).to):edges.filter(e=>e.from===id).map(e=>e.to);
 const actual=plan('B06','B07',edges,targets).filter(id=>!skipped.has(id));
 assert.deepEqual(actual,['B06',...selected.flatMap(n=>branches[n-1]),'B07']);
}
for(const clip of clips){
 const key=Object.keys(doc.scenes).find(k=>{try{let p=JSON.parse(k);return p[1]===clip.scene&&p[4]===0}catch{return false}}),record=doc.scenes[key];
 assert.equal(record.images.hero.src,clip.src);assert.equal(record.images.hero.loop,false);assert.equal(record.images.hero.fit,'contain');
 assert.equal(record.fields['video-autostart-delay-ms'],'2000');assert.equal(record.fields['video-autostart-once'],'meeting');assert.equal(record.fields['route-review'],'v1');
 assert(!skipped.has(clip.scene));assert.equal(clip.outFrame-clip.inFrame,clip.frames);
 const bytes=fs.readFileSync(clip.src);assert.equal(require('node:crypto').createHash('sha256').update(bytes).digest('hex'),clip.sha256);
 assert.equal(clip.hasAudio,false); // The supplied MP4 masters have no audio streams.
}
console.log('31 ordered branch combinations and 18 immutable nonlooping clip records passed');
