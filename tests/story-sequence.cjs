const assert=require('node:assert/strict'),{plan}=require('../outputs/eco-bunino-hugo/static/story-sequence.js');
const parse=lines=>lines.map(s=>{const[from,to]=s.split('|');return{from,to};});
function run(lines,selected){const e=parse(lines);return plan('root','exit',e,id=>selected[id]||e.filter(n=>n.from===id).map(n=>n.to));}
assert.deepEqual(run(['root|a','root|b','a|a2','a2|merge','b|b2','b2|merge','merge|exit'],{}),['root','a','a2','b','b2','merge','exit']);
assert.deepEqual(run(['root|a','root|b','a|a2','a2|merge','b|b2','b2|merge','merge|exit'],{root:['b','a']}),['root','b','b2','a','a2','merge','exit']);
assert.deepEqual(run(['root|a','root|b','a|tail','b|tail','tail|merge','merge|exit'],{}),['root','a','b','tail','merge','exit']);
assert.deepEqual(run(['root|a','root|b','a|x','a|y','x|inner','y|inner','inner|merge','b|merge','merge|exit'],{}),['root','a','x','y','inner','b','merge','exit']);
assert.deepEqual(run(['root|a','root|b','a|merge','b|merge','merge|exit'],{a:[]}),['root','a']);
assert.deepEqual(run(['root|a','root|b','a|merge','b|merge','merge|exit'],{root:['a']}),['root','a','merge','exit']);
assert.deepEqual(run(['root|a','root|b','a|merge','b|merge','merge|exit'],{root:[]}),['root']);
assert.deepEqual(run(['root|a','root|b','a|b','a|x','x|merge','b|merge','merge|exit'],{a:['x']}),['root','a','x','b','merge','exit']);
console.log('8 ordered branch/merge/blocked/nested sequence checks passed');
