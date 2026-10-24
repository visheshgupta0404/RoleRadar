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

const exportsForUsers=require('../src/jsi/static/exports.js');
assert.equal(exportsForUsers.csv([['a,b','a"b','line\nbreak',null,7]]),'\uFEFF"a,b","a""b","line\nbreak","","7"\r\n');
assert.equal(exportsForUsers.csv([['=SUM(A1:A2)',' +cmd','\t@evil','-bad']]),'\uFEFF"\'=SUM(A1:A2)","\' +cmd","\'\t@evil","\'-bad"\r\n');
const exportPosting={title:'Data Engineer',company:'Example, Inc.',location:'Remote, India',seniority:'unspecified',clean_text:'Python is required. SQL is not required.',visible_mentions:[{skill:'python',negated:false},{skill:'sql',negated:true}],cluster_members:[{source:'himalayas',url:'https://example.test/job'}],posted_at:null,observed_at:'2026-10-20T00:00:00Z',expires_at:null};
const exportReport={postings:[exportPosting],filters:{role:'data',level:'all'},coverage:{observed_to:'2026-10-20T00:00:00Z'},source_attribution:[{name:'Himalayas'}]};
const skillSheet=exportsForUsers.skillRows(exportReport,[{skill:'python',posting_count:1}],catalog,new Set(['python']));
assert.equal(skillSheet[1].length,skillSheet[0].length);
assert.deepEqual(skillSheet[1].slice(0,6),['Python','Programming languages',1,1,100,'Yes (self-reported)']);
assert.equal(skillSheet[1][6],'Data engineering');
const jobSheet=exportsForUsers.jobRows(exportReport,[exportPosting],catalog,'python');
assert.equal(jobSheet[1].length,jobSheet[0].length);
assert.equal(jobSheet[1][4],'Python');
assert.equal(jobSheet[1][6],'https://example.test/job');
assert.equal(jobSheet[1][13],'Python');
assert.equal(jobSheet[1][3],'Not specified in title');
const filteredSheet=exportsForUsers.jobRows({...exportReport,filters:{...exportReport.filters,source:'joa',work_mode:'hybrid'}},[{...exportPosting,work_mode:'hybrid'}],catalog,null);
assert.deepEqual(filteredSheet[1].slice(15,18),['hybrid','joa','hybrid']);
assert.equal(exportsForUsers.jobRows(exportReport,[],catalog,null).length,1);
assert.equal(exportsForUsers.skillRows({...exportReport,postings:[]},[],catalog,new Set()).length,1);
assert.equal(exportsForUsers.jobRows({...exportReport,mode:'synthetic'},[exportPosting],catalog,null)[1].at(-1),'Fictional demo data');
const safeReport=exportsForUsers.htmlReport({...exportReport,mode:'synthetic',generated_at:'2026-10-20T00:00:00Z',source_attribution:[{name:'<script>bad</script>',attribution:'javascript:alert(1)'}]},catalog,new Set(['python']),[{skill:'python',posting_count:1}]);
assert.ok(safeReport.startsWith('<!doctype html>'));
assert.ok(safeReport.includes('EXAMPLE ONLY'));
assert.ok(safeReport.includes('1 of 1 ads'));
assert.ok(safeReport.includes('https://example.test/job'));
assert.ok(safeReport.includes('&lt;script&gt;bad&lt;/script&gt;'));
assert.ok(!safeReport.includes('href="javascript:'));
assert.ok(!safeReport.includes('<script>'));
assert.ok(safeReport.includes('not human-validated'));
console.log('User exports passed: UTF-8, CSV escaping, formula safety, denominators, negation, filters, and empty samples.');
const flow=require('../src/jsi/static/flow.js');
const flowReport={postings:[posting([['python'],['sql'],['spark']])],filters:{role:'data'}};
const flowKnown=new Set(['python']);
const flowPriorities=nextSkills(countSkills(flowReport.postings),flowKnown);
const map=flow.model(flowReport,catalog,flowKnown,flowPriorities);
assert.deepEqual(map.skills,['Python']);
assert.deepEqual(map.options.map(option=>option.id),['sql','spark']);
assert.ok(map.options.every(option=>!flowKnown.has(option.id)));
assert.ok(flow.html(map,true).includes('data-flow-skill="sql"'));
assert.ok(flow.html(map).includes('href="#evidence-sql"'));
assert.ok(flow.html(map).includes('alternative learning leads'));
const emptyMap=flow.model({...flowReport,postings:[]},catalog,flowKnown,flowPriorities);
assert.deepEqual(emptyMap.options,[]);
assert.match(emptyMap.ending,/No matching job evidence/);
const complete=flow.model(flowReport,catalog,new Set(['python','sql','spark']),[]);
assert.match(complete.ending,/All detected skills are selected/);
assert.ok(!flow.html({...map,skills:['<img src=x onerror=alert(1)>']}).includes('<img'));
console.log('Personal flow passed: selected-skill exclusion, evidence links, alternatives, empty samples, and safe rendering.');

// Annotation reading breaks must never change immutable text or Python offsets.
const annotationText=require('../src/jsi/static/annotation-text.js');
for(const source of ['','  Requirements: Python\tand SQL.\nBenefits: Remote.  ', '🚀 Python. '.repeat(90)+'Qualifications: C++, C# and SQL.', '<script>source text</script>']) {
  const blocks=annotationText.blocks(source);
  assert.equal(blocks.map(block=>block.text).join(''),source);
  blocks.forEach(block=>assert.equal(source.slice(block.start,block.end),block.text));
}
const source='🚀 Build Python and SQL pipelines. Python is preferred.';
assert.deepEqual(annotationText.span(source,9,15),{start:8,end:14,evidence:'Python'});
assert.equal(annotationText.span(source,10,15),null); // broken first word
assert.equal(annotationText.span(source,9,14),null); // broken last word
assert.equal(annotationText.span(source,1,2),null); // half an emoji
assert.equal(annotationText.span(source,-1,4),null);
assert.equal(annotationText.span(source,3,3),null);
assert.deepEqual(annotationText.span('  SQL  ',0,7),{start:2,end:5,evidence:'SQL'});
assert.deepEqual(annotationText.span('C++ and C#',0,3),{start:0,end:3,evidence:'C++'});
assert.deepEqual(annotationText.span('C++ and C#',8,10),{start:8,end:10,evidence:'C#'});
assert.equal(annotationText.span('PostgreSQL',7,10),null);
console.log('Annotation text: lossless reading breaks, Unicode offsets and partial-word rejection pass.');
const flattened='## Company OverviewExample builds data.## Job TitleData Engineer## LocationIndia## Key Responsibilities* Build SQL pipelines.* Use Python.## Required Skills* SQL and Python.';
const markdownBlocks=annotationText.blocks(flattened);
assert.equal(markdownBlocks.map(block=>block.text).join(''),flattened);
assert.equal(markdownBlocks.filter(block=>block.kind==='heading').length,5);
assert.equal(markdownBlocks.filter(block=>block.kind==='bullet').length,3);

const jobSummary=require('../src/jsi/static/job-summary.js');
const quick=jobSummary.summarize('## Company OverviewMarketing filler.## Experience Required6-8 years## Key Responsibilities* Build API pipelines.* Monitor failures.* Support users.## Required Skills* Python and SQL are required.* Spark is preferred.## BenefitsGreat office.');
assert.equal(quick.length,5);
assert.deepEqual(quick[0],{label:'Experience excerpt',text:'6-8 years'});
assert.ok(quick.some(item=>item.text==='Python and SQL are required.'));
assert.ok(quick.some(item=>item.text==='Spark is preferred.'));
assert.ok(!quick.some(item=>/Marketing|Great office/.test(item.text)));
assert.deepEqual(jobSummary.summarize(''),[]);
assert.ok(jobSummary.summarize('Requirements: Python is not required. Preferred qualifications: SQL is a bonus.').some(item=>item.text==='Python is not required.'));
assert.ok(jobSummary.summarize('Preferred qualifications: SQL is a bonus.').every(item=>item.label.startsWith('Preferred')));
const longSummary=jobSummary.summarize('Responsibilities: '+('Build reliable pipelines with Unicode 🚀 support. '.repeat(40)));
assert.ok(longSummary.every(item=>Array.from(item.text).length<=180));
assert.ok(!JSON.stringify(longSummary).includes('\ufffd'));
assert.deepEqual(jobSummary.summarize('No details provided.'),[{label:'Source highlight',text:'No details provided.'}]);
console.log('Concise source highlights: bounded excerpts, negation, preferred context, no invented experience and empty data pass.');
const joaExportPosting={...exportPosting,cluster_members:[{source:'joa',url:'https://example.test/employer-job'}]};
const joaExportReport={...exportReport,postings:[joaExportPosting],source_attribution:[{id:'joa',name:'Job Opportunities API',credit:'Data: Job Opportunities API',attribution:'https://jobopportunitiesapi.org'}]};
assert.match(exportsForUsers.jobRows(joaExportReport,[joaExportPosting],catalog,null)[1][7],/Data: Job Opportunities API \(https:\/\/jobopportunitiesapi.org\)/);
assert.match(exportsForUsers.skillRows(joaExportReport,[{skill:'python',posting_count:1}],catalog,new Set())[1][9],/Data: Job Opportunities API/);
assert.match(exportsForUsers.htmlReport(joaExportReport,catalog,new Set(),[]),/href="https:\/\/jobopportunitiesapi.org\/" rel="noopener noreferrer">Data: Job Opportunities API<\/a>/);
const filteredJobUrl=navigation.url('/jobs','data','all','python','joa','hybrid');
const filteredJobRoute=navigation.parse(filteredJobUrl);
assert.equal(filteredJobRoute.source,'joa');assert.equal(filteredJobRoute.workMode,'hybrid');assert.equal(filteredJobRoute.skill,'python');
assert.equal(navigation.parse('/report?source=joa&work_mode=hybrid').source,'all');
assert.equal(navigation.parse('/jobs?source=__proto__&work_mode=imaginary').workMode,'all');
assert.ok(!navigation.url('/skills','data','all',null,'joa','onsite').includes('work_mode'));
console.log('Job source/work-mode filters round-trip in URLs without leaking profile skills.');

const roleTools=require('../src/jsi/static/role-tools.js');
for(const role of roleTools.catalog){
  assert.equal(navigation.preferences(JSON.stringify({role:role.id})).role,role.id);
  assert.equal(navigation.parse(navigation.url('/report',role.id)).role,role.id);
  assert.equal(exportsForUsers.role(role.id),role.label);
  assert.equal(flow.model({...flowReport,filters:{role:role.id}},catalog,new Set(),[]).target,role.label);
}
assert.deepEqual(nextSkills([{skill:'python',posting_count:99},{skill:'javascript',posting_count:2},{skill:'html',posting_count:1}],new Set(),'frontend').map(x=>x.skill),['html','javascript','python']);
assert.deepEqual(nextSkills([{skill:'python',posting_count:1},{skill:'java',posting_count:8}],new Set(),'backend').map(x=>x.skill),['java','python']);
