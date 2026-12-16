# RoleRadar: detailed project notes

For the overview, see the [README](../README.md).

**India-first, evidence-backed job skill intelligence.** Discover recurring skills, inspect the original context, and compare a selected job cohort with your own skill list.

**24 October role expansion:** 13 career groups now include frontend, backend, full stack, general software, mobile, QA, DevOps/SRE/cloud, cybersecurity, data analysis, data science and analytics engineering alongside DE/ML. Collection, reports, saved selections and exports use one shared catalog. Current store: **443 records; 441 unexpired/unknown-expiry India source ads**. Coverage varies sharply (analytics engineering: 4; frontend: 25); roles can overlap. See [role coverage and expansion boundaries](ROLE_EXPANSION.md). This supersedes the historical DE/ML-only counts below.

## What works now

- India-scoped public API collection from Himalayas (legacy JobTech/Remote OK adapters retained for later research), with bounded pagination/retries, source links and fetch-run status.
- Validated canonical records, atomic SQLite migrations, version history, structured country/work-mode/expiry metadata, late-arrival handling and repeat-import safety.
- Thirteen title-based role cohorts, source/work-arrangement/location/seniority/language filters and exact-text consolidation. The job evidence page has source and work-arrangement dropdowns with a clear-filter action.
- Original eight-skill baseline plus an expanded dictionary with conservative English requirement/negation rules.
- Skill frequencies, co-occurrence, source evidence, self-reported profile comparison, readable reports and spreadsheet downloads.
- Categorized skill selection (languages, SQL, libraries, data tools, databases, cloud and analytics), global search and removable selection chips. Job descriptions lead with up to five short source highlights and skill chips; the original text stays collapsed for deeper checks.
- A browser-based annotation workspace with exact spans, draft/history saving and concurrent-edit protection.
- Extraction and duplicate-pair evaluation; a trainable JSON-based context classifier with training/holdout checks.
- Typed DuckDB/Parquet export, coverage/quality/readiness checks, verified backup/restore and optional Waitress serving.
- OS-owned locks for collection and annotation writes, a daily provider-cache guard, HTTP integration tests, structured request logs and same-dataset extractor benchmarking.

**Status:** v0.3 local MVP with reliability checks. No human gold annotations, measured real-data ML accuracy, production adoption or public deployment is claimed. Rules are estimates. The ML classifier is not active in the public report; it needs human development labels and held-out evaluation first. Trend reporting stays disabled until comparable historical coverage exists.

## Quick start

From the project folder, with Python 3.11+:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[serve,analytics,dev]"
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\roleradar --demo --production
```

Open http://127.0.0.1:8765. Demo postings are fictional and labeled accordingly. Stop the server with Ctrl+C.

To open the app without terminal commands, double-click **Open RoleRadar.cmd** in this project folder. It starts the local India server when needed, reuses an existing instance, and opens your browser. No account or annotation work is needed to use the report.

### Product pages

| Route | Purpose |
| --- | --- |
| `/` | Home and starting point |
| `/profile` | Choose your target and skills |
| `/report` | Your learning leads and report download |
| `/skills` | All skill mention counts in your target cohort |
| `/jobs` | Job descriptions and skill-specific evidence |
| `/about` | Method, source attribution and limitations |
| `/annotate` | Separate local research workspace |

Role and experience filters travel in report/evidence URLs. Your selected skills stay in this tab's session storage, survive refresh, and are not included in URLs. Direct links and browser back/forward work. No account or server-side profile storage is used.

On Job evidence, source and work-arrangement choices also survive refresh/back through the URL. They apply to that page and its CSV export; report/skill pages return to the full role/experience cohort. Unknown work arrangements are labeled **Not stated by source**. The product API avoids duplicate mention/context payloads; Advanced JSON keeps the full technical view.

For a terminal-based start:

```powershell
.\scripts\start.ps1
```

This opens the existing local data, not a fresh fetch. The review workspace is http://127.0.0.1:8765/annotate. It contains 30 unreviewed India-scoped DE examples. The earlier overseas pilot is archived and must not be labeled for this India launch. You must perform the human annotation yourself before a genuine accuracy claim is possible.

## Refresh data deliberately

**Second source connected:** [Job Opportunities API setup](JOA_SETUP.md). The first 100-record live pilot retained 44 India DE/ML ads after excluding 20 outside-role and 36 without published India evidence. Current total: **186 served ads — 102 DE and 84 AI/ML — across two sources and 134 employer names**. Work modes: 143 remote, 4 hybrid, 3 onsite, 36 unknown. Free Explore usage checked: 100 of 1,000 returned records/month. The local `.env` key and all job data stay ignored. More records do not establish ML accuracy; no human labels have been completed.

```powershell
.\scripts\refresh.ps1
```

The India database is `data/roleradar-india.sqlite`. Default collection uses Himalayas with `country=IN` and `exclude_worldwide=true`; run at most once per day because the provider caches daily. The refresh script now allows two pages per term across 25 search terms (at most 50 requests); use `scripts/refresh.ps1 -Pages 1` for a smaller run. This is a single bounded refresh, not an installed recurring task. It records each source's outcome and returns nonzero if a source fails. Disappearance is never treated as confirmed expiry. The collector enforces the daily cache guard and prevents overlapping writes. Review [source decisions](SOURCES.md) before adding data sources or changing how their text is used.

India collection on 18 October 2026: 87 relevant Himalayas records/groups: 31 DE and 56 AI/ML. All explicitly list India in source country restrictions; worldwide-only/unknown locations are excluded. This is remote-role coverage from one source, not a representative estimate of Indian hiring or fresher demand. The earlier 49-record overseas database is preserved separately and no longer served. English-likely is a heuristic, not a verified label. Counts change with filters and later collection.

Earlier single-source expansion on 20 October 2026: 142 served India records/groups, comprising 74 DE and 68 AI/ML, across 100 employers. The five-page refresh added 55 previously unseen source IDs and updated observations; served counts rose from 84 to 142 after source expiry updates. All 142 have explicit India evidence, source links and expiry dates. Only one DE title and zero AI/ML titles are explicitly junior/entry level; unspecified titles are not classified as junior. [Aggregate collection and verification evidence](../audit/india-coverage-expansion-2026-10-20.json) contains no job-description corpus.

## Human evaluation: deferred at your request

The local India development pilot has 30 unreviewed drafts and no measured extraction accuracy. Human review is deferred while technical work is completed; no automatic human labels or model activation will replace it. When ready, open `/annotate` to review the first five, record actual minutes and note ambiguous cases before finishing the rest. The workspace displays human-review progress and a short labeling guide. Run `python -m jsi.cli review-readiness data/annotations/india-development-pilot.json` for draft validation and known split-leakage checks without creating labels or scores. See [the review guide](ANNOTATION_GUIDE.md). Wider India coverage, independent holdout evaluation, real user walkthroughs and hosting remain pending.

## User experience

1. Choose a tech career, inspect its coverage, then choose which experience-level titles to include.
2. Select the skills you already know, or leave them empty to see a starting point.
3. Select **Build my report**. Open **See job evidence** on a suggestion, inspect the source descriptions, and download a readable report if useful.

Suggestions put role-specific foundation heuristics first when present, then sort remaining skills by non-negated posting mentions. This is a transparent exploration rule, not a trained recommendation model. Profile selections stay in the browser tab's session storage and carry between pages and refreshes; edit the target in My skills to rebuild. Empty cohorts stay empty until the user explicitly broadens experience levels. The research annotation workspace is separate from the job-seeker flow.

### Downloads for everyday use

- **My report → Download readable report:** a self-contained HTML document led by a personal flowchart: selected skills → target role → up to three alternative next skills → practice and evidence review. Already selected skills are excluded from the options. Includes example job links, dates and limitations. Open it in a browser to read or print; choose Save as PDF in that browser's print dialog for a PDF copy. This is not a directly generated PDF file. A plain-text summary remains available.
- **Skill demand → Download skill spreadsheet:** CSV for Excel/Google Sheets, with categories, mention counts, denominator, sample share and self-reported selections.
- **Job evidence → Download job list:** CSV containing all matching ads, including an active evidence-skill filter, rather than just the visible page. Includes short description previews, source links and dates.
- **About the data → Advanced:** JSON remains available for developers and integrations, behind a collapsed technical option.

CSV files include UTF-8 encoding markers, quoted cells, readable filter names, source/coverage context and synthetic-data labeling when applicable. Source strings that could be interpreted as spreadsheet formulas are escaped. These exports do not certify job requirements, eligibility or proficiency.

Requirement labels show rule estimates; they do not certify that a skill is essential. Exact text groups estimate duplicates, not the number of open vacancies. Unspecified seniority is not entry level, and remote does not imply worldwide eligibility. India launch scope is geographic availability, not nationality: listings must explicitly include India; every candidate must still verify their own eligibility.

## Architecture

```text
Public feeds / permitted imports
  -> canonical contracts -> normalization -> transactional versioned staging
  -> exact-text groups + review-only TF-IDF duplicate candidates
  -> dictionary/rule extraction -> cohort analytics -> read API -> web interface
                              -> DuckDB / Parquet
Human review -> development/test labels -> baseline/rules/ML evaluation
```

Source code lives in `src/jsi`; tests in `tests`; synthetic examples in `examples`; documentation in `docs`; operational scripts in `scripts`. Generated databases, model artifacts, raw annotations, virtual environments and work files are ignored by Git. The approved integrated-lens wordmark is `src/jsi/static/roleradar-logo.svg`.

## Evaluate honestly

```powershell
.venv\Scripts\jsi evaluate examples/annotations.synthetic.json
.venv\Scripts\jsi evaluate data/annotations/india-development-pilot.json --split development --extractor rules
```

The first command demonstrates tooling on synthetic labels. The second intentionally refuses to score an unreviewed pilot. Never convert its empty labels into gold automatically. See [annotation instructions](ANNOTATION_GUIDE.md) and [evaluation protocol](EVALUATION.md).

## Verify a release

Install the serve, analytics and dev extras, plus Node.js for frontend checks. Run:

```powershell
.venv\Scripts\python scripts/verify.py
.venv\Scripts\jsi --database data/roleradar-india.sqlite quality
.venv\Scripts\jsi benchmark examples/annotations.synthetic.json
```

Verification writes a software-check report to `work/verification/latest.json` and fails if optional test prerequisites are missing and tests are skipped. Benchmark output above is synthetic only and intentionally cannot pass the human-evaluation release gate. GitHub Actions repeats the checks on Python 3.11–3.14, builds the package and smoke-tests a synthetic India demo in Docker. Current hosted results are visible in [Actions](https://github.com/visheshgupta0404/RoleRadar/actions).

Known source expiry dates are enforced at report time. A bounded migration refresh enriched 86 of 87 current records with actual source expiry/country metadata. The older unobserved record remains unknown, and is not called closed merely because it was absent from a bounded sample.

## Why this supports your career

| Area | Evidence you can develop |
|---|---|
| Data engineering | API ingestion, data contracts, incremental observations, SQL modeling, lineage, Parquet export and failure recovery |
| ML engineering | Annotation design, fair baselines, entity resolution, context classification, leakage controls and error analysis |
| Backend / operations | API boundaries, safe configuration, packaged commands, health checks, backup, tests and serving |
| Frontend / product | Accessible filters, honest loading/empty/error states, traceable evidence and feedback-driven decisions |
| Interviews | Explain measured results, tradeoffs and failures; do not claim employment guarantees or unmeasured business impact |

## Documentation

- [Product and audience](PRODUCT.md)
- [Architecture and contracts](ARCHITECTURE.md)
- [Human annotation workflow](ANNOTATION_GUIDE.md)
- [Evaluation protocol](EVALUATION.md)
- [Operations and deployment](OPERATIONS.md)
- [Source register](SOURCES.md)
- [Current release status](RELEASE_STATUS.md)
- [Completion criteria and remaining evidence](COMPLETION.md)
- [HTTP API contracts](API.md)

The project can be run locally now. Human labels, user validation, historical coverage and hosting credentials are external inputs, not accomplishments software can invent.
