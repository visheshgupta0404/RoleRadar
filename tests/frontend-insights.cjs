const assert = require('node:assert/strict');
const {countSkills,nextSkills,filterCatalog,descriptionBlocks,excerptBounds}=require('../src/jsi/static/insights.js');
const posting=mentions=>({visible_mentions:mentions.map(([skill,negated=false])=>({skill,negated}))});
const skills=countSkills([
  posting([['sql'],['sql'],['python'],['docker',true]]),
  posting([['sql'],['spark'],['docker',true]]),
]);
assert.deepEqual(skills,[{skill:'sql',posting_count:2},{skill:'python',posting_count:1},{skill:'spark',posting_count:1}]);
assert.deepEqual(nextSkills(skills,new Set(['sql'])).map(x=>x.skill),['python','spark']);
assert.deepEqual(nextSkills(skills,new Set(['sql','python','spark'])),[]);
assert.deepEqual(countSkills([]),[]);
assert.deepEqual(nextSkills([{skill:'spark',posting_count:10},{skill:'sql',posting_count:1}],new Set()).map(x=>x.skill),['sql','spark']);
console.log('Frontend calculations passed: per-ad counts, negation exclusion, profile gaps, empty data, foundation ordering.');
const catalog=[
  {id:'python',label:'Python',category:'Programming languages',aliases:['Python']},
  {id:'cpp',label:'C++',category:'Programming languages',aliases:['C++']},
  {id:'sql',label:'SQL',category:'Query languages',aliases:['SQL']},
  {id:'postgresql',label:'PostgreSQL',category:'Databases & storage',aliases:['PostgreSQL','Postgres']},
];
assert.deepEqual(filterCatalog(catalog,'Query languages','').map(x=>x.id),['sql']);
assert.deepEqual(filterCatalog(catalog,'Query languages',' C++ ').map(x=>x.id),['cpp']);
assert.deepEqual(filterCatalog(catalog,'Programming languages','postgres').map(x=>x.id),['postgresql']);
assert.deepEqual(filterCatalog(catalog,'Query languages','no-such-skill'),[]);
const text='About the role: We build reliable data products. '+
  'You will develop pipelines and help the team maintain them. '.repeat(35)+
  'Requirements: Python and SQL. Benefits: Flexible hours. <script>alert(1)</script> 🚀';
const blocks=descriptionBlocks(text);
assert.ok(blocks.length>5);
assert.equal(blocks.map(b=>b.text).join(' ').replace(/\s+/g,' ').trim(),text.replace(/\s+/g,' ').trim());
assert.ok(blocks.every(b=>b.text.length<=480));
assert.deepEqual(blocks.filter(b=>b.kind==='heading').map(b=>b.text),['About the role:','Requirements:','Benefits:']);
assert.deepEqual(descriptionBlocks(''),[]);
assert.deepEqual(descriptionBlocks('Python is required.'),[{kind:'paragraph',text:'Python is required.'}]);
console.log('Picker category/alias search and lossless description reading blocks passed.');
const chars=Array.from('🚀 We maintain reliable pipelines. '.repeat(12)+'Python is required. '+ 'Build reliable applications. '.repeat(20));
const mentionStart=chars.join('').indexOf('Python')-12; // Twelve emoji use two UTF-16 units each.
const mention={start:mentionStart,end:mentionStart+6};
const bounds=excerptBounds(chars,mention);
assert.equal(chars.slice(mention.start,mention.end).join(''),'Python');
assert.ok(bounds.start<=mention.start && bounds.end>=mention.end);
assert.match(chars[bounds.start-1],/\s/);
assert.match(chars[bounds.end],/\s/);
assert.equal(excerptBounds(Array.from('x'.repeat(1000)),null).end,320);
const bullets=descriptionBlocks('Responsibilities: •Build pipelines. •Test recovery.');
assert.deepEqual(bullets.map(b=>b.kind),['heading','bullet','bullet']);
assert.equal(bullets.map(b=>b.text).join(' '),'Responsibilities: •Build pipelines. •Test recovery.');

const navigation=require('../src/jsi/static/navigation.js');
assert.deepEqual(navigation.preferences('{broken'),{role:'data',level:'all',known:[]});
assert.deepEqual(navigation.preferences(JSON.stringify({role:'ml',level:'entry',known:['sql','sql',null,'../bad','python']})),{role:'ml',level:'entry',known:['sql','python']});
assert.equal(navigation.url('/jobs','ml','entry','python'),'/jobs?role=ml&level=entry&skill=python');
assert.equal(navigation.url('/profile','ml','entry','python'),'/profile');
assert.equal(navigation.parse('/jobs?role=ml&level=entry&skill=python').path,'/jobs');
assert.equal(navigation.parse('/report?role=bad&level=bad').role,'data');
assert.equal(navigation.parse('/report?role=bad&level=bad').level,'all');
assert.equal(navigation.parse('/jobs?skill=python').role,null);
assert.equal(navigation.parse('/not-a-page').path,null);
assert.equal(navigation.parse('/__proto__').path,null);
assert.throws(()=>navigation.url('/__proto__'));
assert.equal(navigation.parse('/report?skill=python').skill,null);
assert.equal(new URL(navigation.url('/report','ml','entry'),'http://localhost').searchParams.has('known'),false);
for(const path of Object.keys(navigation.pages)) assert.equal(navigation.parse(navigation.url(path,'ml','entry')).path,path);
console.log('Navigation URLs, invalid-route rejection, profile restore, and filter round-trips passed.');
