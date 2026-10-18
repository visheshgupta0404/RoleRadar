# Annotation and evaluation protocol v0.1

## Human pilot

Once retention/extraction permissions are resolved, select 30 English DE postings stratified across source, seniority and description length. If volume is insufficient, expand time or sources, or narrow coverage; do not silently add unrelated roles. Time reading plus labeling plus adjudication. Record annotator identity/type, timestamp, text version/hash, skill, alias, start/end offsets, exact evidence, context, requirement class, negated flag, ambiguity note and adjudication. Do not store prohibited source text. Zero human annotations have been completed.

Required: explicitly essential/must-have skill. Preferred: explicitly optional/nice-to-have. Mentioned: task, stack or contextual occurrence without a candidate requirement. Unclear: conflicting or insufficient context. Negated requirements are never required merely because a keyword appears; mark negated and record context. Preserve overlapping distinct skills where warranted. Match exact alias spans; do not infer SQL from every database mention. Resolve heading scope and list inheritance consistently, with uncertainty retained. Review a subset independently if available; otherwise perform a separated second pass and record changes.

Use the pilot to refine these guidelines and taxonomy on development data. Freeze before held-out labeling. Assign duplicate clusters to one split and use later time for holdout; do not tune on test examples. Synthetic test strings verify software behavior only and are not extraction accuracy evidence.

## Metrics

Implementation: `src/jsi/evaluation.py` and the CLI `prepare-annotations`/`evaluate` commands. See ANNOTATION_GUIDE.md for schema and commands. Drafts are unreviewed and contain no model suggestions. The scorer validates evidence hashes/spans, declared provenance and cross-split cluster separation. It reports posting-skill and exact-span metrics separately, plus matched-span requirement confusion. Thirty-seven software tests pass locally as of 18 October 2026; synthetic scorer examples are not human accuracy evidence.

Report exact and normalized skill precision/recall, micro/macro F1, per-skill counts and requirement-class confusion/errors. Define mention scoring (exact span + canonical skill) separately from posting-level skill scoring. State zero-division conventions and support; undefined metrics remain null. Include language/role inclusion errors, missed aliases, negation, and context errors. Report latency, requests, tokens and cost for model extraction. LLM/NER implementation waits for baseline and labels; no guaranteed improvement.

For dedup, build human positive and hard-negative pairs, split away from development, measure pair precision, recall and F1 plus cluster overmerge/undermerge. Evaluate exact title/company baseline separately. Report natural-source and augmented-pair results separately.

## Completeness review worksheet

Compare a small stratified sample (target 5 per source initially, including DE candidates, short and long descriptions) against linked publisher pages. Record source ID/URL, fetched time, page reviewed time, missing sections/closing text, application details, verdict complete/partial/unclear, evidence and reviewer. A blocked page is unclear, not complete. Check employer page where accessible and distinguish publisher-page parity from employer-original completeness. Human review is still pending.


Current commands also support `--extractor rules` and `--extractor ml --model <path>`. Posting-level skill/requirement F1 excludes negated requirements and is separate from presence F1. Model holdout checks compare training hashes and cluster IDs. `evaluate-pairs` reports title/company baseline, exact-text and blocked lexical methods with precision, recall and F1; human pair labels are still pending. See VERIFICATION.md for current checks.

## India launch pilot

Use `data/annotations/india-development-pilot.json`: 30 unreviewed India-scoped DE postings, from remote roles explicitly listing India. This supersedes the overseas pilot for the India product. It is a development sample, not a stratified national cohort. Freeze guidance after review and acquire an independent India holdout before making accuracy claims.


## Reproducible comparison in v0.3

`jsi benchmark reviewed.json --split test [--model models/context.json]` compares baseline/rules/optional ML on the same split, records a dataset SHA-256 fingerprint, label provenance, requirement-class balance and elapsed time, and preserves each extractor's errors and metrics. It never activates a model automatically. Synthetic/development comparisons or fewer than 30 holdout examples block release review; 30 is a minimum review floor, not proof of statistical power. Inspect sampling, source, language and error patterns before choosing a method. A larger dictionary changes presence coverage independently of learned requirement classification.
