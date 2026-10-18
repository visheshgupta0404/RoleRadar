# Initial feasibility findings — 17 October 2026

Run: 2026-10-17 10:47 UTC (16:17 Asia/Calcutta). See latest.json for machine-readable measurements. One response per source, no pagination followed, no job descriptions retained.

| Measurement | Remote OK | Arbeitnow |
|---|---:|---:|
| Records | 99 | 300 |
| Nonempty descriptions | 99 | 300 |
| Raw HTML length range | 543–17,737 | 1,615–43,239 |
| Above 5,000 characters | 43 | 250 |
| DE title candidates | 0 | 6 |
| Adjacent ML title candidates | 0 | 6 |
| Missing location | 41 | 27 |
| Missing source ID / posted date | 0 / 0 | 0 / 0 |
| Duplicate IDs within response | 0 | 0 |
| Next page supplied | Unknown/not tested | Yes |

Candidate regex matches English data engineer/engineering and machine learning/ML engineer titles; it misses other titles and does not validate English descriptions or role relevance. ML/DE counts may overlap and must not be added as distinct jobs. Missing location is not worldwide eligibility. No unique cross-source job-cluster count is available.

Decision: keep the finalized project, but these snapshots alone do not support a 30-posting English DE labeling pilot. After reviewing source-use terms, test bounded Arbeitnow pagination, manually assess relevant candidates, and consider another suitable permitted source or longer authorized observation period. Do not broaden the cohort silently. No claim of statistical representativeness, full descriptions, human labels or extraction quality follows from this audit.

Four synthetic software checks passed: alias/boundary matching with evidence offsets, conservative handling of negation, feed metadata exclusion, and empty-feed failure. These are correctness checks, not human evaluation scores.

Next concrete work: finish source-use review; compare an initial sample against publisher pages using docs/EVALUATION.md; review English/DE/geography inclusion; then prepare the timed 30-posting human pilot. Baseline uses eight canonical skills and defaults requirement class to unclear. No UI, LLM calls, schedule, corpus, credentials or outreach has been added.
