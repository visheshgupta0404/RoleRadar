'use strict';
const el=id=>document.getElementById(id);
let state=null,current=null,labels=[],span=null,token=null,dirty=false;
const node=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;};
function status(text,error=false){el('annotation-status').textContent=text;el('annotation-status').className=error?'error':'notice';}
function selectedSpan(value,invalid=false){
  span=value;
  el('selected-span').textContent=value?`“${value.evidence}”`:invalid?'Choose a complete skill name, without cutting through a word.':'Select a skill name to get started.';
  el('add-label').disabled=!span||!el('skill-id').value.trim();
}
function renderText(){
  el('annotation-text').replaceChildren(...RoleRadarAnnotationText.blocks(current.text).map(block=>{
    const paragraph=node('p'),heading=block.text.match(/^(?:Responsibilities|Requirements|Qualifications|Benefits|About the role|About us|What you will do|What you bring|Preferred qualifications|Minimum qualifications|Job description|Summary):/i);
    const marker=block.kind==='heading'?block.text.match(/^#{2,6}\s*/)?.[0]:block.kind==='bullet'?block.text.match(/^(?:\*\s+|•\s*)/)?.[0]:null;
    if(marker){const hidden=node('span',marker);hidden.className='source-marker';hidden.setAttribute('aria-hidden','true');paragraph.className=`source-${block.kind}`;paragraph.append(hidden,node(block.kind==='heading'?'strong':'span',block.text.slice(marker.length)));}
    else if(heading)paragraph.append(node('strong',heading[0]),document.createTextNode(block.text.slice(heading[0].length)));
    else paragraph.textContent=block.text;
    return paragraph;
  }));
}
function reviewProgress(){
  const summary=state.review_summary;
  el('record').replaceChildren(...state.dataset.records.map((r,i)=>{
    const option=node('option',`${i+1}. ${r.title||r.id}${r.reviewed?' · reviewed':''}`);option.value=r.id;return option;
  }));
  if(current&&state.dataset.records.some(record=>record.id===current.id))el('record').value=current.id;
  if(!summary)return;
  el('review-progress').textContent=`Human reviewed: ${summary.human_reviewed}/${summary.records}. First development pilot: ${summary.first_five.reviewed}/${summary.first_five.total}. ${summary.median_recorded_human_minutes===null?'No recorded human timing yet.':`Median recorded time: ${summary.median_recorded_human_minutes} minutes.`} ${summary.issues.length?'Dataset issues need correction before scoring.':'Accuracy has not been measured.'}`;
  el('next-unreviewed').disabled=!summary.next_unreviewed_record;
}
function renderLabels(){
  el('annotation-labels').replaceChildren();
  el('label-count').textContent=labels.length;
  labels.forEach((label,index)=>{const row=node('div');row.className='review-label';const copy=node('div');copy.append(node('strong',label.evidence),node('small',`${label.skill} · ${label.requirement_class}${label.negated?' · explicitly not required':''}`));const remove=node('button','Remove');remove.type='button';remove.className='secondary';remove.setAttribute('aria-label',`Remove ${label.evidence} mention ${index+1}`);remove.addEventListener('click',()=>{labels.splice(index,1);dirty=true;renderLabels();});row.append(copy,remove);el('annotation-labels').append(row);});
  if(!labels.length)el('annotation-labels').append(node('p','No mentions yet. Select a skill in the description to add your first label.'));
}
function show(){
  current=state.dataset.records.find(r=>r.id===el('record').value);if(!current)return;
  labels=structuredClone(current.labels);span=null;dirty=false;
  el('record-title').textContent=current.title||current.id;
  el('record-meta').textContent=[current.company,current.source?`Source: ${current.source}`:''].filter(Boolean).join(' · ');
  el('record-provenance').textContent=`Source: ${current.source||'Not supplied'} · Posting ID: ${current.source_id||'Not supplied'} · Text SHA-256: ${current.text_sha256}`;
  renderText();el('split').value=current.split;
  el('review-glance').replaceChildren(RoleRadarJobSummary.render(current.text));el('original-description').open=false;
  el('annotator').value=current.annotator||el('annotator').value;
  el('cluster-id').value=current.cluster_id||current.suggested_cluster_id||current.id;
  el('annotation-notes').value=current.notes||'';el('minutes').value=current.minutes_spent??'';
  el('reviewed').checked=current.reviewed;el('reviewed').disabled=!current.reviewed;el('skill-id').value='';el('mention-text').value='';el('label-class').value='unclear';el('negated').checked=false;selectedSpan(null);renderLabels();
}
async function load(){
  try{const response=await fetch('/api/annotations');if(!response.ok)throw new Error();state=await response.json();token=state.csrf_token;
    el('skill-taxonomy').replaceChildren(...state.taxonomy.map(s=>{const option=node('option');option.value=s;return option;}));
    el('annotation-workspace').hidden=!state.dataset.records.length;reviewProgress();show();status('Choose a job, then select the skill mentions you find. Your saved work stays in this local review file.');
  }catch{status('No annotation file is available. Start the server with --annotations pointing to a prepared draft. Reload after correcting configuration.',true);el('annotation-workspace').hidden=true;}
}
function selection(){
  if(!current)return;
  const reader=el('annotation-text'),selection=window.getSelection();
  if(!selection?.rangeCount||!reader.contains(selection.anchorNode)||!reader.contains(selection.focusNode))return;
  if(selection.isCollapsed){selectedSpan(null);return;}
  const range=selection.getRangeAt(0),prefix=range.cloneRange();prefix.selectNodeContents(reader);prefix.setEnd(range.startContainer,range.startOffset);
  const start=prefix.toString().length,end=start+range.toString().length;
  selectedSpan(RoleRadarAnnotationText.span(current.text,start,end),true);
}
document.addEventListener('selectionchange',selection);
el('original-description').addEventListener('toggle',()=>{if(el('original-description').open)el('reviewed').disabled=false;});
el('skill-id').addEventListener('input',()=>{el('add-label').disabled=!span||!el('skill-id').value.trim();});
el('add-label').addEventListener('click',()=>{
  const skill=el('skill-id').value.trim(),category=el('label-class').value,negated=el('negated').checked;
  if(!span||!skill){status('Select a skill mention and enter its canonical ID.',true);return;}
  if(negated&&category==='required'){status('A negated skill cannot be required. Choose the appropriate context class.',true);return;}
  if(labels.some(l=>l.start===span.start&&l.end===span.end&&l.skill===skill)){status('That span is already labeled.',true);return;}
  labels.push({...span,skill,requirement_class:category,negated});dirty=true;renderLabels();selectedSpan(null);status('Mention added. Save your review or draft to keep it.');
});
el('save-labels').addEventListener('click',async()=>{
  if(!current)return;el('save-labels').disabled=true;
  try{const changes={annotator:el('annotator').value,reviewed:el('reviewed').checked,split:el('split').value,cluster_id:el('cluster-id').value,notes:el('annotation-notes').value,minutes_spent:el('minutes').value===''?null:Number(el('minutes').value),labels};
    const response=await fetch('/api/annotations',{method:'POST',headers:{'Content-Type':'application/json','X-RoleRadar-Token':token},body:JSON.stringify({revision:state.revision,record_id:current.id,changes})});
    if(response.status===409){status('Another save changed this file. Reload before editing again; your local labels remain visible.',true);return;}
    if(!response.ok)throw new Error();const selected=current.id;state=await response.json();token=state.csrf_token;el('record').value=selected;reviewProgress();show();status('Review saved. Previous file revision preserved locally.');
  }catch{status('Could not save. Verify reviewer, cluster ID, labels and duration. Your edits remain visible.',true);}finally{el('save-labels').disabled=false;}
});
el('record').addEventListener('change',()=>{if(dirty&&!window.confirm('Discard unsaved edits for this posting?')){el('record').value=current.id;return;}show();});
el('reload').addEventListener('click',()=>{if(!dirty||window.confirm('Discard unsaved edits and reload?'))load();});
['annotator','split','cluster-id','annotation-notes','minutes','reviewed'].forEach(id=>el(id).addEventListener('input',()=>{dirty=true;}));
window.addEventListener('beforeunload',event=>{if(dirty){event.preventDefault();event.returnValue='';}});
load();

el('find-mention').addEventListener('click',()=>{
  if(!current)return;
  const needle=el('mention-text').value;if(!needle){status('Enter exact text to locate.',true);return;}
  const from=span?Array.from(current.text).slice(0,span.end).join('').length:0;
  let start=current.text.indexOf(needle,from);if(start<0)start=current.text.indexOf(needle);
  if(start<0){status('That exact text was not found. Check capitalization and spacing.',true);return;}
  selectedSpan(RoleRadarAnnotationText.span(current.text,start,start+needle.length),true);
  if(span){
    el('original-description').open=true;
    const reader=el('annotation-text'),walker=document.createTreeWalker(reader,NodeFilter.SHOW_TEXT);let offset=0,first=null,last=null,item;
    while((item=walker.nextNode())){const next=offset+item.textContent.length;if(!first&&start<next)first={item,offset:start-offset};if(start+needle.length<=next){last={item,offset:start+needle.length-offset};break;}offset=next;}
    if(first&&last){const range=document.createRange();range.setStart(first.item,first.offset);range.setEnd(last.item,last.offset);const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);first.item.parentElement.scrollIntoView({block:'nearest'});}
  }
});

el('next-unreviewed').addEventListener('click',()=>{
  const next=state?.dataset.records.find(record=>!record.reviewed);
  if(!next){status('No unreviewed examples remain. Review the dataset checks before benchmarking.');return;}
  if(next.id===current?.id){status('This is the next unreviewed example. Read it fully, add the labels, then save your review.');return;}
  if(dirty&&!window.confirm('Discard unsaved edits and open the next example?'))return;
  el('record').value=next.id;show();status('Unreviewed example opened. Keep human review and timing explicit.');
});
