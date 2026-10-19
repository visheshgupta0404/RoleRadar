"use strict";
const el=id=>document.getElementById(id);
const make=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const known=new Set();
let catalog=[],state=null,selected=null,pageSize=3,category="Programming languages",busy=false;
const roleName=role=>role==='data'?'Data engineering':'AI / ML engineering';
const levelName=level=>({all:'all experience levels, including senior roles',entry:'junior / entry titles only',senior:'senior / lead titles only',unspecified:'titles without an experience level'})[level];
const skillName=id=>catalog.find(s=>s.id===id)?.label||id;
const date=value=>value?new Date(value).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'}):'Not provided';
const exercises={etl:'Extract records from a public API, transform them into a clean table and load them into SQLite. Add a check for missing or duplicated rows.',python:'Try loading a CSV, cleaning missing values and summarizing it with Python.',sql:'Try filtering, joining and aggregating two tables with SQL.',git:'Try tracking changes on a branch and writing a clear commit message.',airflow:'Try scheduling a small pipeline with retries and a clear failure alert.',dbt:'Try building two SQL models with a data test and documented dependencies.',apache_spark:'Try transforming a dataset and comparing its output with a SQL baseline.'};
function profile(){
  const query=el('profile-search').value.trim();
  const groups=[...new Set(catalog.map(s=>s.category))];
  const buttons=groups.map(name=>{
    const button=make('button',name,'category-button');
    button.type='button';button.disabled=busy;
    button.setAttribute('aria-pressed',String(!query&&category===name));
    button.addEventListener('click',()=>{category=name;el('profile-search').value='';profile();});
    return button;
  });
  el('skill-categories').replaceChildren(...buttons);
  const choices=RoleRadarInsights.filterCatalog(catalog,category,query);
  el('category-title').textContent=query?'Search results · all categories':category;
  el('category-count').textContent=`${choices.length} ${choices.length===1?'skill':'skills'}`;
  const legend=make('legend','Skills I already know','sr-only');
  el('profile').replaceChildren(legend);
  choices.forEach(skill=>{
    const wrap=make('label',undefined,'check'),input=document.createElement('input');
    input.type='checkbox';input.value=skill.id;input.checked=known.has(skill.id);input.disabled=busy;
    input.addEventListener('change',()=>{input.checked?known.add(skill.id):known.delete(skill.id);updateProfile();});
    wrap.append(input,make('span',skill.label));el('profile').append(wrap);
  });
  if(!choices.length)el('profile').append(make('p','No matching skill. Try another name.','muted'));
}
function updateProfile(){
  el('profile-count').textContent=known.size?`${known.size} ${known.size===1?'skill':'skills'} selected`:'No skills selected · starting from scratch';
  el('clear-skills').hidden=!known.size;
  el('selected-skills').replaceChildren(...[...known].map(id=>{
    const button=make('button',`${skillName(id)} ×`,'selected-chip');
    button.type='button';button.disabled=busy;button.setAttribute('aria-label',`Remove ${skillName(id)}`);
    button.addEventListener('click',()=>{known.delete(id);profile();updateProfile();});
    return button;
  }));
  if(state&&!el('workspace').hidden){renderRecommendations();el('report-context').textContent=`${levelName(state.filters.level)} · ${known.size} ${known.size===1?'skill':'skills'} selected`;}
}
function selectEvidence(skill){selected=skill;pageSize=3;renderSkills();evidence();el('evidence-section').scrollIntoView({behavior:'smooth',block:'start'});el('evidence-title').setAttribute('tabindex','-1');el('evidence-title').focus({preventScroll:true});}
function renderRecommendations(){
  const skills=RoleRadarInsights.countSkills(state.postings),remaining=RoleRadarInsights.nextSkills(skills,known);
  el('known-count').textContent=known.size;el('skill-count').textContent=remaining.length;
  el('gaps').replaceChildren();el('next-title').textContent=known.size?'Your next three skills':'Start with these skills';
  if(!state.postings.length){el('next-title').textContent='We need more evidence for this target';el('gaps').append(make('p','No skill priorities can be suggested from an empty sample.','muted'));return;}
  if(!remaining.length){el('gaps').append(make('p',"You've selected every skill found in this sample. That doesn't prove job readiness. Read the descriptions to check depth and experience.",'muted'));return;}
  remaining.slice(0,3).forEach((s,i)=>{
    const card=make('article',undefined,'recommendation');card.append(make('span',`0${i+1}`,'recommendation-number'),make('h3',skillName(s.skill)),make('p',`Mentioned in ${s.posting_count} of ${state.postings.length} job ads`,'evidence-stat'));
    const foundation=['python','sql'].includes(s.skill);
    card.append(make('p',foundation?'Foundation skill':'Recurring in this sample','muted'));
    const button=make('button','See job evidence →','secondary');button.type='button';button.addEventListener('click',()=>selectEvidence(s.skill));card.append(button);
    const task=make('details');task.append(make('summary','One way to practise'),make('p',exercises[s.skill]||`Build a small working example with ${skillName(s.skill)} and explain when you'd use it. Use the job evidence to decide how much depth you need.`,'muted'));card.append(task);el('gaps').append(card);
  });
}
function safeLink(url,text){try{const parsed=new URL(url);if(!['https:','http:'].includes(parsed.protocol))return make('span',text);const a=make('a',text);a.href=parsed.href;a.target='_blank';a.rel='noopener noreferrer';return a;}catch{return make('span',text);}}
function evidence(){
  el('evidence').replaceChildren();el('evidence-title').textContent=selected?`${skillName(selected)}: what the job ads say`:'Read the job evidence';el('clear-evidence').hidden=!selected;
  const postings=state.postings.filter(p=>!selected||p.visible_mentions.some(m=>m.skill===selected&&!m.negated));
  el('evidence-count').textContent=`${postings.length} job ads`;
  if(!postings.length)el('evidence').append(make('p','No matching job evidence in this report.','muted'));
  postings.slice(0,pageSize).forEach(p=>{
    const card=make('article',undefined,'evidence-card');card.append(make('h3',p.title),make('p',`${p.company} · ${p.location}`,'meta'));
    const mentions=p.visible_mentions.filter(m=>!selected||m.skill===selected),chars=Array.from(p.clean_text);
    const first=mentions.find(m=>!m.negated)||mentions[0];
    const {start:lo,end:hi}=RoleRadarInsights.excerptBounds(chars,first);
    const quote=make('blockquote');let cursor=lo;if(lo)quote.append(document.createTextNode('… '));
    mentions.filter(m=>m.start>=lo&&m.end<=hi).sort((a,b)=>a.start-b.start).forEach(m=>{if(m.start<cursor)return;quote.append(document.createTextNode(chars.slice(cursor,m.start).join('')),make('mark',chars.slice(m.start,m.end).join('')));cursor=m.end;});
    quote.append(document.createTextNode(chars.slice(cursor,hi).join('')+(hi<chars.length?' …':'')));card.append(quote);
    const categories=[...new Set(mentions.map(m=>m.negated?'explicitly negated':({required:'looks required',preferred:'looks preferred',mentioned:'mentioned in context',unclear:'requirement unclear'})[m.requirement_class]))];

    const full=make('details',undefined,'job-details');
    full.append(make('summary','Read full description'));
    const body=make('div',undefined,'description-body');
    body.append(make('p',`Automatic labels: ${categories.join(' · ')||'no matching skills'}. Verify against the source.`,'meta'));
    let list=null;
    RoleRadarInsights.descriptionBlocks(p.clean_text).forEach(block=>{
      if(block.kind==='bullet'){
        if(!list){list=make('ul');body.append(list);}
        list.append(make('li',block.text.replace(/^•\s*/,'')));
      }else{
        list=null;body.append(make(block.kind==='heading'?'h4':'p',block.text));
      }
    });
    body.append(make('p',`Posted: ${date(p.posted_at)} · Collected: ${date(p.observed_at)} · Source expiry: ${p.expires_at?date(p.expires_at):'not provided'}`,'meta'));
    full.append(body);card.append(full);
    const links=make('div',undefined,'source-links');p.cluster_members.forEach((m,i)=>links.append(safeLink(m.url,`View original on ${m.source==='himalayas'?'Himalayas':m.source}${i?' · additional source':''} ↗`)));card.append(links);el('evidence').append(card);
  });el('more').hidden=postings.length<=pageSize;
}
function renderSkills(){
  el('skills').replaceChildren();RoleRadarInsights.countSkills(state.postings).forEach(s=>{const row=make('button',undefined,'skill-row');row.type='button';row.setAttribute('aria-pressed',String(selected===s.skill));const track=make('span',undefined,'track'),fill=make('span',undefined,'fill');fill.style.width=`${s.posting_count/state.postings.length*100}%`;track.append(fill);row.append(make('span',skillName(s.skill)),track,make('span',`${s.posting_count} / ${state.postings.length}`,'fraction'));row.addEventListener('click',()=>selectEvidence(s.skill));el('skills').append(row);});
}
async function requestReport(role,level){const params=new URLSearchParams({role,level,extractor:'rules'});const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),20000);try{const response=await fetch(`/api/report?${params}`,{signal:abort.signal});if(!response.ok)throw new Error('Report unavailable');const data=await response.json();if(data.market!=='india')throw new Error('Incorrect market');return data;}finally{clearTimeout(timeout);}}
function setBusy(value){busy=value;document.querySelectorAll('#builder input,#builder select,#builder button').forEach(n=>n.disabled=value);el('refresh').textContent=value?'Building your report…':'Build my report →';el('workspace').setAttribute('aria-busy',String(value));}
function showError(){el('error').hidden=false;el('error').textContent='Your report could not load. Your selections are still here. Select “Build my report” to try again. If this page stops opening, use “Open RoleRadar.cmd” in the project folder to restart it.';}
async function build(){
  setBusy(true);el('error').hidden=true;el('workspace').hidden=true;el('changed').hidden=true;
  try{
    state=await requestReport(el('role').value,el('level').value);catalog=state.taxonomy;selected=null;pageSize=3;
    el('count').textContent=state.coverage.posting_count;el('report-title').textContent=`${roleName(state.filters.role)} · India`;
    el('report-context').textContent=`${levelName(state.filters.level)} · ${known.size} ${known.size===1?'skill':'skills'} selected`;
    el('mode').textContent=state.mode==='synthetic'?'EXAMPLE ONLY · Fictional job ads. These are not real market findings.':`${state.coverage.posting_count} job ads in your report · Remote roles explicitly listing India. ${state.coverage.posting_count<30?'Small sample: use this to explore, not to draw market-wide conclusions.':''}`;
    el('empty').hidden=Boolean(state.postings.length);el('evidence-section').hidden=!state.postings.length;
    el('next-help').hidden=!state.postings.length;el('coverage-detail').textContent=`${state.coverage.source_record_count} source records, grouped into ${state.coverage.posting_count} job ads after consolidating identical text. Last collected: ${date(state.coverage.observed_to)}. Source expiry dates are available for ${state.coverage.source_expiry_known} of ${state.coverage.source_record_count} records; known expired ads are excluded. This sample does not cover all Indian jobs, onsite/hybrid work or fresher hiring.`;
    el('freshness').textContent=state.coverage.observed_to&&Date.now()-new Date(state.coverage.observed_to).getTime()>48*3600000?'This sample is more than 48 hours old. Original listings may have changed.':'Original listings may have changed since collection. Check them before applying.';
    el('limitations').replaceChildren(...state.limitations.map(t=>make('li',t)));el('attribution').replaceChildren();state.source_attribution.forEach(s=>{const p=make('p');p.append(safeLink(s.attribution,`Data source: ${s.name}`));el('attribution').append(p);});
    el('workspace').hidden=false;renderRecommendations();renderSkills();evidence();el('export').disabled=false;
    el('workspace').scrollIntoView({behavior:'smooth',block:'start'});el('report-title').setAttribute('tabindex','-1');el('report-title').focus({preventScroll:true});
  }catch{state=null;el('workspace').hidden=true;el('export').disabled=true;showError();}finally{setBusy(false);profile();updateProfile();}
}
function download(name,text,mime){const url=URL.createObjectURL(new Blob([text],{type:mime})),a=make('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function saveReport(){
  if(!state)return;const skills=RoleRadarInsights.countSkills(state.postings),next=RoleRadarInsights.nextSkills(skills,known);
  const lines=['ROLERADAR — YOUR SKILL REPORT',`${roleName(state.filters.role)} | India | ${levelName(state.filters.level)}`,`Generated: ${date(new Date().toISOString())}`,`Job ads analyzed: ${state.postings.length}`,'',`Skills you selected: ${known.size?[...known].map(skillName).join(', '):'None — starting from scratch'}`,'','SKILLS TO INVESTIGATE',...next.slice(0,3).map((s,i)=>`${i+1}. ${skillName(s.skill)} — mentioned in ${s.posting_count} of ${state.postings.length} job ads.`),'','WHY THESE SKILLS?','Python and SQL foundations come first when present, then other skills are sorted by mentions. Negated mentions are excluded. Mentions are not proof of requirements.','','ORIGINAL JOB ADS',...state.postings.flatMap(p=>[`${p.title} — ${p.company}`,...p.cluster_members.map(m=>m.url)]),'','LIMITS','Remote roles explicitly listing India from a limited source sample; not all Indian jobs.','Your selected skills are self-reported. This report does not measure job readiness.','Automatic extraction is not yet human-validated. Check original descriptions before deciding.'];
  if(!state.postings.length)lines.push('No ads matched: no learning priorities inferred.');
  download('RoleRadar-India-skill-report.txt',lines.join('\n'),'text/plain;charset=utf-8');
}
el('refresh').addEventListener('click',build);el('profile-search').addEventListener('input',profile);
el('clear-skills').addEventListener('click',()=>{known.clear();profile();updateProfile();});
for(const id of ['role','level'])el(id).addEventListener('change',()=>{if(state){el('workspace').hidden=true;el('changed').hidden=false;el('export').disabled=true;el('mode').textContent='Target changed. Build your report to see matching job evidence.';}});
el('broaden').addEventListener('click',()=>{el('level').value='all';build();});
el('clear-evidence').addEventListener('click',()=>{selected=null;pageSize=3;renderSkills();evidence();});el('more').addEventListener('click',()=>{pageSize+=3;evidence();});
el('export').addEventListener('click',saveReport);el('export-json').addEventListener('click',()=>{if(state)download('roleradar-report.json',JSON.stringify({...state,selected_profile:[...known],profile_type:'self_reported'},null,2),'application/json');});
(async()=>{setBusy(true);try{const sample=await requestReport('all','all');catalog=sample.taxonomy;el('mode').textContent=sample.mode==='synthetic'?'EXAMPLE ONLY · Fictional job ads.':`${sample.coverage.posting_count} collected job ads available · Remote roles explicitly listing India. Choose your target below to begin.`;}catch{el('mode').textContent='The job sample could not load yet.';showError();}finally{setBusy(false);profile();updateProfile();}})();
