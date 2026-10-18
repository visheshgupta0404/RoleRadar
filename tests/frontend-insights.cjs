const assert = require('node:assert/strict');
const {countSkills,nextSkills}=require('../src/jsi/static/insights.js');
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
