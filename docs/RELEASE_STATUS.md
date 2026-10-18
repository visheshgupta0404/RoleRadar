# RoleRadar 0.3 — release status

Updated 19 October 2026. Working local India-first MVP; not a validated ML product or publicly deployed production service.

## Implemented and tested locally

- Guided product report, profiles held in browser memory, evidence and readable/JSON export.
- Source connectors and transactional, versioned ingestion; schema v3 preserves structured country restrictions, work mode and source expiry. Atomic migration preserves legacy hashes and observations.
- Known expired ads excluded from public reports; unknown expiry stays unknown. Quality, liveness and readiness endpoints expose coverage and source/employer concentration.
- OS-owned collection and annotation locks, daily provider-cache guard, fetch coverage/timing ledger, atomic draft/history persistence and request IDs/status/timing logs.
- Real Waitress HTTP test accepts a 4,000-character draft note, rejects an oversized body and leaves the synthetic review unreviewed. The local research API cannot bind publicly through the CLI.
- Dictionary/rules/classifier evaluation, provenance/overlap guards and a reproducible extractor benchmark; synthetic benchmarks remain blocked for real-model release review.
- Typed India warehouse, online backup and a successful 87-record restore drill. Optional DuckDB/serve checks are installed locally.
- 63 Python tests, frontend calculation checks, lint/format and a release-check script. Functional release 3970bcc passed hosted Python 3.11–3.14 verification/package jobs and the Docker readiness/India demo smoke; see https://github.com/visheshgupta0404/RoleRadar/actions/runs/39157182158 .

## Data evidence

The existing India sample contains 87 source records: 31 DE and 56 ML/AI, remote-only from Himalayas. The 30 DE development drafts remain unreviewed. A bounded migration refresh retrieved 160 source results over eight requests, kept 86 relevant unique postings after removing 24 query overlaps, and retained their expiry/country metadata. One older record was not reobserved in that bounded sample and retains unknown fields; disappearance is not treated as closure. India warehouse v2: 87 source records and 846 unevaluated candidate mentions; these are pipeline counts, not accuracy.

## Still required

1. Human development labels and independent India holdout; measured baseline/rules/ML comparison and error analysis.
2. More permitted Indian onsite/hybrid and early-career sources; currently no national representativeness claim.
3. Actual user walkthroughs and documented useful decisions.
4. Comparable historical data before trends; no fabricated 90-day chart.
5. Hosting/access choices, TLS, monitoring and restore verification on that host before public production claims. Docker passed hosted CI for the functional release; it is not installed locally.

See COMPLETION.md for acceptance criteria and API.md / OPERATIONS.md for contracts and runbooks.
