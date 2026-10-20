# Architecture decision 001: local transactional pipeline first

Status: implemented first slice, 18 October 2026.

## Version 0.2 extension

`connectors.py` provides reviewed public-source adapters and run tracking. `extraction.py` retains the original baseline while adding a versioned candidate taxonomy and conservative context rules. `dedup.py` separates exact-text consolidation from review-only TF-IDF candidates. `evaluation.py`, `pair_evaluation.py`, `model.py` and `annotation.py` handle provenance-aware scoring, explicit development training and local human review. `operations.py` implements health, online backup and typed DuckDB/Parquet exports. `web.py` offers a loopback development server and a Waitress-compatible WSGI app. The browser never calls SQL or external model services.

SQLite schema version 2 adds original source URLs and a fetch-run ledger, preserving prior records. CSV is not used for warehouse storage. Optional runtime dependencies are pinned in pyproject.toml. No cloud credentials, scheduled task or public deployment is configured. The v1 sections below explain original decisions; RELEASE_STATUS.md supersedes their feature-completion statements.

## Boundaries

- `contracts.py`: canonical input validation and UTC normalization.
- `normalization.py`: deterministic HTML cleaning; evidence offsets reference cleaned text.
- `storage.py`: schema version and SQLite lifecycle.
- `pipeline.py`: transactional imports and snapshot aggregation.
- `baseline.py`: pure dictionary extraction, with requirement class still unclear.
- `cli.py`: command boundary, JSON output, safe error events.
- `audit.py`: independent transient source audit; no bulk collection enabled.

SQLite provides transactional operational staging with zero runtime dependencies. It is not the planned analytical warehouse. Parquet/DuckDB exports can be added when real data permissions and volume justify them. No distributed processing is necessary for this slice.

## Import contract

UTF-8 JSON list; at most 10 MB. Required nonempty strings: source, source_id, title, company, description, observed_at. Optional location defaults to unknown; posted_at is optional. Times require explicit offsets and are normalized to UTC. Input must be synthetic, user-owned, or otherwise permitted for this processing. The CLI does not verify rights.

Posting identity is (source, source_id). Observation identity additionally includes observed_at. A rerun with identical content is a no-op; conflicting content at the same observation time rejects the entire batch. Late observations cannot overwrite a newer snapshot. Each observation retains a content hash, normalized description, source metadata and cleaning version. Repeated unchanged observations are retained deliberately in v1; compaction is future work.

## Report contract

Latest observed version per source posting, without automatic cross-source merging, role/location filtering, expiry inference, or human-verified requirement classification. Each skill counts once per posting, even if repeated in the text. Source counts, evidence offsets and limitations are explicit. The user must supply a preselected cohort in this release. Report timestamps indicate observations, not when a market requirement began.

## Frontend/backend plan

The later API layer will call application services rather than SQL from the UI. The frontend will display cohort coverage before skill claims, separate required/preferred/unclear, and handle empty, stale, loading and failed states. No HTML from job sources will be rendered unsanitized. Authentication and saved profiles are deferred until a concrete persistence requirement exists. The local interface is now implemented: product.py handles filtering/coverage, web.py serves fixed static assets and a read API, and static/ contains HTML/CSS/JS. Text nodes prevent rendering job HTML. The server binds only to loopback and applies Host validation, no-store headers, an asset allowlist and a content security policy. It is a development server, not internet-facing infrastructure. Profiles remain in browser memory; explicit exports include selections.

## Verification and limitations

Integration tests cover reruns, late arrivals, transaction rollback, invalid inputs, evidence offsets, and absent databases. These demonstrate software behavior only, not extraction accuracy. Automated CI is configured, not yet executed on GitHub. Fifteen software tests pass locally; browser visual QA timed out and remains unverified. Cross-source dedup, human annotation, ML comparisons, migration tooling beyond schema v1, backup/restore operations, warehouse exports and deployment remain future milestones.

## v0.3 reliability increment

SQLite schema v3 atomically migrates older data and versions source expiry, countries and work mode with the text. Provider collection uses an OS-owned per-database lock, a daily cache guard and bounded sampling metrics. Annotation reads hash the same immutable byte snapshot they parse, and cross-process locks protect compare-and-swap writes. Reports exclude known expired ads and expose unknown expiry without inferring closure. Quality/readiness/liveness are separate endpoints. Warehouse schema v2 includes the new provenance fields. Benchmark artifacts preserve dataset identity and distinguish software demonstrations from human accuracy evidence.

## Product routing (20 October 2026)

The historical implementation and verification notes above describe the initial slice; README and RELEASE_STATUS document the current baseline. `web.py` maps six explicit product paths to one shared HTML shell, with no catch-all for arbitrary paths. `static/navigation.js` owns the page map, validated URL/filter contracts and profile-session decoding. `static/app.js` activates one view at a time, preserves browser history, rejects late responses from superseded navigation, and calls the existing India-scoped report service. Normal anchors retain direct-link and modified-click behavior; no frontend framework or bundler is required for this scope.

The profile is stored in per-tab `sessionStorage`, with an in-memory fallback and no server persistence. Job records, source text, credentials and annotations are not written to that session value. Only role, experience level and optional evidence-skill filters enter route URLs. The annotation workspace remains a separate document and API boundary.
