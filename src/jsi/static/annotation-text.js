'use strict';
// Every source character appears exactly once, preserving annotation offsets.
const RoleRadarAnnotationText = {
  blocks(text) {
    const boundaries = new Set([0, text.length]);
    const headings = /(?:^|\s)(?:Responsibilities|Requirements|Qualifications|Benefits|About the role|About us|What you will do|What you bring|Preferred qualifications|Minimum qualifications|Job description|Summary):/gi;
    for (const match of text.matchAll(headings)) boundaries.add(match.index + (/\s/.test(match[0][0]) ? 1 : 0));
    // Some feeds flatten Markdown headings/bullets without separating spaces.
    const markdown=/#{2,6}\s*(?:Company Overview|Job Title|Location|Experience Required|Key Responsibilities|Required Skills|Why Join Us\?|Responsibilities|Requirements|Qualifications|Benefits|About us|About the role)/gi;
    for(const match of text.matchAll(markdown)){boundaries.add(match.index);boundaries.add(match.index+match[0].length);}
    for(const match of text.matchAll(/\*\s+(?=\S)|•\s*/g))boundaries.add(match.index);
    let last = 0;
    for (const match of text.matchAll(/\n+|[.!?]\s+/g)) {
      const end = match.index + match[0].length;
      if (match[0].includes('\n') || end - last >= 220) {boundaries.add(end); last=end;}
    }
    const positions=[...boundaries].sort((a,b)=>a-b);
    return positions.slice(0,-1).map((start,i)=>{
      const value=text.slice(start,positions[i+1]);
      return {start,end:positions[i+1],text:value,kind:/^#{2,6}/.test(value)?'heading':/^(?:\*\s|•)/.test(value)?'bullet':'paragraph'};
    });
  },
  span(text, start, end) {
    if (!Number.isInteger(start)||!Number.isInteger(end)||start<0||end>text.length||start>=end) return null;
    while(start<end&&/\s/.test(text[start]))start++;
    while(end>start&&/\s/.test(text[end-1]))end--;
    if(start===end)return null;
    const word=c=>!!c&&/[\p{L}\p{N}_]/u.test(c);
    const before=Array.from(text.slice(0,start)).at(-1),first=Array.from(text.slice(start,end))[0];
    const last=Array.from(text.slice(start,end)).at(-1),after=Array.from(text.slice(end))[0];
    if((word(before)&&word(first))||(word(last)&&word(after))||/[\uDC00-\uDFFF]/.test(text[start])||/[\uD800-\uDBFF]/.test(text[end-1]))return null;
    return {start:Array.from(text.slice(0,start)).length,end:Array.from(text.slice(0,end)).length,evidence:text.slice(start,end)};
  }
};
if(typeof module!=='undefined')module.exports=RoleRadarAnnotationText;
