# Role expansion — 24 October 2026

RoleRadar now covers 13 technical career groups in India. This is the first measured expansion beyond DE/ML, not evidence of a large audience, national coverage or validated recommendations. Nontechnical careers and overseas coverage remain outside this release.

## One catalog, consistent behavior

`src/jsi/role_catalog.json` defines stable IDs, visible labels, groups, title patterns, collection terms and foundation heuristics. Python loads it through `roles.py`; `/roles.js` supplies public fields to the browser. `role-tools.js` shares names and heuristics across URL/session validation, flowcharts and downloads. Existing `data`/`ml` links remain valid. The annotation CLI accepts the same role IDs, but the existing 30 DE drafts remain untouched.

Title rules are candidate selection, not human occupational labels. A title such as Software Engineer — Frontend may occur in two cohorts. Never sum their counts as unique vacancies. Narrow patterns intentionally miss some synonyms; a description mentioning a role does not establish the posting's role. Recall and precision require human evaluation by role.

## Measured local coverage

The backed-up, one-page-per-term Himalayas run used 25 India-restricted searches, returned 500 appearances and retained 316 distinct source IDs after country/timezone/expiry/title checks. It removed 66 repeats across queries and added 257 previously unseen source IDs. Current store: 443 records, 441 unexpired or unknown-expiry source ads (399 Himalayas and 44 JOA records before expiry filtering). Per-role counts below are source ads before exact-text grouping and can overlap.

| ID | Role | Source ads |
|---|---|---:|
| data | Data engineering | 105 |
| ml | AI / ML engineering | 85 |
| analyst | Data analysis / BI | 16 |
| scientist | Data science | 23 |
| analytics | Analytics engineering | 4 |
| backend | Backend development | 19 |
| frontend | Frontend development | 25 |
| fullstack | Full stack development | 22 |
| software | Software engineering, general | 41 |
| devops | DevOps / SRE / cloud | 43 |
| qa | QA / test automation | 24 |
| mobile | Mobile development | 36 |
| security | Cybersecurity | 24 |

This remains a bounded, remote-heavy convenience sample with weak early-career coverage. Counts change with expiry and refresh. Tiny and empty cohorts must not produce confident market or learning claims.

## Skill intelligence

Candidate taxonomy `rules-0.5` adds web/mobile frameworks, HTML/CSS, testing, observability, Excel and security terms. The original eight-skill baseline is unchanged; the expanded dictionary is not validated ML. React Native is distinguished from standalone React. Some aliases intentionally favor precision: Golang is recognized, but ordinary prose “go” is not a reliable language label.

Foundation ordering depends on the target: frontend uses HTML/CSS/JavaScript; DE uses Python/SQL; analytics engineering uses SQL/dbt. Roles with competing language stacks use mention frequency instead of pretending one language is universally mandatory. These are heuristics, not learned prerequisites or causal career advice. Selected skills are excluded from suggestions. Empty samples stay empty.

## Collection and operational boundaries

Default `scripts/refresh.ps1` allows two pages per term: at most 50 requests across 25 terms, spaced and daily-cache guarded. The measured first expansion used `-Pages 1` (25 requests). The CLI supports one to five pages per term; five now means at most 125 requests, not the old 20-request DE/ML bound. No recurring collector is installed.

JOA normalization and query policy support the same catalog. Its changed query hash deliberately refuses previous-policy resume cursors. The wider query was checked against the [public query contract](https://jobopportunitiesapi.org/openapi.json) and synthetic tests, not executed with the user's key in this expansion. No JOA allowance was consumed. Do not reuse an older DE/ML checkpoint under the broader policy. Source credit, country provenance, returned-record budgets and atomic checkpoint recovery remain required.

Himalayas search behavior and daily caching were rechecked against its [official API documentation](https://github.com/Himalayas-App/remote-jobs-api). Public reports continue enforcing India on the server. A larger role list does not establish onsite coverage or national representativeness.

## Evidence and next expansion gates

Software regressions cover every catalog role, negative title cases, explicit India scope, source retrieval overlap, role-specific ordering, session/URL persistence, export names and new skill spans. `/api/catalog` sends coverage and taxonomy without descriptions or extraction, keeping setup lighter than fetching the entire corpus.

A new local backup/restore/Parquet drill verifies all 443 records and 4,897 candidate mentions with exact source-text spans. Browser verification covers a 25-ad frontend report, HTML/CSS/TypeScript leads with JavaScript selected as a test input, 16 matching HTML evidence ads and a correctly named readable download. These checks establish software behavior, not human accuracy. The test profile is restored afterward.

Before claiming a platform at scale: improve permitted source/experience coverage, label and evaluate each role, validate useful decisions with actual users, and measure hosted reliability/capacity. Do not add accounts, resume ranking, payments or distributed infrastructure merely to make the architecture look larger.
