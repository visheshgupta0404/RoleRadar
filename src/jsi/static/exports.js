'use strict';
const exportRoles=typeof module!=='undefined'?require('./role-tools.js'):RoleRadarRoleTools;

const reportFlow = typeof module !== 'undefined' ? require('./flow.js') : RoleRadarFlow;

// Human-facing exports use explicit columns and preserve the cohort denominator.
const RoleRadarExports = {
  role(value) { return exportRoles.name(value); },
  level(value) { return ({all: 'All experience levels (includes senior)', entry: 'Junior / entry titles', senior: 'Senior / lead titles', unspecified: 'Not specified in title'})[value] || value; },
  htmlReport(report, catalog, known, priorities, flowStyles = '') {
    const escape = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
    const labels = new Map(catalog.map(skill => [skill.id, skill.label]));
    const link = (url, label) => {
      try {
        const parsed = new URL(url);
        if (['http:', 'https:'].includes(parsed.protocol)) return `<a href="${escape(parsed.href)}" rel="noopener noreferrer">${escape(label)}</a>`;
      } catch { /* Invalid source links remain readable text. */ }
      return escape(label);
    };
    const date = value => value ? escape(new Date(value).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})) : 'Not provided';
    const cards = priorities.slice(0,3).map((item,index) => {
      const examples = report.postings.filter(posting => posting.visible_mentions.some(m=>m.skill===item.skill&&!m.negated)).slice(0,2);
      return `<article id="evidence-${escape(item.skill)}"><p class="eyebrow">LEARNING LEAD ${index+1}</p><h3>${escape(labels.get(item.skill)||item.skill)}</h3><p><strong>${escape(item.posting_count)} of ${report.postings.length} ads</strong> mention this skill.</p><p>${exportRoles.get(report.filters.role).foundations.includes(item.skill)?'A foundation to investigate before specialist tools.':'A recurring mention; check the role requirements before choosing.'}</p><ul>${examples.map(posting=>`<li>${link(posting.cluster_members[0]?.url,posting.title+' — '+posting.company)}</li>`).join('')}</ul></article>`;
    }).join('');
    return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>RoleRadar — India skill report</title><style>
      *{box-sizing:border-box}body{margin:0;background:#f6f8f2;color:#182e2c;font:16px/1.7 system-ui,sans-serif}main{max-width:960px;margin:auto;padding:44px 28px}header{border-bottom:1px solid #dce5df;padding-bottom:20px}.brand{font-size:28px;font-weight:800;color:#176653}.eyebrow{font-size:11px;letter-spacing:1.5px;color:#176653;font-weight:700}h1{font-size:32px;line-height:1.2}h2{font-size:23px}h3{font-size:22px;margin:8px 0}a{color:#176653;overflow-wrap:anywhere}.stats,.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:26px 0}article,.profile,.limits{background:white;border:1px solid #dce5df;border-radius:10px;padding:20px}article p,article li{font-size:14px}article ul{padding-left:20px}.stats strong{display:block;font-size:30px}.muted,footer{color:#526b67;font-size:13px}.demo{padding:14px;border:2px solid #a03b25}footer{margin-top:28px}.profile p{overflow-wrap:anywhere}@media(max-width:650px){.cards,.stats{grid-template-columns:1fr}}@media print{@page{size:A4;margin:14mm}body{background:white;font-size:11pt}main{padding:0;max-width:none}.cards,.stats{grid-template-columns:repeat(3,minmax(0,1fr))}article,.profile,.limits{break-inside:avoid}h1{font-size:24pt}article{padding:12px}}
      ${flowStyles.replace(/<\/style/gi, "")}
      </style></head><body><main><header><div class="brand">RoleRadar</div><p class="eyebrow">YOUR INDIA SKILL REPORT</p><h1>${escape(this.role(report.filters.role))}</h1><p>${escape(this.level(report.filters.level))}</p><p class="muted">Generated ${date(report.generated_at)} · Last collected ${date(report.coverage.observed_to)}</p></header>
      ${report.mode==='synthetic'?'<p class="demo"><strong>EXAMPLE ONLY — fictional job ads.</strong></p>':''}
      <h2>Your skill learning map</h2>${reportFlow.html(reportFlow.model(report,catalog,known,priorities))}
      <details class="evidence-examples"><summary>Job examples behind these options</summary><div class="cards">${cards||'<p>No learning priorities can be inferred from this selection.</p>'}</div></details>
      <section class="limits"><h2>Read these results responsibly</h2><ul><li>Limited India source sample; this does not cover all Indian hiring.</li><li>Mentions are not confirmed requirements. Automatic extraction is not human-validated.</li><li>Identical descriptions are grouped; groups are not independently verified unique vacancies.</li><li>Check the original ads for expiry, experience, working hours and eligibility. This report does not measure job readiness.</li></ul><details><summary>All data limitations</summary><ul>${(report.limitations||[]).map(text=>`<li>${escape(text)}</li>`).join('')}</ul></details></section>
      <footer>Sources: ${report.source_attribution.map(source=>link(source.attribution,source.credit||source.name)).join(' · ')}<p>Open this report in your browser to read or print it. Choose Save as PDF in the print dialog for a PDF copy.</p></footer></main></body></html>`;
  },
  csv(rows) {
    const cell = value => {
      let text = value == null ? '' : String(value);
      // Source fields are untrusted. Prevent spreadsheet formulas, including
      // formulas hidden behind whitespace, rather than relying on CSV quoting.
      if (/^[\s\uFEFF]*[=+@-]/u.test(text)) text = "'" + text;
      return '"' + text.replace(/"/g, '""') + '"';
    };
    return '\uFEFF' + rows.map(row => row.map(cell).join(',')).join('\r\n') + '\r\n';
  },
  skillRows(report, counts, catalog, known) {
    const labels = new Map(catalog.map(skill => [skill.id, skill]));
    return [
      ['Skill', 'Category', 'Ads mentioning skill', 'Ads in sample', 'Share of sample (%)', 'In my selected skills', 'Role', 'Experience filter (title based)', 'Collected through (UTC)', 'Sources', 'Coverage', 'Interpretation', 'Data type'],
      ...counts.map(item => [
        labels.get(item.skill)?.label || item.skill,
        labels.get(item.skill)?.category || '', item.posting_count,
        report.postings.length, report.postings.length ? +(100 * item.posting_count / report.postings.length).toFixed(1) : 0,
        known.has(item.skill) ? 'Yes (self-reported)' : 'No', this.role(report.filters.role),
        this.level(report.filters.level), report.coverage.observed_to,
        report.source_attribution.map(source => source.credit ? source.credit+' ('+source.attribution+')' : source.name).join('; '),
        'Explicit India postings; limited source sample',
        'Mentions are not confirmed requirements. Automatic extraction is not human-validated.',
        report.mode === 'synthetic' ? 'Fictional demo data' : 'Collected source ads',
      ]),
    ];
  },
  jobRows(report, postings, catalog, selected) {
    const labels = new Map(catalog.map(skill => [skill.id, skill.label]));
    return [
      ['Job title', 'Company', 'Location', 'Experience (title based)', 'Skills mentioned', 'Description preview', 'Original job links', 'Sources', 'Posted (UTC)', 'Collected (UTC)', 'Source expiry (UTC)', 'Role filter', 'Experience filter', 'Evidence skill filter', 'Coverage', 'Work arrangement', 'Source filter', 'Work arrangement filter', 'Data type'],
      ...postings.map(posting => [
        posting.title, posting.company, posting.location, this.level(posting.seniority),
        [...new Set(posting.visible_mentions.filter(m => !m.negated).map(m => labels.get(m.skill) || m.skill))].join('; '),
        Array.from(posting.clean_text).slice(0, 280).join('') + (Array.from(posting.clean_text).length > 280 ? '…' : ''),
        posting.cluster_members.map(member => member.url).join('\n'),
        [...new Set(posting.cluster_members.map(member => {const source=report.source_attribution.find(s=>s.id===member.source);return source?.credit?`${source.credit} (${source.attribution})`:member.source;}))].join('; '),
        posting.posted_at, posting.observed_at, posting.expires_at,
        this.role(report.filters.role), this.level(report.filters.level), selected ? labels.get(selected) || selected : 'All skills',
        'Explicit India postings; check original work mode, eligibility and current status',
        posting.work_mode === 'unknown' ? 'Not stated by source' : posting.work_mode || 'Not stated by source',
        report.filters.source === 'all' || !report.filters.source ? 'All sources' : report.filters.source,
        report.filters.work_mode === 'all' || !report.filters.work_mode ? 'All arrangements' : report.filters.work_mode,
        report.mode === 'synthetic' ? 'Fictional demo data' : 'Collected source ads',
      ]),
    ];
  },
};

if (typeof module !== 'undefined') module.exports = RoleRadarExports;
