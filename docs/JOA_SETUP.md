# Add permitted India data with your own free key

Status: connector tested and first live pilot completed on 20 October 2026: 100 returned rows, 44 retained (28 DE, 16 ML), 20 outside-role and 36 without published India evidence rejected. The database now has 186 served ads from two sources. This is an initial contract/scope check, not independent completeness or ML evaluation.

1. Visit https://jobopportunitiesapi.org and create an account/free **Explore** key. The published free plan is 1,000 returned job/company records per month with no card; re-reading a row counts again. Confirm the live allowance in your account. Do not choose a paid subscription for this pilot.
2. Open the local, ignored `C:\Projects\RoleRadar\.env` file and fill in `JOA_API_KEY=`. Save it. Keep the key out of chat, commits, screenshots and command arguments. `.env.example` contains only the template. An existing `JOA_API_KEY` environment variable takes precedence.
3. Run from the project directory:

```powershell
.\scripts\collect-joa.ps1 -Records 100
```

The first run receives at most 100 records, not necessarily 100 eligible or unique jobs. It requests explicit India country and source descriptions, searches the supported tech-role catalog, and rechecks country/provenance/status/role locally. Inferred/unknown country and closed jobs are excluded. Unstated/inferred work mode stays unknown; date-only posting times stay null rather than accepting a manufactured timestamp. Provider ID plus listing UUID is retained as the source identity, and original employer links are preserved. Source text stays in the ignored local database.

An existing database is backed up to `data/backups/` before collection. Pagination is capped at 20 pages, 25 rows per request and 1–500 returned records per run; pages are spaced at least 2.1 seconds apart. The default is 100 records. Repeated or invalid cursors, schema changes and failed pages abort the batch before posting writes. Bounded HTTP retries respect rate-limit waits; long waits and auth/quota failures defer the run. Authenticated redirects are refused. Repeated imports preserve identities and versions, and missing rows never mark jobs closed. No recurring task is installed and the default Himalayas refresh is unchanged.

The command reports returned rows, accepted unique rows, rejections, page count and whether more pages are available. The provider's account usage is authoritative for billing/allowance, including retries and rereads. Stop after the first pilot to inspect completeness, India/role relevance, duplicate families and source concentration before using more allowance. Do not create multiple free keys to evade a plan limit.

By default a run starts at the newest matching page. For backfill after a successful checkpointed run, use:

```powershell
.\scripts\collect-joa.ps1 -Records 100 -Resume
```

Schema v4 stores the opaque cursor privately with a hash of the query/scope policy. The 24 October expansion to 13 roles changes this hash: old DE/ML-only checkpoints are refused and require a deliberate fresh bounded run. The expanded query has synthetic/contract checks but has not been executed with the user key; this expansion used Himalayas only. Posting writes, success status and cursor advancement commit together; failed batches leave the previous checkpoint intact. Resume refuses a missing/mismatched checkpoint and stops without network access when exhausted. Expired/rejected provider cursors require inspecting the failure and deliberately starting a fresh bounded run without `-Resume`. No cursor is exposed in reports or logs. Resume does not guarantee a frozen source snapshot or eliminate provider-side rereads. A fresh run deliberately replaces the checkpoint and may reread recent ads. The earlier 100-record pilot predates checkpoint support; its cursor cannot be reconstructed, so its next run must start fresh. No additional allowance was spent verifying this change; transaction/recovery paths use synthetic responses.

The first live run used 100 of 1,000 free monthly records. The API rejected `require_fields=country` despite its broader documentation; the working request requires the published description and applies the country-provenance rule locally. That initial validation failure committed no job rows.

Public display requires visible linked **Data: Job Opportunities API** credit; the site and exports include it. Act on source takedown requests. Source-provided expiry is retained where available; unknown expiry or a previous live response does not prove a job remains open. Refresh/status verification and operational costs must be measured before a hosted launch. The existing 30-record human annotation pilot is not replaced, labeled or used as independent holdout automatically.

Official evidence: [terms](https://jobopportunitiesapi.org/terms), [plans](https://jobopportunitiesapi.org/docs/account/plans), [API contract](https://jobopportunitiesapi.org/openapi.json). Their public country statistics reported 66,376 India listings with 58,843 descriptions across 3,536 employers at this check; those are all-role provider totals, not RoleRadar rows or measured DE/ML coverage.
