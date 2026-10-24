# Project contract and staged delivery

## Tech-career scope expansion — 24 October 2026

The user explicitly expanded the audience beyond data science and ML. The implemented first step covers 13 technical role cohorts in India through one shared catalog, role-specific foundation heuristics and expanded skill extraction. One bounded Himalayas run added 257 new source IDs; 443 stored records yield 441 unexpired/unknown-expiry India source ads. Role cohorts can overlap and remain title heuristics. Human evaluation is still deferred and must eventually cover the new roles, not reuse a DE-only pilot as universal gold. See ROLE_EXPANSION.md for exact scope, counts and collection bounds. Hosting, adoption and accuracy are not claimed.


## Technical completion checkpoint — 20 October 2026

Human review is deferred at the user's request; the 30-record development draft is unchanged. Technical work adds schema v4 private JOA resume checkpoints with transactional progress, source/work-arrangement dropdowns and URL-aware filtered CSV exports, a smaller product API view, and serving-only content/version evidence caching after cohort selection. The default full API view and uncached evaluation behavior remain available. Environment files are excluded from Docker build context. A repeatable local restore/warehouse drill verifies all 186 current records and 2,452 rule mentions without changing posting history or labels. RELEASE_STATUS.md and COMPLETION.md distinguish these checks from human evaluation and public hosting, which remain pending.

## Additional India data checkpoint — 20 October 2026

The manual Job Opportunities API pilot imported 44 source ads from 100 returned records after strict role and published-country checks (20 outside role; 36 country-inferred/unknown excluded). Total served: 186, comprising 102 DE and 84 AI/ML, with two sources and 134 employer names. Modes: 143 remote, 4 hybrid, 3 onsite, 36 unknown. The connector backs up before collection, preserves provider/listing identity, budgets returned records, handles cursor failures and emits linked credit in the site/exports. The live API rejected requiring country through require_fields; the corrected request requires source descriptions and checks published India country locally. This initial 422 committed no rows; the corrected four-page pilot succeeded. Free Explore usage: 100/1000 records. Default Himalayas refresh stays daily guarded. Independent description completeness, representative sampling and accuracy remain pending; no model or human labels were created.

Finalized 2026-10-16. Audience: a third-year student building data engineering and ML engineering evidence. This is a skill-intelligence project, not a generic job board.

## Scope and reporting rules

Start with English data engineer postings. Review language explicitly; title regex is only candidate generation. Keep adjacent ML engineer postings in a separate cohort. The user selected India as the exclusive initial market on 18 October 2026. Overseas expansion is deferred until the India product succeeds. Remote describes arrangement, not worldwide eligibility. Show source mix, posting dates, unique verified clusters, role/location/seniority filters, denominator, freshness and employer concentration. Snapshot reports first; 90-day trends require 90 days of permitted history. Never equate first_seen with posted_at or disappearance with expiry. Use not_seen; closed requires source evidence. Personal skill gaps require a user-entered profile and never imply proficiency automatically.

## Milestones and exit evidence

1. Feasibility: inspect publisher-page completeness, English DE relevance, location restrictions, source overlap, terms and dates. Current audit is an initial partial measurement only.
2. Baseline and human pilot: freeze guidelines, have a human time and label 30 postings. Assistant labels are development suggestions, never human gold. Use results to size 100–300 labels within roughly ten hours; narrow scope if needed.
3. Reliable ingestion: Python connectors, Parquet and DuckDB; SQL/dbt only where useful. Validate idempotency, revision retention, pagination, failures and recovery before scheduling.
4. Evaluation: compare dictionary extraction to structured LLM or NER, then hybrid only if justified. Keep baseline if it wins. Evaluate dedup independently.
5. Evidence report: snippets, denominators, limitations and optional explicit profile. No whole-market or causal salary claims.
6. Deployment: one orchestrator when needed, scheduled permitted collection and monitoring; pilot with user and 2–3 peers if reachable. No outreach is authorized. FastAPI/UI later. No cosmetic Kafka/Spark.

## First implemented slice (18 October 2026)

Validated supplied JSON -> cleaned, versioned SQLite staging -> dictionary evidence -> JSON snapshot report. Safe repeat imports and transactional rollback are implemented; latest observations handle late arrival and normalized timestamps. Inputs in the demo are synthetic. See ARCHITECTURE.md and DEVELOPMENT.md. Frontend/API, scheduled live collection and human ML evaluation remain future work.

## Proposed analytical warehouse contract (not yet implemented)

Tables: sources, fetch_runs, raw_snapshots (only if permitted), source_postings, posting_versions, canonical_job_clusters, skill_taxonomy, skill_mentions, annotations, extraction_runs, user_skill_profiles.

Use unique (source_id, source_posting_id); source IDs upsert idempotently. Hash normalized content and preserve changed versions with cleaning version. Preserve raw posted_at and normalized UTC plus fetched_at, first_seen and last_seen. Separate source status from inferred not_seen. Skill evidence offsets refer to immutable cleaned version, with taxonomy/extractor version and requirement class. Record failure stage, response status and attempt count; partial/failed runs must not mark postings absent. Commit warehouse writes atomically and rerun safely. Never log credentials; use environment variables or a secret store later.

Dedup begins with deterministic IDs/URLs and an exact title/company baseline. Fuzzy title/company/location and embeddings generate candidates only. Verify before merging; distinguish revisions, reposts and genuine separate openings. Measure cluster overmerge. Low overlap is valid; never fabricate duplicate examples. Label synthetic/augmented pairs separately.

## India-first scope update

The served product uses a separate India database and enforces explicit India country labels on the server. Default refresh collects remote Himalayas postings explicitly listing India; worldwide-only, unknown and timezone-only matches are excluded. Onsite/hybrid and representative fresher coverage remain acquisition gaps. The old overseas database/pilot are preserved for lineage, not used in India results.

## Current delivery boundary — 19 October 2026

The initial-slice and proposed warehouse sections above describe historical planning. Current implementation includes the guided product, warehouse exports and v0.3 reliability checks. RELEASE_STATUS.md and COMPLETION.md are the authoritative current completion criteria. Human evaluation, broader India coverage, user validation and hosted operations remain genuine external-evidence gates.

## Product usability revision — 19 October 2026

The skill catalog now has seven explicit categories shared through the report API. SQL is grouped as a query language; PostgreSQL and other databases are separate. Search spans all categories and aliases, and selections survive category changes with removable chips. The candidate taxonomy adds C, C++ and C# as distinct skills in `rules-0.4`; the original eight-skill baseline is unchanged. C matching is deliberately conservative (uppercase standalone token); language versions such as C++17 are not covered by these aliases. This remains an unvalidated dictionary candidate.

Reports initially show three job cards, short source previews and expandable descriptions. Presentation splits flattened text into readable paragraphs, recognizes only literal source headings with colons and explicit bullet markers, and uses safe text nodes. These are reading breaks, not recovered original HTML or AI summaries. Canonical descriptions, hashes and annotation offsets remain unchanged. Source dates and automatic requirement estimates sit inside expanded details. Selection stays in the current tab and clears on reload.

Verification covers catalog completeness, C-family overlap, category/alias searches, retained source text, Unicode-safe preview boundaries, all existing backend checks, and browser flows at desktop and mobile widths. Usability changes do not establish extraction accuracy or broader market coverage.

## Separate product routes — 20 October 2026

Home (`/`), profile setup (`/profile`), report (`/report`), skill counts (`/skills`), job evidence (`/jobs`) and methodology (`/about`) now have separate URLs and focused views. Human annotation remains at `/annotate`. The shared header marks the active page. Role/experience filters and the selected evidence skill are explicit URL parameters; self-reported profile skills never enter those URLs.

The server explicitly allows these product paths, supporting direct navigation and refresh while retaining 404 responses for unknown paths. A small browser router handles history, page titles, heading focus, stale-request protection and retry states. Tab-scoped session storage now preserves profile choices across page changes and reloads; when storage is unavailable, only in-memory continuity is available. This supersedes the earlier clear-on-reload behavior. There is no user account or cloud profile persistence.

## Measured data expansion — 20 October 2026

Expanded the existing permitted India collector from two to five pages per query after the daily refresh window elapsed. The backed-up store gained 55 new source IDs; the served sample increased from 84 to 142 ads after refreshed expiry metadata (74 DE, 68 AI/ML). Counts refer to exact-text groups, not independently verified unique vacancies. Aggregate evidence, integrity/India-scope checks and unchanged local-data exclusions are recorded in `audit/india-coverage-expansion-2026-10-20.json`. Five pages is the reproducible refresh-script default, still bounded and daily-cache guarded. Broader source coverage, onsite/hybrid and genuinely useful junior cohorts remain acquisition work; adding records has not established ML accuracy.

## User-facing exports — 20 October 2026

The default report download is now a formatted, self-contained HTML document, with a separate plain-text summary. A browser can print the document or save it as PDF; no direct PDF generator is claimed. The embedded browser's native print action did not provide a reliable testable flow, so the app downloads the readable document without invoking a print dialog.

Skill counts and matching job evidence have dedicated CSV exports. Job downloads respect the current role, experience and evidence-skill filters and include all matching rows, not the three-card display limit. CSV cells are quoted, use UTF-8 BOM for spreadsheet compatibility and neutralize formula-like source strings. Reports retain denominators, source links, collection dates, self-report limitations and demo labeling. Source HTML is escaped, and report links allow HTTP(S) only. JSON is retained in a collapsed advanced section.

Verification includes actual browser downloads parsed with Python's standard CSV reader: 43 skill rows and 61 SQL-filtered job rows in the current DE cohort, with the denominator 74 and original links preserved. The downloaded HTML report was visually reviewed. Unit regressions cover quoting, multiline cells, formula strings, negation, empty samples, demo labeling and HTML/link safety.

## Personal skill flowchart — 20 October 2026

The report now leads with an accessible HTML/CSS flowchart, shared by the app and downloaded document through `flow.js` and `flow.css`. It shows self-reported selected skills, the target role and sample size, up to three alternative learning leads, then a practice/evidence-review step. Selected skills are excluded; arrows describe exploration choices rather than validated prerequisites or guaranteed learning dependencies. The existing foundation-first/frequency heuristic is unchanged. Empty samples and fully selected catalogs get explicit guidance without invented next steps.

On-screen branch buttons navigate to skill-filtered job evidence. Downloaded branches link to bundled source examples, and the downloaded document embeds the same responsive/print stylesheet without external dependencies or scripts. Counts and practice ideas are folded below the main visual to reduce repetition. Regression checks cover selection changes, empty/all-selected cases, evidence anchors and escaping; browser verification used an example Python/SQL selection, not a claim about the user's actual proficiency.

## Human evaluation readiness — 20 October 2026

The next dependency is five actual human reviews of the existing 30-record India DE development draft. The annotation workspace now explains labeling classes, displays human/first-five counts and recorded timing, and opens the next unfinished example. `review-readiness` validates draft text/spans/provenance without changing labels or scoring; checks duplicate IDs and known cross-split family/text/source-version leakage. It cannot prove actual human effort, discover every near duplicate or certify independent sampling. Current readiness: zero human reviews, 30 drafts, no structural issues detected, accuracy unknown. Provisional guideline hashes and the dataset fingerprint are recorded in `audit/india-review-readiness-2026-10-20.json`. Human labels remain ignored local data. Refine guidance after five reviews, complete development labels, then acquire a separately sampled holdout; no model activates automatically.

A five-source documentation/metadata screen did not establish a suitable new India source. No new descriptions were retained. Wider onsite/hybrid and junior coverage remains an explicit acquisition gap.

## Review workspace usability — 20 October 2026

Replaced the raw description textarea with a document reader alongside a focused mention editor; the layout stacks on small screens. Reading breaks, explicit source headings and bullets are rendered without changing canonical text. Flattened Markdown headings such as `## Company Overview` and attached list markers are handled as presentation, including the Delphic Global example. Every source character remains in DOM text order for exact range mapping; source markers are visually suppressed, not deleted. Selected evidence uses Python Unicode/code-point offsets, rejects partial words/surrogate halves, and trims surrounding whitespace. Selection feedback shows the chosen words; hashes and dataset controls are collapsed. Context defaults to unclear rather than assuming required. No labels, saved annotations or posting versions are changed by this revision.

## Concise job highlights — 20 October 2026

Both job evidence and the annotation workspace now lead with an extractive Job at a glance: at most five excerpts, each at most 180 Unicode characters. Explicit experience, responsibility and qualification sections are preferred; unstructured text falls back to source highlights. Excerpts retain source wording, including negation, and preserve preferred-section labels; clipped text ends in an ellipsis. This is a deterministic reading aid, not a generated or validated complete summary. The public evidence page additionally lists up to eight non-negated skill mentions with overflow count; these are unvalidated extraction estimates, not a required-skills checklist. Matching-skill context and original descriptions stay expandable. No skills are auto-suggested as annotation labels. The review confirmation is enabled after opening the original text; opening it cannot prove full reading. Canonical text, stored data, offsets and extraction results remain unchanged.
