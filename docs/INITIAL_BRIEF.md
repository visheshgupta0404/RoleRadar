# Job Skill Intelligence Pipeline — project brief
Decision: finalized by user, 16 October 2026. Do not restart idea shopping.
Goal: demonstrate data engineering and ML engineering through evidence-backed job-skill intelligence.
User: third-year student aiming for DE and AI/ML engineering jobs. Wants candid mentorship and useful output, not a generic job board. APIs are optional in principle; primary feeds selected below.

## Verified source audit
- Adzuna official search docs explicitly say only a description snippet is returned: https://developer.adzuna.com/docs/search
- Official default quotas: 25/minute, 250/day, 1000/week, 2500/month: https://developer.adzuna.com/docs/terms_of_service
- Quotas alone do not establish statistical inadequacy; pagination, relevance, coverage and sampling matter.
- Live RemoteOK https://remoteok.com/api: 99 job records after excluding metadata, all nonempty descriptions, raw HTML lengths 551–17745; 41 over 5000. One read only.
- Live Arbeitnow https://www.arbeitnow.com/api/job-board-api: 300 returned, first 100 audited, all nonempty descriptions, raw HTML lengths 685–15339; 54 over 5000. Pagination next link present. Claimed 5000-character cap contradicted by sample.
- Length and nonempty status do NOT establish completeness; compare a manual sample to publisher pages.
- RemoteOK feed metadata requires source attribution and follow links; no logo without permission. Arbeitnow terms require link back. Review storage/extraction/model-use terms before durable corpus collection or publication; public access is not a blanket license.
- The Muse has an official API; paid Apify is not inherently required. https://www.themuse.com/developers/api/v2 Registration required beyond testing. Not MVP.
- USAJobs and academic Adzuna access not validated. Not MVP.

## Product scope
Start with English-language data engineer postings; separately label adjacent ML engineer roles if volume permits. Do not infer target country from user's timezone. Initial coverage is observed RemoteOK and Arbeitnow postings, not India/global market representation. Remote is work arrangement, not worldwide eligibility.
Report source counts, unique posting clusters, role/location/seniority filters, dates and supporting snippets. Required/preferred/mentioned/unclear skill classification, not binary keyword presence. Personal missing skills require user-entered profile; no automatic proficiency claims.
Snapshot reporting first. 90-day trends only after 90-day authorized history exists. first_seen != posted_at. Missing from feed != expired; use not_seen and explicit closed status if supported.

## Data model
sources, fetch_runs, raw_snapshots (if permitted), source_postings, posting_versions, canonical_job_clusters, skill_taxonomy, skill_mentions with offsets/evidence and requirement class, annotation records, extraction_runs, user_skill_profiles.
Idempotent source ID upsert, content hashes, version preservation, raw posted_at + fetched_at, HTML cleaning/versioning, timezone normalization, pagination, bounded retries/backoff, provenance, freshness/coverage checks, failed-fetch recovery.
Deterministic duplicate matches first; fuzzy title/company/location plus embeddings as candidate generation, verify before merging. Distinguish revisions, reposts and multiple genuine openings.

## Evaluation
30-posting pilot hand-labeled by human, timed. Assistant-generated labels are NOT human gold. Target 100–300 stratified postings based on pilot; ten-hour rule adjusts scope, does not kill project.
Guidelines cover required/preferred/mentioned/unclear, aliases, negation, evidence spans and ambiguity. Review subset independently if possible, otherwise second-pass adjudication.
Dictionary boundary-aware regex baseline. Compare with structured LLM or NER extraction, then hybrid if justified. Separate extraction development and held-out evaluation; split duplicate clusters and time to avoid leakage.
Skill precision/recall/micro+macro F1, per-skill and requirement-class errors; latency and cost.
Dedup precision AND recall or pair F1, hard negative/positive pairs, cluster overmerge checks. Exact title/company match baseline separate from extraction. Low source overlap does not justify invented duplicates; label augmentation separately.
No guaranteed model win. If baseline wins, keep baseline and explain.
Trend counts deduplicated within cohort; show denominator, source mix, employer concentration; no whole-market or causal salary claims.

## Architecture and milestones
Python connectors + Parquet/DuckDB locally; SQL/dbt models where useful; one orchestrator only when scheduling needed. FastAPI and simple UI later. No Kafka/Spark for cosmetic scale.
1 feasibility audit: completeness + relevance + eligible geography + overlap + terms + dates.
2 baseline and 30 human labels.
3 reliable ingestion/warehouse and failure recovery.
4 extraction/dedup evaluation.
5 evidence-backed report and optional user profile.
6 deploy scheduled collection and monitor; pilot with user and 2–3 peers if reachable.
Do not collect credentials in plaintext or send messages to others.
Do not switch to electricity forecasting because a source fails; replace source or narrow coverage first.

## Current action
Create project workspace in dedicated new chat; inspect instructions, initialize docs and connector feasibility scripts. Do not claim sidebar project creation unless actually supported. Parent can create projectless dedicated thread, but cannot create/register new Codex project using available tools. User must add resulting folder through app if needed.
