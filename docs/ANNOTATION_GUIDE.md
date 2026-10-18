# Human annotation workflow

Status: tooling implemented; no human gold labels or measured extraction accuracy yet.

## Prepare

Import only data you are permitted to retain/process. The synthetic demo is available for learning the workflow.

```powershell
python -m src.jsi.cli --database data/demo.sqlite import examples/postings.synthetic.json
python -m src.jsi.cli --database data/demo.sqlite prepare-annotations --limit 30 --output data/annotations/pilot.json
```

This exports at most 30 latest source postings in deterministic source/ID order. It is not stratified sampling. Review selection for source, role, language, seniority and length before using a real pilot. An existing output file is never overwritten.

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

Start is inclusive; end is exclusive. Evidence must exactly equal the selected substring. Label aliases consistently using canonical IDs. Skills outside the eight-skill dictionary may be labeled with additional canonical IDs; the scorer will report the coverage gap rather than silently ignore them. This is not a complete taxonomy or automated annotation editor yet.

Requirement classes: `required`, `preferred`, `mentioned`, `unclear`. Negated skills cannot be required. Label presence separately from requirement status. Follow EVALUATION.md for context, ambiguity and second-pass review.

## Score

```powershell
python -m src.jsi.cli evaluate data/annotations/pilot.json --split development
```

Every record must be reviewed and valid, even if it is not in the selected scoring split. This prevents unnoticed unreviewed items and cross-split clusters. The scorer validates provenance declarations; it cannot verify that a human really performed the work or identify duplicates with incorrect cluster IDs.

Results include posting-level skill presence precision/recall/micro F1, active-skill macro F1, per-skill counts, exact-span F1, requirement confusion for matched spans, outside-dictionary skills and per-record missing/extra skill IDs. Repeated mentions count once for posting-level metrics, but separately for span metrics. Undefined values are null, not a fabricated perfect score.

The dictionary emits `unclear`; explicit requirement labels will therefore expose its limitation. Requirement confusion is conditional on matching spans, not a full end-to-end requirement score. Negated mentions count toward presence metrics, never automatically as required skills. Report labeling scope and all limitations alongside numbers.

The checked-in `examples/annotations.synthetic.json` only demonstrates scorer operation. Its scores are software checks, not portfolio accuracy claims.
