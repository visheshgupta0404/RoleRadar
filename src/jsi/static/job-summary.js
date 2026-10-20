'use strict';
// Extractive reading aid. No generated requirements, labels or eligibility claims.
const RoleRadarJobSummary = {
  summarize(text) {
    const names='Preferred qualifications|Minimum qualifications|Experience Required|Key Responsibilities|Required Skills|Company Overview|Job Description|Job Title|Responsibilities|Requirements|Qualifications|Experience|Location|Benefits|Summary|About the role|About us|What you will do|What you bring|Why Join Us\\?';
    const pattern=new RegExp(`#{2,6}\\s*(${names}):?\\s*|(?:^|\\s)(${names}):\\s*`,'gi');
    const markers=[...text.matchAll(pattern)];
    const sections=markers.map((match,i)=>({name:(match[1]||match[2]).toLowerCase(),text:text.slice(match.index+match[0].length,markers[i+1]?.index??text.length)}));
    const clean=value=>value.replace(/^[\s*•#]+/,'').replace(/\s+/g,' ').trim();
    const clip=value=>{const chars=Array.from(clean(value));if(chars.length<=180)return chars.join('');let end=177;while(end>120&&!/\s/.test(chars[end]))end--;return chars.slice(0,end).join('').trimEnd()+'…';};
    const lines=value=>value.split(/\*\s+|•\s*|\n+|(?<=[.!?])\s+/).map(clean).filter(Boolean);
    const result=[],seen=new Set();
    const add=(label,value)=>{const excerpt=clip(value);if(excerpt&&!seen.has(excerpt)){seen.add(excerpt);result.push({label,text:excerpt});}};
    const experience=sections.find(section=>/^(experience required|experience)$/.test(section.name));
    if(experience)add('Experience excerpt',lines(experience.text)[0]||'');
    const tasks=sections.filter(section=>/responsibilities|what you will do/.test(section.name)).flatMap(section=>lines(section.text));
    tasks.slice(0,2).forEach(line=>add('Work highlights',line));
    const requirements=sections.filter(section=>/required skills|requirements|qualifications|what you bring/.test(section.name));
    requirements.flatMap(section=>lines(section.text).map(line=>({label:/preferred/.test(section.name)?'Preferred · source excerpt':'Skills & qualifications · source excerpt',line}))).slice(0,2).forEach(item=>add(item.label,item.line));
    if(!result.length){
      const candidates=lines(text).filter(line=>/\b(build|design|develop|maintain|implement|experience|proficien|must|responsib)/i.test(line));
      (candidates.length?candidates:lines(text)).slice(0,3).forEach(line=>add('Source highlight',line));
    }
    return result.slice(0,5);
  },
  render(text) {
    const section=document.createElement('section');section.className='job-glance';section.setAttribute('aria-label','Job at a glance');
    const title=document.createElement('h4');title.textContent='Job at a glance';section.append(title);
    const list=document.createElement('ul');
    this.summarize(text).forEach(item=>{const row=document.createElement('li'),label=document.createElement('span'),copy=document.createElement('p');label.textContent=item.label;copy.textContent=item.text;row.append(label,copy);list.append(row);});
    if(list.childElementCount)section.append(list);else{const empty=document.createElement('p');empty.textContent='No description supplied.';section.append(empty);}
    const note=document.createElement('p');note.className='glance-note';note.textContent='Selected source excerpts. Open the original text for complete context.';section.append(note);return section;
  }
};
if(typeof module!=='undefined')module.exports=RoleRadarJobSummary;
