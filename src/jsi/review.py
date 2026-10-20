"""Preflight drafts and reviewed labels without scoring or creating human truth."""

from collections import Counter
from copy import deepcopy
import hashlib
import json
from statistics import median

from .evaluation import _validated


def readiness(dataset: dict) -> dict:
    if (
        not isinstance(dataset, dict)
        or dataset.get("schema_version") != 1
        or not isinstance(dataset.get("records"), list)
    ):
        raise ValueError("unsupported annotation dataset")
    records = dataset["records"]
    issues, human, synthetic, unreviewed, minutes = [], [], [], [], []
    valid_human_indices = set()
    identities, families, texts, source_ids = set(), {}, {}, {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            issues.append({"record": index + 1, "reason": "invalid annotation record"})
            continue
        checked = deepcopy(record)
        reviewed = record.get("reviewed") is True
        try:
            if not isinstance(record.get("id"), str) or not record["id"]:
                raise ValueError("invalid identity")
            if record["id"] in identities:
                issues.append(
                    {"record": index + 1, "reason": "duplicate record identity"}
                )
            identities.add(record.get("id"))
            if not reviewed:
                # Validation-only copy, exactly as for draft saves. Never persisted
                # or included in the human/synthetic reviewed counts below.
                checked.update(
                    reviewed=True,
                    annotation_type="synthetic",
                    annotator="draft-preflight",
                    cluster_id=checked.get("cluster_id") or checked.get("id"),
                )
            _validated({"schema_version": 1, "records": [checked]})
        except (ValueError, TypeError):
            issues.append(
                {
                    "record": index + 1,
                    "reason": "invalid text, spans, identity or review provenance",
                }
            )
            continue
        split = record["split"]
        if any(
            record.get(field) is not None and not isinstance(record[field], str)
            for field in ("source", "source_id")
        ):
            issues.append({"record": index + 1, "reason": "invalid source identity"})
            continue
        for mapping, key, reason in (
            (families, record.get("cluster_id"), "job family crosses splits"),
            (texts, record["text_sha256"], "identical text crosses splits"),
            (
                source_ids,
                (record.get("source"), record.get("source_id")),
                "source posting versions cross splits",
            ),
        ):
            if not key or key == (None, None):
                continue
            if key in mapping and mapping[key] != split:
                issues.append({"record": index + 1, "reason": reason})
            mapping[key] = split
        if not reviewed:
            unreviewed.append(index + 1)
        elif record["annotation_type"] == "human":
            human.append(record)
            valid_human_indices.add(index + 1)
            duration = record.get("minutes_spent")
            if type(duration) in (int, float) and 0 < duration <= 1440:
                minutes.append(duration)
        else:
            synthetic.append(record)
    splits = Counter(record["split"] for record in human)
    pilot_indices = [
        i + 1
        for i, record in enumerate(records)
        if isinstance(record, dict) and record.get("split") == "development"
    ][:5]
    pilot_total = len(pilot_indices)
    pilot_done = len(set(pilot_indices) & valid_human_indices)
    reasons = []
    if issues:
        reasons.append("fix_dataset_validation_or_leakage")
    if unreviewed:
        reasons.append("human_reviews_incomplete")
    if synthetic:
        reasons.append("synthetic_records_are_not_human_accuracy_evidence")
    if splits["test"] < 30:
        reasons.append("independent_human_holdout_not_established")
    if not splits["development"]:
        reasons.append("human_development_labels_missing")
    next_step = (
        "fix_dataset_issues"
        if issues
        else "prepare_development_pilot"
        if not pilot_total
        else "review_first_five_development_examples"
        if pilot_done < pilot_total
        else "refine_guidelines_then_finish_development"
        if any(records[i - 1]["split"] == "development" for i in unreviewed)
        else "finish_independent_holdout_review"
        if unreviewed
        else "acquire_independent_human_holdout"
        if splits["test"] < 30
        else "run_benchmark_and_independence_review"
    )
    return {
        "dataset_sha256": hashlib.sha256(
            json.dumps(dataset, sort_keys=True).encode()
        ).hexdigest(),
        "records": len(records),
        "human_reviewed": len(human),
        "synthetic_reviewed": len(synthetic),
        "unreviewed": len(unreviewed),
        "human_splits": dict(splits),
        "first_five": {"reviewed": pilot_done, "total": pilot_total},
        "next_unreviewed_record": unreviewed[0] if unreviewed else None,
        "median_recorded_human_minutes": median(minutes) if minutes else None,
        "issues": issues,
        "blocking_reasons": reasons,
        "next_step": next_step,
        "accuracy": None,
        "automatic_model_activation": False,
        "independence_status": "requires_human_source_time_and_job_family_review",
    }
