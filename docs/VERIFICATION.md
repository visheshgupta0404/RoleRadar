# Verification — 18 October 2026

## Tech-role expansion — 24 October 2026

- 101 Python tests and frontend/lint/format/syntax/synthetic benchmark checks pass. Added regression coverage for all 13 roles, unrelated/industrial/security-guard title exclusions, new-role India restrictions, API/catalog parity, exact new skill spans, React versus React Native, role-specific ordering and role names in links, session storage, flowcharts and exports. The original eight-skill baseline is unchanged; candidate rules are now version 0.5.
- A backed-up, 25-request Himalayas collection returned 500 appearances, retained 316 source IDs after scope checks, consolidated 66 query repeats and added 257 new IDs. Current store: 443 records; 441 unexpired/unknown-expiry India source ads. Source totals before expiry: 399 Himalayas, 44 JOA. Role counts overlap and are not national demand estimates. No JOA allowance was used.
- A separate restore/Parquet/DuckDB drill verified all 443 records, unchanged history, equal restored report and 4,897 exact rule-evidence spans. Aggregate results are in audit/role-expansion-2026-10-24.json; job descriptions and database files remain ignored.
- Browser: grouped selector exposes 13 choices and selected-role coverage; frontend report contains 25 ads. With JavaScript selected only for verification, suggestions were HTML, CSS and TypeScript, and the HTML branch opened 16 matching ads. The downloaded HTML report retains Frontend development, sample size and correct role foundations. Original zero-skill/data target restored. Desktop 1365/1350 and mobile 390/375 viewport/content widths show no horizontal overflow; viewport override reset. Local screenshot is ignored under work/role-expansion-20261024/.
- Human pilot remains 30 unreviewed, zero human labels, fingerprint 3968ae7624313ea00673c805bd63aba7441e640800d938922a30621f440e8531. No model activation, new accuracy claims, hosting or recurring collection. Hosted CI is checked against the pushed expansion commit.

## Technical hardening — 20 October 2026

- 94 Python tests, frontend calculations, lint/format, JavaScript syntax and the synthetic benchmark pass with zero skips. New tests cover private resume cursors, exhausted/no-checkpoint behavior, policy mismatch, posting/checkpoint rollback, explicit transaction ownership, full/product response equivalence, work-mode/source filtering before counts, excluded-cohort extraction avoidance and immutable content/version serving-cache reuse. No real API quota was used for these tests.
- The local schema v4 migration preserved posting/version/fetch history. A new backup was restored to a separate path and produced the same report for all 186 records (142 Himalayas, 44 JOA). DuckDB and both Parquet exports agree: 186 postings, 2,452 rule mentions; every mention's offsets match the canonical text. `scripts/verify_snapshot.py` reproduces this drill; CI also runs it on synthetic data.
- Same-dataset all-role response sizes: full 3,020,518 bytes; product 1,619,881 bytes (about 46% smaller). Text, evidence, versions, counts and attribution remain; duplicate mention arrays/contexts are omitted only from the product view. Advanced JSON retains full data.
- Browser checks: 102 DE ads unfiltered, 28 for JOA, two for JOA/hybrid, zero for Himalayas/hybrid. Filtered URL survives refresh and back; navigating to My report restores all 102 DE ads. Downloaded CSV has two hybrid rows, source/work filter columns and linked required credit. Clear filters restores the full cohort. Desktop 1365/1350 and mobile 390/375 viewport/content widths show no horizontal overflow; temporary overrides reset. Screenshot: ignored `work/technical-release/job-filters.jpg`.
- An initial narrow-filter request timed out while all 186 descriptions were extracted. Extraction now runs only on the requested cohort, and a bounded immutable serving cache avoids repeating rule work. Source state and expiry are still checked per request. Local timing is diagnostic, not a throughput/SLA claim; evaluation bypasses the serving cache.
- Human review is deferred: the semantic dataset fingerprint remains `3968ae7624313ea00673c805bd63aba7441e640800d938922a30621f440e8531`, 30 drafts and zero human labels. No model activated. `.env` remains ignored and is now explicitly excluded from Docker context. Public hosting and independently measured real-data accuracy remain pending.
- Hosted CI is checked against the pushed technical commit; historical CI references below apply only to their stated releases.

## Additional India source readiness — 20 October 2026

- 85 Python tests and the frontend/lint/format/syntax/synthetic benchmark checks pass. JOA synthetic response tests cover explicit published India versus inferred/foreign geography, unknown work mode, date-only handling, bounded records and pages, opaque/repeated cursors, backup/idempotency, failed-page rollback, schema/URL errors, no-key/no-write behavior and credential redirect refusal. Synthetic declarations are not real imported jobs or ML accuracy evidence. PowerShell collection script parses successfully.
- Linked provider credit is checked in HTML and CSV exports. Report coverage now records actual work-mode counts; source text/status/data are not guessed to manufacture onsite coverage. Live collection now serves 102 DE + 84 ML: 142 Himalayas plus 44 JOA source records.
- Same-day Himalayas refresh returned cached/no network. JobTech's official India concept query returned zero live hits. JOA country statistics/terms/spec were checked first, then the keyed pilot returned 100 rows over four pages and imported 44 after strict local checks. The live API rejected requiring country through require_fields (422); the corrected request requires descriptions and checks country provenance locally. Local `.env` is ignored and its content is never part of verification output.
- Integrity and HTTP India report checks passed for 186 served ads, all with structured India evidence and source links. Work modes: 143 remote, 4 hybrid, 3 onsite, 36 unknown; 41 expiry dates unknown. The annotation-pilot fingerprint is unchanged (30 unreviewed, zero human labels). No trained recommendation model or prediction accuracy was produced. Browser verified 102 DE ads, varied-work-mode wording and linked source attribution. No new job text, credentials or local databases are committed. See JOA_SETUP.md and `audit/india-additional-data-2026-10-20.json`. Hosted CI must be checked for this commit after push; older checkpoints below retain their original evidence.

## Concise job highlights checkpoint — 20 October 2026

- 75 Python tests, frontend regression checks, lint/format, JavaScript syntax and synthetic benchmark pass. New summary cases cover five-point/180-code-point limits, flattened source headings, preferred context, retained negation, empty input and Unicode clipping. No summary completeness or accuracy metric is claimed.
- Browser: public job cards show short source highlights plus bounded skill chips; original descriptions default to collapsed. Annotation highlights display before the original-text toggle; opening the original enables the review confirmation without marking it reviewed. No annotation was saved. Full text and source links remain available.
- Desktop preview at 1365px and mobile at 390px inspected; mobile content width 375px, no horizontal overflow. Temporary viewport override reset. Local screenshot: `work/job-highlights/job-at-a-glance.jpg` (ignored).

## Review workspace usability checkpoint — 20 October 2026

- 75 Python checks, frontend regressions, lint/format, all JavaScript syntax checks and synthetic benchmark pass. New frontend cases cover lossless Markdown/paragraph/bullet segmentation, Unicode evidence offsets, whitespace trimming, C++/C# and partial-word/surrogate rejection.
- Live browser verified the Delphic Global description renders named sections and bullets, while hashes/settings stay collapsed. Exact Python/SQL find and partial QL rejection were checked without saving labels. The reader's DOM text SHA-256 matches the original Delphic fingerprint `327bb63724df1cdea56b76da9ed5126c83cb2a0ec8e1f604dfee9f27a3b45fe7`. Desktop width/content: 1365/1350; mobile: 390/375, no horizontal overflow. Temporary viewport overrides reset. Screenshot is retained locally in `work/review-redesign/delphic-review.jpg`. The unchanged local pilot fingerprint confirms no saved annotations were modified.
- This changes presentation and selection handling only. It does not establish human labels or extraction accuracy. Hosted CI evidence below applies to its stated functional commit.

## Current checkpoint — 20 October 2026: human review readiness

- 75 Python tests pass with zero skips, including real Waitress draft GET/save responses with review progress, invalid-span rejection in preflight, unreviewed-draft immutability, synthetic-versus-human declarations, explicit timing, duplicate IDs and cross-split family/text/source-version checks. Fixture human declarations are synthetic test inputs, never genuine evaluation labels.
- Python lint/format, frontend calculation regressions, all five JavaScript syntax checks and the synthetic benchmark pass through `scripts/verify.py`. Synthetic scores are software checks only.
- Actual local India pilot: 30 unreviewed, zero human/synthetic reviewed, no structural issues detected. Fingerprint unchanged from initial preflight; no labels or source text modified. Accuracy remains null. Aggregate evidence is in `audit/india-review-readiness-2026-10-20.json`.
- Live browser: progress 0/30 and first-five 0/5, no invented timing, quick guide expands, Next unreviewed opens/guides the current unfinished example. No real review was submitted. Guide inspected at normal narrow panel size and at desktop width (1280; content 1265); temporary viewport reset. Screenshot retained locally under ignored `work/review-pilot/first-five.jpg`.
- Source screen: five candidates, zero adopted connectors, zero retained descriptions. See `audit/india-source-screen-2026-10-20.json`. Existing 142-ad India sample and its limitations remain unchanged.
- Functional commit 2ff517e passed hosted Python 3.11–3.14 verification/package jobs and the Docker readiness/India demo smoke: https://github.com/visheshgupta0404/RoleRadar/actions/runs/39391945215 . Historical entries below retain the results and limitations at their original checkpoints.

## Passed locally

- Python 3.14: 37 unit/integration tests, including transaction rollback, late updates, timestamp ordering, schema migration paths, source-run failure handling, bounded retries, rule negation, language abstention, exact-text consolidation, technical-punctuation preservation, annotation concurrency/history/token checks, evaluation provenance/leakage, model training guards, backup and Parquet round trips.
- JavaScript syntax checks for app.js and annotation.js.
- Editable install of version 0.2.0 with pinned serve/analytics/dev extras.
- Built wheel contains logo, UI, annotation files and demo fixtures.
- Live bounded collection: 48 JobTech + 1 Remote OK source postings. Typed analytical export: 49 postings and 359 candidate skill mentions. No accuracy claim follows from these counts.
- Browser: desktop layout/logo, real-data rendering, entry-level filtering, skill-profile comparison, evidence selection, empty results, full context, JSON download and human-review page.
- Browser export parsed successfully. Unicode highlight offsets now use code points rather than UTF-16 indices.
- Responsive DOM check at mobile width: content width equals viewport width (no horizontal overflow). Native screenshot scaling was limited; this is not a comprehensive mobile-device certification.
- Browser draft save exercised only against a separate synthetic file. Actual 21-example human pilot remains entirely unreviewed.
- Synthetic model train/load/held-out scoring path executes; synthetic metrics are not real-data performance.

## Not verified / not claimed

- No human gold labels, held-out real-data accuracy, calibrated probabilities, user-study outcomes or hiring impact.
- No trained classifier is selected for the dashboard. Expanded dictionary/rules remain explicitly unvalidated estimates.
- No Docker execution: Docker is not installed here. No public deployment or cloud infrastructure.
- No 90-day observation coverage; trend reporting is disabled.
- CI definition exists but has not run on GitHub; other supported Python versions have not been tested locally.
- No scheduled task or recurring background collector installed.

## Required next input

A person must review the development pilot. Open the local annotation workspace and label the first five examples, record time, and save. Then decide whether to finish the 21-record pilot or narrow annotation scope before acquiring a separate frozen test set. Do not label machine output as human review.


## India-first change verification — 18 October 2026

- 42 Python tests pass, including explicit country checks, worldwide/APAC/unknown/foreign exclusions, expiry and incompatible timezone rejection, query-overlap deduplication and an HTTP query override rejection on a mixed-market database.
- Served API enforces market=india. Live collection: 87 source records/groups, 31 DE and 56 AI/ML. No archived overseas records are served. Browser rendered 31 DE groups with only Remote, India in the location menu and an explicit remote-only coverage notice.
- New India pilot has 30 DE drafts, all unreviewed. Earlier overseas labels/pilot remain separate.
- No claims of India-wide market representativeness, onsite/hybrid coverage, fresher representativeness or measured ML accuracy. Source is Himalayas, attributed at report and original-listing level.


## Guided product usability verification — 18 October 2026

- 46 Python tests pass. New checks cover launcher reuse, foreign-market rejection, occupied-port safety and optional-skill classification. Rules version 0.3 fixes optional mentions being incorrectly flagged as negated.
- Node calculation checks pass for per-posting counts, negation exclusion, known-skill gaps, no remaining gaps, empty samples and foundation ordering. JavaScript syntax checked.
- Browser: select Python/SQL, build DE report (31 ads), inspect ETL explanation and highlights, download readable text, change target (old results hidden), junior DE (1 ad), junior ML (0 ads), explicit broaden to all ML levels (56 ads), clear selections, beginner guidance and unmatched skill search.
- Readable download inspected: 83 lines, selected profile, counts, source links and limitations present.
- Mobile width checked at 390x844: content and viewport both 375 CSS pixels; no horizontal overflow. Viewport override reset afterward.
- Live recovery checked: stop owned local server, build fails with helpful message and hides stale report; launcher restarts, build succeeds with Python/SQL choices preserved. Cold launch and repeated-launch reuse checked. Browser-open invocation mocked during launcher verification to avoid opening duplicate user tabs.
- No new human labels, national market coverage, measured recommendation accuracy, user-adoption results or production deployment claimed.


## v0.3 release hardening — 19 October 2026

- 63 Python tests, including real production-HTTP save/413 rejection, expiry-time transitions, schema-v2 migration/hash preservation, cross-process lock release after a killed writer, country/URL validation, unknown-employer concentration and daily cache enforcement. Full checks run through scripts/verify.py with test counts/skips and a source fingerprint in the local report.
- Frontend calculation and both JavaScript syntax checks, Python lint/format and synthetic extractor benchmark pass. Synthetic baseline/rules/ML comparisons remain blocked from human-evaluation release review.
- Live schema upgrade preceded by an integrity-checked backup. A restore drill compared all 87 latest records and evidence/metadata. Typed India warehouse regenerated under schema v2; generated datasets stay out of Git.
- Migration refresh: 160 retrieved results, 110 relevant occurrences, 24 query-overlap IDs removed, 86 accepted observations; 86 of 87 current records now have expiry/country metadata. The remaining historical record is explicitly unknown and never marked closed merely because it was not reobserved.
- Browser smoke: 31 DE ads, Python/SQL profile, evidence, clear expiry-completeness notice and no console errors. The earlier browser workflow checks still apply; no new ML accuracy or nationwide data claim is made.
- Previous hosted run for 9cae255 succeeded. Current release CI must be checked on GitHub Actions: Python 3.11–3.14, package builds and a synthetic India container smoke. No container success is inferred from the YAML alone.

Hosted v0.3 run 654bdb8 passed all four Python/package jobs. The image built, but the container smoke probe encountered a connection reset during startup before the service listened. Its readiness probe now retries transient connection errors within a bounded 30-second window; the following hosted run is the verification for this fix.


The corrected functional release **3970bcc** passed all hosted checks: Python 3.11, 3.12, 3.13 and 3.14 verification/package jobs plus Docker build, readiness and India synthetic report assertions. Evidence: https://github.com/visheshgupta0404/RoleRadar/actions/runs/39157182158 . No claim of public deployment or real-data ML accuracy follows from that CI result. The final live-browser check showed 30 of 31 DE records with retained source expiry, no console errors, and no horizontal overflow at 390x844 (375 CSS-pixel content and viewport).
