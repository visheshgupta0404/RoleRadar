# RoleRadar: audience, user experience, and value

## Current audience expansion — 24 October 2026

The launch audience now includes Indian candidates exploring 13 technical careers across software development, data/AI, infrastructure, quality and security. Grouped role selection shows actual source-ad coverage; report names, skill heuristics and exports follow the selected role. Counts and limitations are documented in ROLE_EXPANSION.md. The older data-only audience table and initial increments below are historical context, not the current scope. This remains career exploration, not candidate screening or evidence of user adoption.


Status: local early product implemented on 18 October 2026: role-title/location filters, mention frequencies, evidence, in-memory profile comparison, and report export. The demo uses eight fictional postings. Demand, real-corpus performance, requirement classification, deduplication, co-occurrence, trends and production hosting remain unvalidated or unimplemented. Future-tense sections describe target behavior; README records current status.

## Current product increment — 18 October 2026

The earlier status describes the initial synthetic release. The current local product also supports real JobTech/Remote OK snapshots, exact-text consolidation, expanded extraction with explicit rule uncertainty, co-occurrence and a human annotation workspace. The initial overseas pilot is superseded by 30 India-scoped DE examples ready for review. No market representativeness, human extraction score, user validation or public deployment has been established. See RELEASE_STATUS.md for the authoritative current boundary.

## Purpose

Help job seekers answer: **Which skills repeatedly matter for the roles I can realistically apply to, and what should I investigate learning next?**

The system organizes evidence from job descriptions, reduces duplicate counting, separates required from preferred skills, and optionally compares requirements with a user's self-reported skills. It supports a decision; it does not prescribe a guaranteed career path.

## Target audience

| Audience | Need | Priority |
|---|---|---|
| Students and early-career candidates in India targeting data engineering | Understand recurring requirements without reading many repetitive listings | Primary; initial validation audience |
| Candidates moving from an adjacent role into data engineering | Compare existing skills with requirements for a specific role and geography | Secondary; validate after the initial workflow |
| AI/ML engineering candidates | Understand a separate role cohort without mixing it with DE requirements | Later, only when source coverage supports it |
| Career mentors and placement teams | Inspect evidence behind learning advice for a selected cohort | Potential later audience; not validated |

Recruiting teams and employers are not the initial customer. This is not a candidate-screening or employee-ranking system. No users, partnerships, willingness to pay, or adoption have been established yet.

## Problem in a user's day

A student sees many tools across job descriptions and cannot tell whether each is essential, optional, or simply part of a company's technology stack. Reposted jobs can make a skill look more common than it is. Senior roles, restricted remote jobs, and unrelated titles can distort the student's view further.

The product brings the relevant evidence into one filtered report. It does not assume that job-posting frequency alone determines the best learning choice; prerequisites, personal goals, and available time still matter.

## Planned user workflow

1. **Choose a role.** Start with data engineering. Keep ML engineering separate.
2. **Select applicable filters.** Geography, work arrangement, seniority, and observation period, where the source data supports them. Show unknown values rather than guessing eligibility.
3. **Review coverage.** Show sources, collection dates, freshness, relevant unique postings, and excluded or uncertain records. Warn when evidence is insufficient; do not produce confident trends from tiny cohorts.
4. **Inspect requirements.** Show normalized skills, required/preferred/mentioned/unclear categories, frequencies, and co-occurrence with supporting examples.
5. **Optionally enter your skills.** Use a simple checklist initially. Treat this as self-reporting, not proof of competence. Resume upload is outside the initial scope.
6. **Compare gaps.** Identify recurring requirements absent from the supplied profile. Let users inspect the postings before deciding what to learn.
7. **Open original listings.** Provide attribution and permitted source links so users can verify context and assess actual eligibility.

## Example experience

Illustrative only; numbers below are not measured results.

> A student chooses entry-level data engineering and an eligible region. The report contains 80 unique postings after identifying 20 duplicate records. SQL is explicitly required in 52 postings; Airflow is preferred in 10. The student reports Python and SQL, but not Airflow. The report lists Airflow as a possible learning gap with source examples, while making clear that it is optional in those postings.

The student can inspect which skills appear together and decide whether a suggested gap fits their goals. These examples must not imply that all remote jobs accept applicants worldwide or that every job in the region was collected.

## What the report contains

| Report section | Meaning |
|---|---|
| Cohort and coverage | Role, filters, dates, source mix, counts, missing metadata, freshness, and known limitations |
| Recurring skills | Number and percentage of eligible unique posting clusters mentioning each normalized skill, separated by requirement type |
| Co-occurring skills | Skills observed together, with pair counts and denominators; no claim that one causes hiring success |
| Personal comparison | Explicit requirements missing from the user-supplied profile, with optional skills clearly separated |
| Evidence | Permitted text excerpts, requirement context, extraction uncertainty, and original links |
| Trends, later | Changes within comparable observed cohorts, only when enough historical coverage exists |

Counts are based on unique posting clusters, not keyword repetitions. A job can contain multiple skills and ambiguous statements. Deduplication and extraction errors remain possible and should be inspectable.

## Initial scope and exclusions

Initial delivery: a snapshot skill report for English-language DE postings, evidence, source attribution, and optional skill-profile comparison. India is the exclusive launch market. Current live source coverage is India-listed remote roles; onsite/hybrid and fresher demand are not yet represented adequately.

Later: historical trends, saved comparisons, and ML-engineer cohorts if data supports them.

Excluded initially: a general job board, automatic applications, recruiter screening, verified proficiency assessment, salary guarantees, a universal employability score, and a personalized curriculum generator.

Do not present a 90-day report until 90 days of permitted history are available. Do not declare a job expired merely because it disappears from a feed. Insufficient or stale data must be visible to the user.

## Measuring usefulness

Product success is separate from extraction accuracy. Pilot with the project owner and, if available, a few consenting peers; recruitment and outreach are not automatic.

- Ask users to answer a specific learning-priority question with their usual approach and with the report. Record task time and whether their answer is supported by original postings. Account for practice/order effects when comparing.
- Check whether users understand required versus preferred skills, coverage limits, and self-reported gaps.
- Record misleading recommendations, missing evidence, eligibility mistakes, and requested corrections.
- Report actual observations and sample size. Do not claim time savings, improved employability, or market validation before measuring them.

Extraction precision/recall/F1 and duplicate precision/recall are evaluated separately in [EVALUATION.md](EVALUATION.md). No numerical success thresholds have been established yet; set acceptance criteria before the pilot.

## Trust and privacy

Every aggregate must be traceable to its sources and processing versions. Follow source permissions and attribution requirements. Begin with manually entered skill names; avoid collecting resumes, contact details, or other unnecessary personal information. If profiles are persisted later, provide clear retention and deletion behavior before enabling that feature.

The core promise is **transparent evidence for a learning decision**, not a prediction that a person will get hired.

## India launch acceptance rules

- All public reports enforce India scope server-side; there is no worldwide selector or query override.
- Unknown, worldwide-only, APAC-only, foreign-country and incompatible-timezone records do not enter the India feed. An explicit India restriction can coexist with other countries.
- The first dataset covers remote work accessible from India, including international employers. This is location scope, not an Indian citizenship requirement or an Indian-owned employer filter.
- Source country metadata is not a guarantee that an individual meets employment, work authorization, seniority or scheduling requirements.
- Prioritize reliable domestic onsite/hybrid sources and real early-career coverage before overseas expansion. Do not scrape restricted boards or buy access without a concrete source decision.


## Guided usability refinement — 18 October 2026

The job-seeker entry point is now three steps: target role/experience titles, self-reported skills, and Build my report. Initial loading shows available coverage, not a large analytical dashboard. Results show up to three investigation leads, a small practice example, matching source evidence, and a readable text download. Detailed coverage and raw JSON are secondary. No annotation task blocks normal use.

The recommendation ordering is explicit: Python/SQL foundations when present, then non-negated skill frequency. Counts deduplicate mentions within each job group. This is not ML ranking or a readiness score. Empty junior cohorts explain the data gap; broadening to senior-inclusive results is an explicit action. Target changes hide old results. Profile changes update guidance and the summary immediately without sending skills to the server.

Double-click Open RoleRadar.cmd for a local start; it verifies the India app, avoids starting a duplicate listener and opens the browser. It does not install a startup task or expose the app publicly.
