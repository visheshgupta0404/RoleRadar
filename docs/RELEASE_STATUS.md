# RoleRadar 0.2 — release status

Updated 18 October 2026. This is a working local early product, not a completed production service.

## Implemented

India source adapter (Himalayas), with legacy JobTech/Remote OK adapters; bounded retries/pagination; source-run ledger; canonical contracts; SQLite schema migration; observation/version history; safe imports; exact-text consolidation; review-only TF-IDF candidates; baseline and expanded extraction with conservative English rules; cohort filters; co-occurrence; profile comparison; export; human annotation workspace; baseline/rules/ML and duplicate-pair scoring; JSON context-model training; typed DuckDB/Parquet snapshot; backup/health; Waitress serving; packaging and CI definition.

## Measured locally

- Served India snapshot: 87 Himalayas source records / exact-text groups: 31 DE, 56 ML/AI. One source and one collection day; remote-only coverage. Prior overseas snapshot is archived.
- 30 India-scoped DE groups prepared as unreviewed annotation drafts. No human gold labels.
- Prior analytical export covers the archived overseas snapshot; India warehouse export must be regenerated separately. These are pipeline outputs, not accuracy measurements.
- Backup round-trip and Parquet row/type checks are covered by tests.
- Browser: logo/layout, live data rendering, entry-level filtering, profile comparison, evidence selection, empty results and annotation workspace checked. Emoji-adjacent highlighting corrected to use Unicode code points.
- Python test count and final packaging/browser findings are recorded in `VERIFICATION.md` after final checks.

## Requires external evidence or decisions

1. **Human annotation:** reviewer must label the prepared pilot, then a separate held-out set. Software/assistant-generated labels cannot replace this evidence.
2. **User validation:** actual users must try the learning-priority workflow before claiming time savings or product-market demand.
3. **Historical coverage:** comparable observation history is needed before trend claims. No invented 90-day chart.
4. **Public deployment:** hosting/account/access choices and public-data policy are not configured. Docker is unavailable locally, so container execution is unverified.

## Release boundary

The operational local product can be used now, with coverage and rule uncertainty displayed. The final ML selection and production-readiness claim are intentionally incomplete until their prerequisites exist. The next human task is concrete: review the prepared examples at `/annotate`, starting with the first five and recording your time.
