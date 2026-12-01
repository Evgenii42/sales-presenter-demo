const fs = require('fs');
const path = require('path');
const vm = require('vm');
const crypto = require('crypto');
const source = path.resolve(__dirname, '../eco-bunino-hugo/static');
const context = vm.createContext({});
const files = ['audience-story.js', 'story-public.js', 'story-manager.js', 'revised-copy.js', 'gemini-copy.js', 'gemini-manager-copy.js'];
const hashes = {};
for (const file of files) {
  const content = fs.readFileSync(path.join(source, file), 'utf8');
  hashes[file] = crypto.createHash('sha256').update(content).digest('hex');
  vm.runInContext(content, context);
}
// Mirror show.js: revisedCopy first, then provider maps using that working text.
const snapshot = vm.runInContext(`(() => {
  const copyText = value => {
    const working = revisedCopy[value] || value;
    if (Object.hasOwn(geminiCopy,working)) return geminiCopy[working];
    if (Object.hasOwn(geminiManagerCopy,working)) return geminiManagerCopy[working];
    if (working.startsWith('«') && working.endsWith('»')) return '«' + copyText(working.slice(1,-1)) + '»';
    return working;
  };
  const publicText = copyText;
  const privateText = copyText;
  return Object.fromEntries(['P01','P04','U03','U05','U08','U09','U10','U19','U20'].map(id => [id, {
    title: publicText(audienceScenes[id][0]),
    visual: audienceScenes[id][1],
    captions: audienceScenes[id][2].map(publicText),
    context: publicText(publicStory.scenes[id].context),
    manager: managerStory.scenes[id] ? Object.fromEntries(Object.entries(managerStory.scenes[id]).map(([k,v])=>[k,typeof v === 'string' ? privateText(v) : v])) : null
  }]));
})()`, context);
fs.writeFileSync(path.join(__dirname, 'baseline-current.json'), JSON.stringify({date:'2026-11-15', label:'Текущая редакция Gemini в прототипе, не новый API-прогон', hashes, scenes:snapshot}, null, 2));
console.log('Saved baseline for', Object.keys(snapshot).length, 'scenes');
