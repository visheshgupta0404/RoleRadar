# Project working rules

## User requirement

Product name: RoleRadar. Subtitle: Job Skill Intelligence Pipeline.

Treat RoleRadar as an industry-style engineering project. Maintain a proper, understandable structure throughout development. Build real operational discipline; do not claim production readiness or add technologies merely for appearance.

## Engineering standards

- Keep ingestion/connectors, validation, normalization, storage, extraction, deduplication, analytics, and serving separated behind explicit interfaces. Introduce modules as their features are implemented; avoid empty scaffolding.
- Use consistent naming, typed interfaces where useful, small focused modules, and documented data contracts. Preserve source provenance, timestamps, posting versions, and extractor/taxonomy versions.
- Keep source code, SQL/models, tests, configuration, documentation, and generated artifacts distinct. Document entry points and commands. Do not reorganize unrelated code without a reason.
- Make setup reproducible with declared dependencies and supported Python version. Use environment-based configuration, an example environment file when needed, and no committed credentials or private data.
- Make ingestion idempotent, with bounded retries, rate-limit handling, pagination, partial-failure reporting, and safe recovery. Failed fetches must not mark jobs expired.
- Add meaningful tests for transformations, data contracts, deduplication, integration boundaries, and recovery. Keep software correctness tests separate from human-labeled ML evaluation.
- Use structured logs and actionable errors; never log secrets or unnecessary personal information. Add CI checks and deployment/runbook documentation as implementation matures.
- Version evaluation datasets and protocols appropriately; prevent duplicate leakage; record model/prompt versions, metrics, latency, and cost. Do not fabricate human labels, historical coverage, adoption, or accuracy.
- Keep README and milestone status accurate. Record significant architectural choices and tradeoffs. Clearly distinguish planned, implemented, tested, and deployed features.
- Respect source-use permissions and required attribution. Describe coverage and sampling limitations in reports.
- Prefer the simplest architecture that meets measured needs. Scheduling, containers, cloud services, distributed processing, and monitoring should follow actual requirements.

## Project location and continuity

Canonical project directory: `C:\Projects\RoleRadar`.
Read README.md and docs/PROJECT.md before substantial changes. Continue the finalized job-skill intelligence project; do not restart idea selection.

## India launch market

User selected India only. Serve `data/roleradar-india.sqlite`; default refresh is Himalayas with explicit India restrictions, never archived overseas data. Public reports must enforce market scope server-side. Expansion outside India is deferred. Preserve remote-only/seniority sampling limitations and never infer eligibility from citizenship, employer country, timezone, or unspecified remote labels.

## Git delivery preference

User explicitly requests working directly on `main`. Do not create another branch unless the user changes this preference. After completing a coherent change, run appropriate checks, commit the relevant source/documentation changes, and push `main` to `origin` (`https://github.com/visheshgupta0404/RoleRadar.git`). This is standing authorization for normal commits and pushes for this project. Keep credentials, local job data, annotations, model artifacts, virtual environments and generated work out of Git. Do not force-push or overwrite remote history; resolve upstream changes safely and report any push failure honestly.
