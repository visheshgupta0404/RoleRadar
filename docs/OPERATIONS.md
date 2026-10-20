# Operations and deployment

## Local setup and serving

Run commands from the project root. Install `.[serve,analytics,dev]` in `.venv`. Run `scripts/start.ps1` for the collected data with local annotations, or `scripts/start.ps1 -Demo` for fictional examples. Both use Waitress. Core CLI commands still work without optional extras; warehouse export requires DuckDB. Full release checks also need Node.js.

The default bind is loopback. The app has no accounts or authentication. The annotation workspace is a local research tool with a per-process request token, same-origin checks, immutable text and optimistic revision checks. **Do not expose the annotation API to the internet.** Profiles stay in the current browser tab's session storage, not on the server. Public hosting needs TLS, explicit allowed hosts, access design and a reviewed data-publication policy; a WSGI server alone does not establish production readiness.

## Data refresh and failure recovery

`scripts/refresh.ps1` runs one bounded collection per enabled source, then prints health. No scheduled task has been installed. The script can be invoked by an external scheduler after choosing a suitable cadence; the collector serializes runs with an OS-owned lock and skips successful Himalayas collections from the last 24 hours. Respect source limits.

Failed pagination does not commit its batch. Earlier successful source runs remain available. Fetch runs record status and error type. A killed process can leave `running`; health reports unfinished runs. Inspect it before retrying. Idempotent posting identity prevents additional current records; new collection timestamps intentionally retain new observations. Missing source records are never silently expired.

`jsi --database data/roleradar-india.sqlite health` reports freshness and last fetch. A failed latest run does not invalidate earlier data but needs attention. Staleness threshold is 48 hours for this release; it is a visible heuristic, not a contractual SLA.

## Backup and restore

```powershell
.venv\Scripts\jsi --database data/roleradar-india.sqlite backup data/backups/manual-001.sqlite
```

Backup uses SQLite's online backup API, closes connections and verifies integrity. It refuses existing destinations. To restore, stop the app and collector, preserve the current database under a new name, then copy the chosen backup to a new database path. Launch against that path and verify health/counts before replacing anything. Annotation file revisions live beside the file in `.annotation-history`; restore a revision to a new filename and verify before use. No automatic purge is configured.

## Analytical export

For a repeatable local migration/restore/export drill, stop collectors and run against a new ignored output directory:

```powershell
.venv\Scripts\python scripts/verify_snapshot.py --database data/roleradar-india.sqlite --output work/restore-drill-001
```

This preserves a pre-migration backup, checks posting/version/fetch history, creates and restores an online backup to a separate path, compares reports, and verifies both Parquet counts and all exported mention spans. It never replaces the canonical database, fetches jobs or creates labels. It may migrate the canonical schema after preserving its backup. A failed/incomplete output is not a successful drill; inspect errors and retry with a new output directory. The 20 October drill verified all 186 source records and 2,452 rule mentions, with schema v4 and unchanged history. This is local recovery evidence, not a drill on a future hosting platform.

```powershell
.venv\Scripts\jsi --database data/roleradar-india.sqlite warehouse data/warehouse/manual-001
```

Creates a new directory containing typed `postings.parquet`, `skill_mentions.parquet`, `analytics.duckdb` and a manifest. SQL view `skill_frequency_by_source` counts distinct source-posting keys. Export is latest-source-record scope, not exact-text consolidated groups. Requirement labels are rule estimates. The output refuses overwrite; a failed export may leave a partial directory that must not be treated as successful without its manifest and checks.

## Training and evaluation

1. Human reviewer completes the development pilot; keep held-out data untouched.
2. Freeze taxonomy/guidelines and acquire an independent held-out cohort. Keep job families in one split.
3. Score baseline and rules; inspect missed/extra skills, span errors and requirement metrics.
4. Train a JSON context classifier explicitly:

```powershell
.venv\Scripts\jsi train data/annotations/india-development-pilot.json --output models/context-001.json
.venv\Scripts\jsi evaluate data/annotations/combined-reviewed.json --extractor ml --model models/context-001.json
```

Training requires reviewed development labels and at least two examples in each of at least two classes. The model learns context around dictionary mentions; it is not open-ended NER. Synthetic override exists only for software testing, and artifacts retain provenance. Probabilities are uncalibrated; low confidence abstains. Held-out text/cluster overlap with training is rejected. Reviewers must still identify near duplicates; hashes cannot discover all leakage. Model loading uses JSON, never pickle.

No trained classifier is currently used by the dashboard. Enabling a model in the user-facing report should follow human evaluation and a documented choice over baselines, not just successful training.

## Container recipe

Docker is not installed on the current machine. The hosted CI container job builds the image and verifies synthetic India demo health/report responses; check the current Actions result before claiming success.

```powershell
docker build -t roleradar:0.3 .
docker run --rm -p 127.0.0.1:8765:8765 -v "${PWD}/data:/data" -e ROLERADAR_DATABASE=/data/roleradar-india.sqlite roleradar:0.3
```

The image runs as a non-root user with a health check. Data must already exist in the mounted directory. Set `ROLERADAR_ALLOWED_HOSTS` to a comma-separated host allowlist for a reviewed deployment. Do not bind a public port or enable the local annotation file without a suitable security/access design.

## Observability and privacy

Himalayas needs no key; optional JOA collection needs the user's `JOA_API_KEY`. Keep it only in the environment or ignored local `.env`; serving reports needs no source key. Errors are logged as event/error types without source payloads. Health exposes counts and freshness, not filesystem paths or secrets. Raw data, annotation history, models and `.env` files are excluded from Git/Docker context. Exported reports can contain full source descriptions; respect source terms before distributing them. Keep backups local unless a destination is explicitly authorized.

## No-terminal local launch

Double-click `Open RoleRadar.cmd` at the project root. It uses the installed virtual environment and `jsi.launcher` to reuse or start the loopback India service, then opens the browser. Closing the launcher does not stop the server. Logs: `work/logs/launcher.log`. No scheduled task is installed. A foreign or occupied service on port 8765 is reported instead of overwritten.

## Reliability checks in v0.3

- `/api/live` is process liveness; `/api/health` is database readiness. Empty or unreadable usable data returns 503. Age and failed/unfinished fetches remain separate signals; they do not erase prior evidence.
- `jsi quality` and `/api/quality` report India coverage, known/unknown expiry, original links, source/employer concentration and warnings. They are not a calibrated quality score.
- Source expiry is versioned and enforced at report time. Unknown dates are not backfilled by guessing. Feed disappearance still never proves closure.
- `jsi collect` honors the provider daily cache. `--force-refresh` exists for an explicitly permitted exception, not routine polling.
- Collection locks are keyed to the database; annotation locks are keyed to the annotation file. OS ownership is released after a crash. The lock file intentionally remains; do not delete it while a writer runs.
- WSGI logs correlate `X-Request-ID`, method, status, duration and byte count without document text or profile values. Review logs and fetch-run error types when an operation fails.
- Report rule evidence uses a process-local 256-entry immutable cache keyed by cleaned text, language hint and extractor/taxonomy version. Changing content/version invalidates reuse; restarting clears it. Only selected cohorts are extracted. Source rows, filters, counts and expiry decisions are recomputed per request. ML evaluation does not use this serving cache. This improves repeated local navigation, not proof of concurrent-user capacity or an SLA.
- `python scripts/verify.py` produces reproducible software evidence. Human labels, source permissions and real user decisions remain separate release gates.
