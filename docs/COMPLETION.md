# Completion criteria and remaining evidence

Updated 20 October 2026. This is a working India-first local MVP being hardened for a reviewed release. A single completion percentage would conceal important gaps.

24 October update: the user expanded scope to 13 technical careers. Shared role queries/title rules, grouped UI choices, role-specific skill heuristics, API/session/export behavior and a lightweight coverage catalog are implemented and tested. Current snapshot: 443 stored records, 441 unexpired/unknown-expiry India source ads, 4,897 unvalidated candidate mentions in the current warehouse. These replace older data counts below. Human evaluation must cover each added role; a DE-only pilot cannot validate the platform. Broader role support is not evidence of scale, adoption or national coverage. See ROLE_EXPANSION.md.

| Area | Implemented and verifiable | Remaining acceptance evidence |
|---|---|---|
| Product | Separate routes, categorized skills, source/work-arrangement evidence filters, readable evidence, personal flowchart, HTML/TXT and filtered CSV exports | Real user walkthroughs establishing whether this changes a useful learning decision |
| Data engineering | Versioned, atomic ingestion; bounded source fetches; transactional JOA resume checkpoints; per-database collection lock; provider cache guard; lineage; schema v4; current 186-record warehouse/restore drill | Broader permitted India onsite/hybrid and early-career coverage, ongoing refresh history and operational monitoring |
| Data reliability | 186 current ads with explicit India metadata, 145 with source expiry, quality/readiness endpoints, source/employer concentration and visible uncertainty | Two sources; 143 remote, 4 hybrid, 3 onsite and 36 unknown work modes; 41 unknown expiry dates. No representative national sample or long historical coverage. Missing from a bounded sample does not mean closed |
| ML | Baseline/rules/JSON classifier, first-five annotation progress, draft readiness and known split-leakage checks, benchmark with fingerprint/provenance/timing | All 30 development drafts remain unreviewed. Human labels and independent India holdout; error analysis and measured improvement over baselines. Synthetic scores cannot satisfy this |
| Backend/operations | Host/origin/token protection, real HTTP body-limit check, process locks, request IDs/timing, local launcher, Docker recipe and CI smoke job | Functional release 2ff517e passed hosted CI/container. Actual hosting, TLS/access decisions, monitoring and a restore drill on the chosen host remain |
| Engineering delivery | Tests, frontend checks, lint/format, package build, runbooks and direct-main pushes | Passing checks for each release; current results are in VERIFICATION.md and GitHub Actions |

## Release sequence

1. Finish and verify software-hardening changes; publish a reproducible check command and current CI evidence. Do not call this a validated ML product.
2. Label the existing 30 India DE development drafts. First five are a timing/guideline pilot, then refine the guidance before completing the remainder. Never relabel assistant suggestions as human gold.
3. Acquire a separate, permitted India holdout after freezing taxonomy/guidelines; minimum 30 reviewed postings is only a review floor. Verify duplicate families and source/time separation. Do not use an already-tuned development sample as test evidence.
4. Run `jsi benchmark` on the held-out labels for baseline, rules and the development-trained classifier. Inspect skill/span/requirement errors and class/source coverage. Keep the simpler approach if the learned model does not add measured value.
5. Pilot the product with actual consenting users. Record useful decisions, confusion and failures rather than claiming adoption or time savings without measurement.
6. Choose a hosting environment and exposure policy, deploy the read-only product with TLS and monitoring, and verify backup/restore there. Keep the annotation tool local. No credentials or paid services are provisioned by assumption.

The software steps can be automated. Human judgment, source access/permissions, user outcomes and independent historical observations cannot be manufactured by adding more code. India remains the launch market; overseas expansion is deferred.

Human review is deferred at the user's request while technical work proceeds. This does not relax the independent-evaluation gate. The remaining public-hosting setup depends on selecting a destination and exposure policy; no hosting account, paid service, public annotation access or automatic recurring collection is provisioned by assumption. A source key is already configured locally for the bounded JOA connector.
