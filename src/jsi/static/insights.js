'use strict';
const insightRoles=typeof module!=='undefined'?require('./role-tools.js'):RoleRadarRoleTools;
// Pure calculations shared by the browser and regression checks.
const RoleRadarInsights = {
  filterCatalog(catalog, category, query) {
    const needle = query.trim().toLowerCase();
    return catalog.filter(skill => needle
      ? [skill.label, skill.id, ...(skill.aliases || [])].some(name => name.toLowerCase().includes(needle))
      : skill.category === category);
  },
  excerptBounds(chars, mention) {
    let start = mention ? Math.max(0, mention.start - 100) : 0;
    let end = Math.min(chars.length, mention ? mention.end + 220 : 320);
    // Keep complete words and Python/code-point offsets, including emoji.
    while (start > 0 && start < (mention?.start || 0) && !/\s/.test(chars[start - 1])) start++;
    const originalEnd = end;
    while (end < chars.length && end > (mention?.end || start) && !/\s/.test(chars[end])) end--;
    if (end === start) end = originalEnd;
    return {start, end};
  },
  descriptionBlocks(text) {
    // Presentation only. Never change the canonical text or evidence offsets.
    // Existing imports flattened HTML, so these are reading breaks, not recovered HTML.
    const headings = 'Responsibilities|Requirements|Qualifications|What you will do|What you bring|About the role|Benefits|About us|Preferred qualifications|Minimum qualifications';
    const headingPattern = new RegExp(`(^|\\s)(${headings}):\\s*`, 'gi');
    const lines = text.replace(headingPattern, '\n$2:\n').replace(/(^|\s)•/g, '\n•').split(/\n+/);
    const blocks = [];
    for (const line of lines) {
      const content = line.trim();
      if (!content) continue;
      if (new RegExp(`^(${headings}):$`, 'i').test(content)) {
        blocks.push({kind: 'heading', text: content});
        continue;
      }
      let paragraph = '';
      let kind = content.startsWith('•') ? 'bullet' : 'paragraph';
      for (const word of content.split(/\s+/)) {
        if (paragraph && (paragraph.length + word.length > 480 ||
            (paragraph.length >= 180 && /[.!?]$/.test(paragraph)))) {
          blocks.push({kind, text: paragraph});
          paragraph = '';
          kind = 'paragraph';
        }
        paragraph += (paragraph ? ' ' : '') + word;
      }
      if (paragraph) blocks.push({kind, text: paragraph});
    }
    return blocks;
  },
  countSkills(postings) {
    const counts = new Map();
    for (const posting of postings) {
      const present = new Set(posting.visible_mentions.filter(m => !m.negated).map(m => m.skill));
      for (const skill of present) counts.set(skill, (counts.get(skill) || 0) + 1);
    }
    return [...counts].map(([skill, posting_count]) => ({skill, posting_count}))
      .sort((a,b) => b.posting_count-a.posting_count || a.skill.localeCompare(b.skill));
  },
  nextSkills(skills, known, role='data') {
    const foundations = insightRoles.get(role).foundations;
    return skills.filter(s => !known.has(s.skill)).sort((a,b) => {
      const ai=foundations.indexOf(a.skill), bi=foundations.indexOf(b.skill);
      if (ai>=0 || bi>=0) return (ai<0?99:ai)-(bi<0?99:bi);
      return b.posting_count-a.posting_count || a.skill.localeCompare(b.skill);
    });
  }
};
if (typeof module !== 'undefined') module.exports = RoleRadarInsights;
