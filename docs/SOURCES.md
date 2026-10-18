# Source register and feasibility decisions

Review started 16 October 2026; inspect audit/latest.json for actual UTC fetch time. Parent observations are historical context, not this run's measurements.

| Source | Evidence and use decision |
|---|---|
| Remote OK | Public JSON feed: https://remoteok.com/api . Metadata requires source credit, followed job links and no logo without written permission. General terms https://remoteok.com/legal and feed FAQ https://remoteok.com/faq reviewed at initial setup. Attribution is a clear requirement; storage, extraction, redistribution and model-use permission remain unresolved. Transient feasibility audit only. |
| Arbeitnow | https://www.arbeitnow.com/api/job-board-api . API terms https://www.arbeitnow.com/terms section 11 require a link back and allow revocation; review the entire license section before retention/publication. No durable corpus/model use clearance claimed. Pagination must be measured explicitly. |
| Adzuna | Official search docs https://developer.adzuna.com/docs/search return a description snippet. Quotas at https://developer.adzuna.com/docs/terms_of_service were reported as 25/minute, 250/day, 1000/week, 2500/month by parent; recheck before use. Quotas alone do not determine statistical adequacy. Not primary MVP source. |
| The Muse | Official API https://www.themuse.com/developers/api/v2 ; registration beyond testing. Paid Apify is not inherently necessary. Deferred. |
| USAJobs / academic Adzuna | Access and fit not validated. Deferred. |

Parent live observations: Remote OK 99 jobs, all descriptions nonempty, raw HTML 551–17,745 characters, 41 above 5,000. Arbeitnow 300 returned, first 100 audited, all nonempty, 685–15,339 characters, 54 above 5,000, next link present. These contradict a universal 5,000-character cap; neither length nor nonempty text proves completeness.

## Remaining gates

Direct Arbeitnow /terms check on 17 October confirmed section 2 limits the website-material license to personal noncommercial transitory viewing, with restrictions on copying, modification, public display and mirroring. Its relationship to API-derived retention/extraction is not resolved by the API attribution clause. Treat corpus retention, extraction/model use and publication as unsupported until clarified or replace this source. Only aggregate feasibility measurements were retained in this project.

- Manual publisher-page comparison and eligible geography review: pending.
- English DE relevance precision: pending; title candidate counts are a proxy only.
- Cross-source overlap and verified unique clusters: pending; do not equate record counts with jobs.
- Raw posted date interpretation, timezone and future/stale outliers: deeper validation pending.
- Durable storage, derived extraction, model processing and publication terms: unresolved. This is an evidence register, not legal clearance.

Do not run collection on a schedule or persist posting text until the relevant uses are supported by source terms or permission. If a source fails, replace it or narrow coverage before changing the project.


## Current implementation decision — 18 October 2026

This section supersedes the initial transient-only gate for the two sources below.

- **JobTech / Arbetsförmedlingen:** official dataset register https://data.jobtechdev.se/dataset/job-ads/ explicitly lists JobSearch as public JSON under CC0. Live adapter uses https://jobsearch.api.jobtechdev.se/search and stores only canonical posting fields, not recruiter contact structures. This is Sweden-focused data. Source publication timestamps without an explicit timezone are left null rather than guessed. Role queries and bounded pages are a convenience sample, not complete market coverage.
- **Remote OK:** current https://remoteok.com/legal explicitly addresses API-data use with source hyperlinks; feed metadata also requires attribution and job links. We use a bounded local display/analysis snapshot with source and original links. This is not a blanket license for external model training, unrestricted bulk redistribution or trademark use. The current DE annotation pilot contains JobTech records only. Do not train on Remote OK text without establishing appropriate model-use rights.
- **Arbeitnow:** remains disabled for durable collection because of the unresolved license conflict documented above. Its existing transient audit is retained as historical evidence only.

One run collected 48 relevant JobTech and 1 Remote OK records. Queries are title-filtered after retrieval; a success does not certify a complete or representative corpus. API source descriptions are not automatically guaranteed to match employer originals. Human completeness and eligibility review are still required.


## India launch source decision — 18 October 2026 (supersedes served geography)

Primary: **Himalayas**, official publisher documentation: https://github.com/Himalayas-App/remote-jobs-api . API: https://himalayas.app/jobs/api/search . Provider documents full HTML descriptions, country restrictions, country query filters, daily cache, attribution and permitted product use. Link back to each Himalayas listing and credit the source; do not redistribute to third-party aggregators. Data is not MIT-licensed just because example code is. No separate general-purpose model training right is asserted.

Collection: four bounded DE/ML/AI keyword queries, two pages each for the initial sample; country=IN, exclude_worldwide=true, sort=relevant. Search retrieval is broad; local title matching and source country/timezone/expiry checks are mandatory. Stable guid deduplicates query overlap before atomic ingestion. API country matching is verified locally rather than trusted alone.

Observed: 87 relevant records, 31 DE and 56 ML/AI; all displayed as Remote, India based on explicit locationRestrictions. Initial source sample only, not all India jobs. Source expiry is used to omit already-expired incoming records; old ingested records are not automatically declared closed on feed disappearance. Refresh at most daily.

Legacy JobTech/Remote OK data and adapters are retained separately. Neither is used by the India default refresh. Arbeitnow remains disabled. JobsForce India was investigated via its official OpenAPI document but not adopted: retention/redisplay terms and cohort coverage need review. No paid API or credentials are currently required.


## Metadata migration refresh — 19 October 2026

A single bounded extra refresh was used to capture newly retained expiry/country metadata rather than infer it from old display labels. Eight requests retrieved 160 results, 110 relevant occurrences and 86 unique source IDs after removing 24 query overlaps. The historical/current store still has 87 source IDs: the one not reobserved is not declared closed. Routine refreshes now enforce the daily cache guard, verified by a following cached/no-network result. No new source or paid access was added.


## Additional India source feasibility — 19 October 2026

JobsForce India's official public API and terms were reviewed: https://jobsforceindia.com/terms-of-service and https://jobsforceindia.com/openapi.json . Two 20-result first-page samples for DE and ML engineer queries returned only fallback word matches and zero titles satisfying the launch role rule. The sample listed agency hiring; employer identities were not guessed. The source was not added merely to increase the connector count. This is a bounded relevance audit, not a finding that no relevant jobs exist or that the listings are fraudulent. Aggregate evidence is in `audit/india-source-audit-2026-10-19.json`; no job-description corpus was retained.
