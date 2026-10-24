'use strict';
const flowRoles=typeof module!=='undefined'?require('./role-tools.js'):RoleRadarRoleTools;

// Arrows describe report navigation, never validated skill prerequisites.
const RoleRadarFlow = {
  model(report, catalog, known, priorities) {
    const labels = new Map(catalog.map(skill => [skill.id, skill.label]));
    const count = report.postings.length;
    return {
      skills: [...known].map(id => labels.get(id) || id),
      target: flowRoles.name(report.filters.role),
      count,
      options: count ? priorities.filter(item => !known.has(item.skill)).slice(0,3).map(item => ({
        id: item.skill, label: labels.get(item.skill) || item.skill,
        count: item.posting_count,
        reason: flowRoles.get(report.filters.role).foundations.includes(item.skill) ? 'Role foundation to investigate' : 'Recurring in this sample',
      })) : [],
      ending: !count ? 'No matching job evidence yet. Change your target or experience filter.'
        : !priorities.filter(item => !known.has(item.skill)).length ? 'All detected skills are selected. Check the descriptions for depth and experience.'
        : 'Choose one → practise it in a small project → check the evidence again.',
    };
  },
  html(model, interactive = false) {
    const escape = value => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
    const options = model.options.map((option,index) => {
      const id = /^[a-z][a-z0-9_]*$/.test(option.id) ? option.id : '';
      return `<li class="flow-option"><p class="flow-label">OPTION ${index+1}</p><h3>${escape(option.label)}</h3><p class="flow-count">${escape(option.count)} of ${model.count} ads</p><p>${escape(option.reason)}</p>${interactive ? `<button type="button" class="secondary" data-flow-skill="${id}">Read job evidence →</button>` : `<a href="#evidence-${id}">Read job examples ↓</a>`}</li>`;
    }).join('');
    return `<div class="skill-flow" aria-label="Personal skill learning flowchart"><div class="flow-start"><section class="flow-node"><p class="flow-label">YOUR STARTING POINT</p><h3>Skills you selected</h3><div class="flow-chips">${model.skills.length ? model.skills.map(skill=>`<span>${escape(skill)}</span>`).join('') : '<span>Starting from scratch</span>'}</div><p class="flow-note">Self-reported, not a proficiency test</p></section><span class="flow-arrow" aria-hidden="true">→</span><section class="flow-node flow-target"><p class="flow-label">YOUR TARGET</p><h3>${escape(model.target)}</h3><p>${model.count} matching India job ads</p><p class="flow-note">Limited India job sample</p></section></div><div class="flow-down" aria-hidden="true">↓</div><p class="flow-choice">${model.options.length ? 'Choose one next skill to investigate' : 'Check the available evidence'}</p>${options ? `<ol class="flow-options" aria-label="Alternative next skills">${options}</ol>` : ''}<div class="flow-down" aria-hidden="true">↓</div><div class="flow-finish"><strong>${escape(model.ending)}</strong></div><p class="flow-note flow-explanation">These are alternative learning leads, not mandatory prerequisites. Role-specific foundations come first when present, then recurring mentions. These foundation choices are heuristics. This is not a job-readiness score.</p></div>`;
  },
};
if (typeof module !== 'undefined') module.exports = RoleRadarFlow;
