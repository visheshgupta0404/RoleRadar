"use strict";
const el=id=>document.getElementById(id);
const make=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const known=new Set();
let catalog=[],state=null,selected=null,pageSize=3,category="Programming languages",busy=false,roleCoverage=[];
const roleName=role=>RoleRadarRoleTools.name(role);
el('role-range').textContent=`${RoleRadarRoleTools.catalog.length} tech career paths · India only`;
function showRoleCoverage(){const role=roleCoverage.find(r=>r.id===el('role').value);el('role-coverage').textContent=role?`${role.source_record_count} India source ads in the local sample. ${role.source_record_count===0?'No evidence for this role yet; reports will stay empty.':role.source_record_count<30?'Small sample; use it to explore, not to judge the market.':'Title matches are estimates; verify original descriptions.'}`:'Coverage has not loaded yet.';}
for(const group of [...new Set(RoleRadarRoleTools.catalog.map(r=>r.group))]){const section=document.createElement('optgroup');section.label=group;for(const role of RoleRadarRoleTools.catalog.filter(r=>r.group===group)){const option=make('option',role.label);option.value=role.id;section.append(option);}el('role').append(section);}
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
  persistPreferences();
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
function selectEvidence(skill){
  navigate(RoleRadarNavigation.url('/jobs',el('role').value,el('level').value,skill));
}
function renderRecommendations(){
  const skills=RoleRadarInsights.countSkills(state.postings),remaining=RoleRadarInsights.nextSkills(skills,known,state.filters.role);
  el('known-count').textContent=known.size;el('skill-count').textContent=remaining.length;
  el('gaps').replaceChildren();el('next-title').textContent='Your skill learning map';
  el('learning-flow').innerHTML=RoleRadarFlow.html(RoleRadarFlow.model(state,catalog,known,remaining),true);
  if(!state.postings.length){el('next-title').textContent='We need more evidence for this target';el('gaps').append(make('p','No skill priorities can be suggested from an empty sample.','muted'));return;}
  if(!remaining.length){el('gaps').append(make('p',"You've selected every skill found in this sample. That doesn't prove job readiness. Read the descriptions to check depth and experience.",'muted'));return;}
  remaining.slice(0,3).forEach((s,i)=>{
    const card=make('article',undefined,'recommendation');card.append(make('span',`0${i+1}`,'recommendation-number'),make('h3',skillName(s.skill)),make('p',`Mentioned in ${s.posting_count} of ${state.postings.length} job ads`,'evidence-stat'));
    const foundation=RoleRadarRoleTools.get(state.filters.role).foundations.includes(s.skill);
    card.append(make('p',foundation?'Foundation skill':'Recurring in this sample','muted'));
    const button=make('button','See job evidence →','secondary');button.type='button';button.addEventListener('click',()=>selectEvidence(s.skill));card.append(button);
    const task=make('details');task.append(make('summary','One way to practise'),make('p',exercises[s.skill]||`Build a small working example with ${skillName(s.skill)} and explain when you'd use it. Use the job evidence to decide how much depth you need.`,'muted'));card.append(task);el('gaps').append(card);
  });
}
function safeLink(url,text){try{const parsed=new URL(url);if(!['https:','http:'].includes(parsed.protocol))return make('span',text);const a=make('a',text);a.href=parsed.href;a.target='_blank';a.rel='noopener noreferrer';return a;}catch{return make('span',text);}}
function evidence(){
  const sourceSelect=el('job-source');sourceSelect.replaceChildren();
  const names={himalayas:'Himalayas',joa:'Job Opportunities API',synthetic:'Demo data'};
  ['all',...state.filters.available_sources.filter(s=>s!=='all')].forEach(id=>{const option=make('option',id==='all'?'All sources':Object.hasOwn(names,id)?names[id]:id);option.value=id;sourceSelect.append(option);});
  if(![...sourceSelect.options].some(option=>option.value===state.filters.source)){const option=make('option','Source not in local data');option.value=state.filters.source;sourceSelect.append(option);}
  sourceSelect.value=state.filters.source;el('job-work-mode').value=state.filters.work_mode||'all';
  el('reset-job-filters').hidden=state.filters.source==='all'&&(state.filters.work_mode||'all')==='all';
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
    quote.append(document.createTextNode(chars.slice(cursor,hi).join('')+(hi<chars.length?' …':'')));
    card.append(RoleRadarJobSummary.render(p.clean_text));
    const skillIds=[...new Set(p.visible_mentions.filter(m=>!m.negated).map(m=>m.skill))];
    if(skillIds.length){const stack=make('div',undefined,'glance-skills');stack.append(make('span','Skills mentioned','glance-skill-caption'));skillIds.slice(0,8).forEach(id=>stack.append(make('span',skillName(id),'glance-skill')));if(skillIds.length>8)stack.append(make('span',`+${skillIds.length-8} more in full text`,'muted'));card.append(stack);}
    if(selected){const match=make('details',undefined,'skill-context');match.append(make('summary',`${skillName(selected)} · see matching context`),quote);card.append(match);}
    const categories=[...new Set(mentions.map(m=>m.negated?'explicitly negated':({required:'looks required',preferred:'looks preferred',mentioned:'mentioned in context',unclear:'requirement unclear'})[m.requirement_class]))];

    const full=make('details',undefined,'job-details');
    full.append(make('summary','Original description & all details'));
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
    const links=make('div',undefined,'source-links');p.cluster_members.forEach((m,i)=>links.append(safeLink(m.url,`View original ${m.source==='himalayas'?'on Himalayas':m.source==='joa'?'at employer':`on ${m.source}`}${i?' · additional source':''} ↗`)));if(p.cluster_members.some(m=>m.source==='joa'))links.append(safeLink('https://jobopportunitiesapi.org','Data: Job Opportunities API'));card.append(links);el('evidence').append(card);
  });el('more').hidden=postings.length<=pageSize;
}
function renderSkills(){
  el('skills').replaceChildren();
  if(!state.postings.length)el('skills').append(make('p','No skill evidence for this target yet. Change your target in My skills.','muted'));
  RoleRadarInsights.countSkills(state.postings).forEach(s=>{const row=make('button',undefined,'skill-row');row.type='button';row.setAttribute('aria-pressed',String(selected===s.skill));const track=make('span',undefined,'track'),fill=make('span',undefined,'fill');fill.style.width=`${s.posting_count/state.postings.length*100}%`;track.append(fill);row.append(make('span',skillName(s.skill)),track,make('span',`${s.posting_count} / ${state.postings.length}`,'fraction'));row.addEventListener('click',()=>selectEvidence(s.skill));el('skills').append(row);});
}
async function requestReport(role,level,source='all',workMode='all',view='product'){const params=new URLSearchParams({role,level,source,work_mode:workMode,view,extractor:'rules'});const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),20000);try{const response=await fetch(`/api/report?${params}`,{signal:abort.signal});if(!response.ok)throw new Error('Report unavailable');const data=await response.json();if(data.market!=='india')throw new Error('Incorrect market');return data;}finally{clearTimeout(timeout);}}
function setBusy(value){
  busy=value;
  document.querySelectorAll('#builder input,#builder select,#builder button').forEach(n=>n.disabled=value);
  for(const id of ['job-source','job-work-mode','reset-job-filters'])el(id).disabled=value;
  el('refresh').textContent=value?'Loading…':'Build my report →';
  el('route-loading').hidden=!value;
  el('export').disabled=value||!state;
  for(const id of ['export-json','export-skills','export-jobs','export-report'])el(id).disabled=value||!state;
  document.querySelector('main').setAttribute('aria-busy',String(value));
}
function showError(){
  el('error').hidden=false;
  el('error-message').textContent='This page could not load its job data. Your selections are kept. Try again, or use the navigation to return to your skills. If the site stops opening, restart it with Open RoleRadar.cmd.';
}
function applyReport(){
  const data=state;
  el('count').textContent=data.coverage.posting_count;
  el('report-title').textContent=`${roleName(data.filters.role)} · India`;
  const context=`${levelName(data.filters.level)} · ${known.size} ${known.size===1?'skill':'skills'} selected`;
  el('report-context').textContent=context;
  el('skills-context').textContent=`${roleName(data.filters.role)} · India · ${levelName(data.filters.level)} · ${data.postings.length} job ads`;
  el('mode').textContent=data.mode==='synthetic'
    ?'EXAMPLE ONLY · Fictional job ads. These are not real market findings.'
    :`${data.coverage.posting_count} job ads · ${roleName(data.filters.role)} · ${data.coverage.scope_note||'Limited India job sample.'}${data.coverage.posting_count<30?' Small sample: explore, not market-wide conclusions.':''}`;
  el('empty').hidden=Boolean(data.postings.length);
  el('next-help').hidden=!data.postings.length;
  el('coverage-detail').textContent=`${data.coverage.source_record_count} source records, grouped into ${data.coverage.posting_count} job ads after consolidating identical text. Last collected: ${date(data.coverage.observed_to)}. Source expiry dates are available for ${data.coverage.source_expiry_known} of ${data.coverage.source_record_count} records; known expired ads are excluded. This sample is not representative of all Indian jobs or fresher hiring; check source and work-mode coverage.`;
  el('freshness').textContent=data.coverage.observed_to&&Date.now()-new Date(data.coverage.observed_to).getTime()>48*3600000
    ?'This sample is more than 48 hours old. Original listings may have changed.'
    :'Original listings may have changed since collection. Check them before applying.';
  el('limitations').replaceChildren(...data.limitations.map(t=>make('li',t)));
  el('attribution').replaceChildren();
  data.source_attribution.forEach(source=>{
    const paragraph=make('p');paragraph.append(safeLink(source.attribution,source.credit||`Data source: ${source.name}`));
    el('attribution').append(paragraph);
  });
  renderRecommendations();renderSkills();evidence();
}
function build(){
  persistPreferences();
  navigate(RoleRadarNavigation.url('/report',el('role').value,el('level').value));
}
function download(name,text,mime){const url=URL.createObjectURL(new Blob([text],{type:mime})),a=make('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function saveReport(){
  if(!state)return;const skills=RoleRadarInsights.countSkills(state.postings),next=RoleRadarInsights.nextSkills(skills,known,state.filters.role);
  const lines=['ROLERADAR — YOUR SKILL REPORT',`${roleName(state.filters.role)} | India | ${levelName(state.filters.level)}`,`Generated: ${date(new Date().toISOString())}`,`Job ads analyzed: ${state.postings.length}`,'',`Skills you selected: ${known.size?[...known].map(skillName).join(', '):'None — starting from scratch'}`,'','SKILLS TO INVESTIGATE',...next.slice(0,3).map((s,i)=>`${i+1}. ${skillName(s.skill)} — mentioned in ${s.posting_count} of ${state.postings.length} job ads.`),'','WHY THESE SKILLS?','Role-specific foundation heuristics come first when present, then other skills are sorted by mentions. Negated mentions are excluded. Mentions are not proof of requirements.','','ORIGINAL JOB ADS',...state.postings.flatMap(p=>[`${p.title} — ${p.company}`,...p.cluster_members.map(m=>m.url)]),'','DATA SOURCES',...state.source_attribution.map(source=>`${source.credit||source.name}: ${source.attribution}`),'','LIMITS','Limited source sample of explicit India postings; not all Indian jobs.','Your selected skills are self-reported. This report does not measure job readiness.','Automatic extraction is not yet human-validated. Check original descriptions before deciding.'];
  if(!state.postings.length)lines.push('No ads matched: no learning priorities inferred.');
  download('RoleRadar-India-skill-report.txt',lines.join('\n'),'text/plain;charset=utf-8');
}
// Persist only the self-reported profile, never job records or annotations.
const PROFILE_KEY='roleradar.profile.v1';
let routeRevision=0;
function persistPreferences(){
  try{
    sessionStorage.setItem(PROFILE_KEY,JSON.stringify({role:el('role').value,level:el('level').value,known:[...known]}));
  }catch{
    el('session-note').textContent='Browser storage is unavailable. Your choices last until you reload.';
  }
}
function showPage(path,focus){
  document.querySelectorAll('[data-page]').forEach(page=>page.hidden=page.dataset.page!==path);
  if(focus){
    window.scrollTo({top:0,behavior:'instant'});
    const heading=el(RoleRadarNavigation.pages[path].id).querySelector('h1');
    if(heading){heading.setAttribute('tabindex','-1');heading.focus({preventScroll:true});}
  }
}
function navigationLinks(path){
  document.querySelectorAll('a[data-route]').forEach(link=>{
    const target=new URL(link.href).pathname;
    link.href=RoleRadarNavigation.url(target,el('role').value,el('level').value);
    if(link.closest('nav')&&target===path)link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  });
}
async function navigate(destination,{push=true,focus=true}={}){
  const route=RoleRadarNavigation.parse(destination);
  if(!route.path)return;
  const revision=++routeRevision;
  if(route.role)el('role').value=route.role;
  if(route.level)el('level').value=route.level;
  persistPreferences();
  const url=RoleRadarNavigation.url(route.path,el('role').value,el('level').value,route.skill,route.source,route.workMode);
  if(push&&location.pathname+location.search!==url)history.pushState(null,'',url);
  else if(!push)history.replaceState(null,'',url);
  document.title=`RoleRadar · ${RoleRadarNavigation.pages[route.path].title}`;
  navigationLinks(route.path);
  el('error').hidden=true;
  document.querySelectorAll('[data-page]').forEach(page=>page.hidden=true);
  if(route.path==='/'){
    setBusy(false);el('mode').textContent='India first · Explicit country evidence required.';
    showPage(route.path,focus);return;
  }
  setBusy(true);
  try{
    if(route.path==='/profile'){
      if(!catalog.length||!roleCoverage.length){
        const response=await fetch('/api/catalog');if(!response.ok)throw new Error('Catalog unavailable');const sample=await response.json();if(sample.market!=='india')throw new Error('Incorrect market');
        if(revision!==routeRevision)return;
        catalog=sample.taxonomy;
        roleCoverage=sample.roles;
        el('mode').textContent=sample.mode==='synthetic'?'EXAMPLE ONLY · Fictional job ads.':`${sample.source_record_count} collected India source ads · Coverage varies by role.`;
      }else el('mode').textContent='Set your target and skills, then build your report.';
    }else{
      const role=el('role').value,level=el('level').value;
      if(!state||state.filters.role!==role||state.filters.level!==level||state.filters.source!==route.source||(state.filters.work_mode||'all')!==route.workMode){
        const report=await requestReport(role,level,route.source,route.workMode);
        if(revision!==routeRevision)return;
        state=report;catalog=state.taxonomy;
      }
      selected=route.path==='/jobs'&&catalog.some(skill=>skill.id===route.skill)?route.skill:null;
      pageSize=3;
      applyReport();
    }
    showRoleCoverage();
    for(const id of known)if(!catalog.some(skill=>skill.id===id))known.delete(id);
    showPage(route.path,focus);
  }catch{
    if(revision===routeRevision)showError();
  }finally{
    if(revision===routeRevision){setBusy(false);profile();updateProfile();}
  }
}
el('learning-flow').addEventListener('click',event=>{const button=event.target.closest('[data-flow-skill]');if(button&&button.dataset.flowSkill)selectEvidence(button.dataset.flowSkill);});
el('refresh').addEventListener('click',build);
el('profile-search').addEventListener('input',profile);
el('clear-skills').addEventListener('click',()=>{known.clear();profile();updateProfile();});
for(const id of ['role','level'])el(id).addEventListener('change',()=>{showRoleCoverage();persistPreferences();navigationLinks(location.pathname);});
el('broaden').addEventListener('click',()=>{el('level').value='all';build();});
el('clear-evidence').addEventListener('click',()=>navigate(RoleRadarNavigation.url('/jobs',el('role').value,el('level').value,null,el('job-source').value,el('job-work-mode').value)));
for(const id of ['job-source','job-work-mode'])el(id).addEventListener('change',()=>navigate(RoleRadarNavigation.url('/jobs',el('role').value,el('level').value,selected,el('job-source').value,el('job-work-mode').value)));
el('reset-job-filters').addEventListener('click',()=>navigate(RoleRadarNavigation.url('/jobs',el('role').value,el('level').value,selected)));
el('more').addEventListener('click',()=>{pageSize+=3;evidence();});
el('export').addEventListener('click',saveReport);
el('export-skills').addEventListener('click',()=>{
  if(!state)return;
  const rows=RoleRadarExports.skillRows(state,RoleRadarInsights.countSkills(state.postings),catalog,known);
  download('RoleRadar-India-skills.csv',RoleRadarExports.csv(rows),'text/csv;charset=utf-8');
});
el('export-jobs').addEventListener('click',()=>{
  if(!state)return;
  const postings=state.postings.filter(p=>!selected||p.visible_mentions.some(m=>m.skill===selected&&!m.negated));
  download('RoleRadar-India-jobs.csv',RoleRadarExports.csv(RoleRadarExports.jobRows(state,postings,catalog,selected)),'text/csv;charset=utf-8');
});
el('export-report').addEventListener('click',async()=>{
  if(!state)return;
  const priorities=RoleRadarInsights.nextSkills(RoleRadarInsights.countSkills(state.postings),known,state.filters.role);
  const report=state,profileSkills=new Set(known),reportCatalog=catalog;
  try{
    el('export-report').disabled=true;
    const response=await fetch('/flow.css');
    if(!response.ok)throw new Error('Report style unavailable');
    const flowStyles=await response.text();
    download('RoleRadar-India-report.html',RoleRadarExports.htmlReport(report,reportCatalog,profileSkills,priorities,flowStyles),'text/html;charset=utf-8');
  }catch{el('error').hidden=false;el('error-message').textContent='The visual report could not download. Try again, or download the text summary.';}
  finally{el('export-report').disabled=busy||!state;}
});
el('export-json').addEventListener('click',async()=>{if(!state)return;try{el('export-json').disabled=true;const report=await requestReport(state.filters.role,state.filters.level,state.filters.source,state.filters.work_mode||'all','full');download('roleradar-report.json',JSON.stringify({...report,selected_profile:[...known],profile_type:'self_reported'},null,2),'application/json');}catch{el('error').hidden=false;el('error-message').textContent='Full developer data could not download. Try again.';}finally{el('export-json').disabled=busy;}});
el('retry').addEventListener('click',()=>navigate(location.href,{push:false}));
document.addEventListener('click',event=>{
  const link=event.target.closest('a[data-route]');
  if(!link||event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
  event.preventDefault();navigate(link.href);
});
window.addEventListener('popstate',()=>navigate(location.href,{push:false}));
let saved;
try{saved=RoleRadarNavigation.preferences(sessionStorage.getItem(PROFILE_KEY));}
catch{saved=RoleRadarNavigation.preferences(null);}
el('role').value=saved.role;el('level').value=saved.level;
for(const id of saved.known)known.add(id);
navigate(location.href,{push:false,focus:false});
