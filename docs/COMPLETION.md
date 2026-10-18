# Completion criteria and remaining evidence

Updated 19 October 2026. This is a working India-first local MVP being hardened for a reviewed release. A single completion percentage would conceal important gaps.

| Area | Implemented and verifiable | Remaining acceptance evidence |
|---|---|---|
| Product | Guided role/skills/report flow, evidence and readable export | Real user walkthroughs establishing whether this changes a useful learning decision |
| Data engineering | Versioned, atomic ingestion; bounded source fetches; per-database collection lock; provider cache guard; lineage; SQLite migration; typed warehouse; backup and restore | Broader permitted India onsite/hybrid and early-career coverage, ongoing refresh history and operational monitoring |
| Data reliability | Source expiry retained/enforced, structured country restrictions, quality/readiness endpoints, source/employer concentration and visible uncertainty | The migration refresh enriched 86 of 87 current records; one older, unobserved record still has unknown expiry/country metadata. Missing from a bounded sample does not mean closed |
| ML | Baseline/rules/JSON classifier, annotation workspace, leakage checks, same-dataset benchmark with fingerprint/provenance/timing | Human development labels and independent India holdout; error analysis and measured improvement over baselines. Synthetic scores cannot satisfy this |
| Backend/operations | Host/origin/token protection, real HTTP body-limit check, process locks, request IDs/timing, local launcher, Docker recipe and CI smoke job | Hosted CI/container passed for code release 3970bcc. Actual hosting, TLS/access decisions, monitoring and a restore drill on the chosen host remain |
| Engineering delivery | Tests, frontend checks, lint/format, package build, runbooks and direct-main pushes | Passing checks for each release; current results are in VERIFICATION.md and GitHub Actions |

## Release sequence

1. Finish and verify software-hardening changes; publish a reproducible check command and current CI evidence. Do not call this a validated ML product.
2. Label the existing 30 India DE development drafts. First five are a timing/guideline pilot, then refine the guidance before completing the remainder. Never relabel assistant suggestions as human gold.
3. Acquire a separate, permitted India holdout after freezing taxonomy/guidelines; minimum 30 reviewed postings is only a review floor. Verify duplicate families and source/time separation. Do not use an already-tuned development sample as test evidence.
4. Run `jsi benchmark` on the held-out labels for baseline, rules and the development-trained classifier. Inspect skill/span/requirement errors and class/source coverage. Keep the simpler approach if the learned model does not add measured value.
5. Pilot the product with actual consenting users. Record useful decisions, confusion and failures rather than claiming adoption or time savings without measurement.
6. Choose a hosting environment and exposure policy, deploy the read-only product with TLS and monitoring, and verify backup/restore there. Keep the annotation tool local. No credentials or paid services are provisioned by assumption.

The software steps can be automated. Human judgment, source access/permissions, user outcomes and independent historical observations cannot be manufactured by adding more code. India remains the launch market; overseas expansion is deferred.
