'use strict';
// Pure calculations shared by the browser and regression checks.
const RoleRadarInsights = {
  countSkills(postings) {
    const counts = new Map();
    for (const posting of postings) {
      const present = new Set(posting.visible_mentions.filter(m => !m.negated).map(m => m.skill));
      for (const skill of present) counts.set(skill, (counts.get(skill) || 0) + 1);
    }
    return [...counts].map(([skill, posting_count]) => ({skill, posting_count}))
      .sort((a,b) => b.posting_count-a.posting_count || a.skill.localeCompare(b.skill));
  },
  nextSkills(skills, known) {
    const foundations = ['python', 'sql'];
    return skills.filter(s => !known.has(s.skill)).sort((a,b) => {
      const ai=foundations.indexOf(a.skill), bi=foundations.indexOf(b.skill);
      if (ai>=0 || bi>=0) return (ai<0?99:ai)-(bi<0?99:bi);
      return b.posting_count-a.posting_count || a.skill.localeCompare(b.skill);
    });
  }
};
if (typeof module !== 'undefined') module.exports = RoleRadarInsights;
