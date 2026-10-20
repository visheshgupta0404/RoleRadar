# Source register and feasibility decisions

## Additional India source checkpoint — 20 October 2026

Himalayas collection correctly returned cached/no network: its next daily refresh is eligible on 21 October at 10:22 IST. A JobTech query using its official India country concept returned zero live hits; no overseas jobs were substituted.

**Job Opportunities API** now has a budgeted, tested connector and a completed initial keyed pilot. Its [terms](https://jobopportunitiesapi.org/terms) explicitly permit retention, analyses and product display on the free Explore plan within record limits, with visible linked `Data: Job Opportunities API` credit and takedown handling. The [published free plan](https://jobopportunitiesapi.org/docs/account/plans) allows 1,000 returned records/month (including rereads), with no card. Public country metadata reported 66,376 live India rows, 58,843 with descriptions and 3,536 employers; these are all-role upstream counts, not retained or DE/ML-validated rows. The pipeline requires source-published country/description and keeps inferred country out. The live pilot returned 100 rows and retained 44: 28 DE and 16 ML; 20 outside-role and 36 without published India evidence were excluded. Of the new rows, 1 is explicitly remote, 4 hybrid, 3 onsite and 36 work-mode unknown. The source published no expiry for 41; no expiry was invented. Free-plan usage checked at 100 of 1000 records. Actual DE/ML retention is an initial contract check, not a manual description-completeness or relevance-precision evaluation. See JOA_SETUP.md and `audit/india-additional-data-2026-10-20.json`.

LocoJobs was not retained: its developer rules discourage long storage, and most roles have confidential agency employers. Indian API requires a key and durable-use terms were not established in this check. No job descriptions from these candidates were saved. No paid plan, account or message was created on the user's behalf.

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

## Deeper India collection — 20 October 2026

Rechecked the official Himalayas API documentation and attribution terms at https://github.com/Himalayas-App/remote-jobs-api before expansion. Once the daily cache window elapsed, collected five pages for each of the four existing DE/ML/AI queries: 20 requests, 400 retrieved results, 205 eligible occurrences and 140 unique source IDs after removing 65 query overlaps. The database now retains 142 source IDs, including 55 previously unseen IDs; all prior identities remain intact. Source-provided expiry updates contribute to the served increase from 84 to 142, so that increase must not be described as 58 new source IDs.

Current served groups: 74 DE and 68 AI/ML across 100 employers. All have explicit India country evidence, source links and expiry metadata. The larger sample has only one explicitly junior/entry DE title and no explicitly junior/entry AI/ML titles. This does not establish absence of fresher hiring. Onsite/hybrid coverage and source diversity remain missing; no accuracy or representativeness improvement has been measured. No additional source, scraping service, paid account, API credential or recurring schedule was added.

The database was backed up first. Integrity check, India-only report responses, ID preservation and the subsequent no-network cache guard were verified. Only aggregate evidence is committed in `audit/india-coverage-expansion-2026-10-20.json`; local databases and text stay ignored. The refresh script defaults to this five-page bound and retains a validated `-Pages 1..5` option.

## Broader source screen — 20 October 2026

Reviewed Hopin, Jobvetta, Remotive, Jobicy and The Muse for the missing India coverage. No additional connector or job-description corpus was added. Official links and bounded observations are in `audit/india-source-screen-2026-10-20.json`.

- Hopin's OpenAPI CC-BY-4.0 declaration covers aggregate hiring statistics, explicitly excluding individual descriptions. Health/filters were checked; no listings collected. No matching DE/ML/AI role-filter entries in that response is not proof of absent jobs.
- Jobvetta needs a registered API key and restricts bulk download/republication. No account or key was requested.
- Remotive's API sharing language and general copying restrictions need reconciliation for retained descriptions. Remote-only listings also leave the onsite/hybrid gap.
- Jobicy documents attributed app/research use, but its single current locations-taxonomy response had no explicit India entry. No job query followed and no APAC/Anywhere inference was substituted. This is not a claim that Jobicy has zero India-eligible jobs.
- The Muse requires application registration; access and launch-cohort fit remain unverified.

The project therefore continues with its existing limited Himalayas sample. The next executable validation step is human development review, not inflating source counts or presenting remote-only data as national coverage.
