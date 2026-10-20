# Human annotation workflow

Status: tooling implemented; no human gold labels or measured extraction accuracy yet.

## Review the prepared India pilot

The local file `data/annotations/india-development-pilot.json` contains 30 unreviewed India DE examples. Launch RoleRadar and open http://127.0.0.1:8765/annotate . This research workspace is separate from the normal job-seeker report.

1. Review the first five examples to check the instructions and measure actual time. Enter a reviewer identifier and keep the split as development.
2. Scan **Job at a glance**, then open the original description and read it completely. The five short source excerpts may omit important context and cannot replace a full human review. Highlight a complete skill mention, or locate its exact text with **Find next** (which opens the original text). Choose its consistent skill ID and context class in the adjacent editor, then **Add mention**. Repeat for every mention, including repeated occurrences. Broken-word selections are rejected; surrounding whitespace is trimmed. The tool does not decide whether the selected words are a genuine skill.
3. Required means explicitly essential; preferred means optional/nice-to-have; mentioned means context or a technology-stack reference; unclear means insufficient or conflicting context. Record explicit negation separately.
4. Check the suggested cluster ID: exact-text grouping does not establish a verified job family. Keep near-duplicate/repost families in one split.
5. Record time and ambiguity notes under **Finish your review**, confirm actual human review and save. A saved draft without confirmation remains unreviewed. Source text is immutable and saved revisions are retained. Job-family IDs and split controls are under **Evaluation settings**; the source fingerprint is under **Source & technical details**.

Use **Next unreviewed example** to return to the first unfinished record. The progress panel counts valid declared human reviews separately from synthetic records and shows recorded timing only. Do not mark a record reviewed until you have read the entire description and checked all mentions. Draft saves do not count as reviews.

Refine guidance after the five-example pilot if necessary, then finish the development set before scoring/training. Acquire a separate India holdout after freezing the guidance; unused records from the same convenience sample are not automatically an independent test set.

Check draft readiness without scoring or changing labels:

```powershell
.venv\Scripts\python -m jsi.cli review-readiness data/annotations/india-development-pilot.json
```

This validates immutable text, spans and declared provenance, and flags duplicate IDs and known job-family, exact-text or source-version leakage across splits. It reports the dataset fingerprint and next step. It cannot certify that a person performed the review, discover all near duplicates, or establish independent sampling. Accuracy stays null; no model is automatically activated. At least 30 independent human test examples is a review floor, not a statistical guarantee.

## Prepare a separate dataset

Import only data you are permitted to retain/process. The synthetic demo is available for learning the workflow.

```powershell
python -m src.jsi.cli --database data/demo.sqlite import examples/postings.synthetic.json
python -m src.jsi.cli --database data/demo.sqlite prepare-annotations --limit 30 --output data/annotations/pilot.json
```

This exports at most 30 latest exact-text posting groups in deterministic source/ID order. It is not stratified sampling. Review selection for source, role, language, seniority and length before using a real pilot. An existing output file is never overwritten.

## Label

Read the text without dictionary suggestions. Keep `text`, `text_sha256` and source/version metadata unchanged. Offsets use Python Unicode character indices, not UTF-8 bytes or JavaScript UTF-16 units. Set for each record:

- `annotation_type`: `human` only when a person actually labels it; `synthetic` for artificial examples. Assistant suggestions cannot be called human gold.
- `annotator`: reviewer identifier, without unnecessary personal details.
- `reviewed`: true after inspecting the entire text, including when no skills are found.
- `cluster_id`: reviewed job-cluster identifier. Same job/repost family belongs in the same split. Unrelated postings must have different IDs.
- `split`: `development` for the initial pilot; reserve later frozen examples for `test`.
- `minutes_spent`: actual reading/labeling time; notes for ambiguity/adjudication.

Add one label per skill mention:

```json
{
  "skill": "python",
  "start": 0,
  "end": 6,
  "evidence": "Python",
  "requirement_class": "required",
  "negated": false
}
```

Start is inclusive; end is exclusive. Evidence must exactly equal the selected substring. Label aliases consistently using canonical IDs. The browser editor offers expanded dictionary IDs for naming, without generating gold spans. Additional IDs may be labeled; the scorer reports coverage gaps rather than silently ignoring them. The taxonomy remains incomplete.

Requirement classes: `required`, `preferred`, `mentioned`, `unclear`. Negated skills cannot be required. Label presence separately from requirement status. Follow EVALUATION.md for context, ambiguity and second-pass review.

## Score

```powershell
python -m src.jsi.cli evaluate data/annotations/pilot.json --split development
```

Every record must be reviewed and valid, even if it is not in the selected scoring split. This prevents unnoticed unreviewed items and cross-split clusters. The scorer validates provenance declarations; it cannot verify that a human really performed the work or identify duplicates with incorrect cluster IDs.

Results include posting-level skill presence precision/recall/micro F1, active-skill macro F1, per-skill counts, exact-span F1, requirement confusion for matched spans, outside-dictionary skills and per-record missing/extra skill IDs. Repeated mentions count once for posting-level metrics, but separately for span metrics. Undefined values are null, not a fabricated perfect score.

The dictionary emits `unclear`; explicit requirement labels will therefore expose its limitation. Requirement confusion is conditional on matching spans, not a full end-to-end requirement score. Negated mentions count toward presence metrics, never automatically as required skills. Report labeling scope and all limitations alongside numbers.

The checked-in `examples/annotations.synthetic.json` only demonstrates scorer operation. Its scores are software checks, not portfolio accuracy claims.
