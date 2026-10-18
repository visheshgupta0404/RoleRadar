# Project contract and staged delivery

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
