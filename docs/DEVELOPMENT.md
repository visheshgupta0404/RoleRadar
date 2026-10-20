# Development runbook

From `C:\Projects\RoleRadar`, Python 3.11+:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e .
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\jsi --database data/demo.sqlite import examples/postings.synthetic.json
.venv\Scripts\jsi --database data/demo.sqlite report
```

Runtime dependencies are standard-library only; editable packaging uses setuptools. Installation requires access to the configured package index if the build tool is not cached. No API keys are needed for the synthetic demo. Source-only execution via `python -m src.jsi.cli` also works without installation.

## First-slice acceptance checks

- Import the synthetic fixture: two observations inserted on a fresh database.
- Repeat import: zero observations inserted, unchanged posting count.
- Report: two source postings; SQL mentioned in both; all requirement labels unclear.
- Test suite: validation, transaction rollback, late arrival/version history, subsecond timezone ordering, evidence alignment, and source audit/basic extraction behavior.
- Logs/errors go to stderr as JSON events; successful command output is JSON on stdout. Nonzero command exit means failure. Do not interpret synthetic results as human evaluation.

JSON imports are atomic, not partial. Fix invalid input and rerun. Conflicting content for an identical source/ID/observation time is rejected: correct the observation time rather than silently overwrite history. This release has no automated expiry, scheduler, live ingestion connector, production web server or cross-source merging. A loopback development web interface is available via `python -m src.jsi.web --demo`.

## Repository discipline

Use feature branches and reviewable changes. No secrets, generated databases, raw job corpora, virtual environments, or Python caches in Git. Source-use restrictions still apply even when a file is ignored. Add meaningful regression coverage for bugs and keep README status synchronized.

GitHub Actions is configured to install the package, run unit/integration tests and execute a synthetic CLI smoke test on Python 3.11–3.14. Only Python 3.14 was verified locally; no remote run is claimed.

## Delivery order

1. Source relevance/completeness and usage review; choose an eligible cohort.
2. Human pilot and baseline metrics.
3. Source adapters, pipeline persistence, richer normalization and quality checks.
4. Evaluated deduplication and requirement extraction.
5. API contracts and frontend built around coverage and evidence.
6. Scheduling, deployment and operational observation.

SQLite is deliberately operational staging for the first slice. Warehouse exports and migration tooling must be introduced with their own acceptance checks. Do not treat this local foundation as production-ready.


## Annotation and scoring commands

See ANNOTATION_GUIDE.md. `prepare-annotations` creates non-overwriting drafts from permitted local data; `review-readiness INPUT` checks drafts, progress and known cross-split leakage without modifying or scoring labels. It reports blockers in JSON; exit code 0 means the readiness check ran, not that the dataset is ready for evaluation. `evaluate` rejects unreviewed labels and reports provenance, errors and split-specific metrics. Synthetic example scoring is included in CI. The local India pilot has 30 unreviewed DE drafts; a human must perform the first five reviews before refining the guidance and finishing development annotation.
