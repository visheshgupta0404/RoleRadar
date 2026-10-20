# RoleRadar 0.3 — release status

Updated 20 October 2026. Working local India-first MVP; not a validated ML product or publicly deployed production service.

## Implemented and tested locally

- Separate product routes, categorized/searchable skill selection, tab-session profiles, readable evidence, personal flowchart, HTML/TXT and CSV exports; JSON behind Advanced.
- Source connectors and transactional, versioned ingestion; schema v3 preserves structured country restrictions, work mode and source expiry. Atomic migration preserves legacy hashes and observations.
- Known expired ads excluded from public reports; unknown expiry stays unknown. Quality, liveness and readiness endpoints expose coverage and source/employer concentration.
- OS-owned collection and annotation locks, daily provider-cache guard, fetch coverage/timing ledger, atomic draft/history persistence and request IDs/status/timing logs.
- Real Waitress HTTP test accepts a 4,000-character draft note, rejects an oversized body and leaves the synthetic review unreviewed. The local research API cannot bind publicly through the CLI.
- Dictionary/rules/classifier evaluation, provenance/overlap guards and a reproducible extractor benchmark; synthetic benchmarks remain blocked for real-model release review. Draft readiness checks and first-five human progress are available in the local annotation workspace.
- Typed India warehouse, online backup and a successful 87-record restore drill. Optional DuckDB/serve checks are installed locally.
- 85 current Python tests, frontend calculation checks, lint/format and a release-check script. Earlier functional release 2ff517e passed hosted Python 3.11–3.14 verification/package jobs and Docker readiness/India demo smoke; see https://github.com/visheshgupta0404/RoleRadar/actions/runs/39391945215 . Current source-preparation release CI is checked after push.

## Data evidence

Before the second-source pilot, the 20 October expansion served 142 India ads: 74 DE and 68 ML/AI across 100 employers, remote-only from Himalayas. All have explicit India evidence, links and expiry metadata. Only one DE title and zero ML titles explicitly indicate junior/entry level; this is a sampling limitation, not a national hiring conclusion. The 30 DE development drafts remain unreviewed and extraction accuracy is unknown. The last backup/restore drill and warehouse export used the earlier 87-record snapshot, not all 142 current records.

A further five-source documentation/metadata screen added no connector or job descriptions: rights/access or explicit India coverage were unresolved. See `audit/india-source-screen-2026-10-20.json`. Draft readiness validation found no current structural/leakage issues, but cannot establish human truth or independent sampling.

The later Job Opportunities API screen established retained-use terms and a free-key path. The budgeted connector is implemented and tested with backup and linked credit. Its live 100-record pilot added 44 ads, taking the current sample to 186 (102 DE, 84 ML), across two sources and 134 employer names. Published work modes: 143 remote, 4 hybrid, 3 onsite; 36 unknown. Source expiry is unknown for 41 ads. Human labels and measured accuracy remain pending. See JOA_SETUP.md and audit/india-additional-data-2026-10-20.json; earlier counts above describe historical checkpoints.

## Still required

1. Human development labels and independent India holdout; measured baseline/rules/ML comparison and error analysis.
2. More permitted Indian onsite/hybrid and early-career sources; currently no national representativeness claim.
3. Actual user walkthroughs and documented useful decisions.
4. Comparable historical data before trends; no fabricated 90-day chart.
5. Hosting/access choices, TLS, monitoring and restore verification on that host before public production claims. Docker passed hosted CI for the functional release; it is not installed locally.

See COMPLETION.md for acceptance criteria and API.md / OPERATIONS.md for contracts and runbooks.
