"""Reproducible comparison of baseline/rules/optional ML on reviewed labels."""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import time

from .evaluation import evaluate, _validated


def benchmark(dataset: dict, split: str = "test", model: dict | None = None) -> dict:
    records = _validated(dataset)
    selected = [r for r in records if r["split"] == split]
    results = {}
    for extractor in ("baseline", "rules", "ml") if model else ("baseline", "rules"):
        started = time.perf_counter()
        score = evaluate(dataset, split, extractor, model)
        score["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 3)
        results[extractor] = score
    provenance = dict(Counter(r["annotation_type"] for r in selected))
    real_holdout = (
        split == "test"
        and selected
        and all(r["annotation_type"] == "human" for r in selected)
    )
    reasons = []
    if not real_holdout:
        reasons.append("requires_independent_human_heldout_labels")
    if len(selected) < 30:
        reasons.append("fewer_than_30_reviewed_holdout_postings")
    if model and set(model.get("label_provenance", {})) != {"human"}:
        reasons.append("model_not_trained_exclusively_on_human_labels")
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset_sha256": hashlib.sha256(
            json.dumps(dataset, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
        "split": split,
        "record_count": len(selected),
        "label_provenance": provenance,
        "model_identity": {
            "artifact_sha256": hashlib.sha256(
                json.dumps(model, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest(),
            "training_sha256": model.get("training_sha256"),
            "training_extractor_version": model.get("extractor_version"),
            "algorithm": model.get("algorithm"),
        }
        if model
        else None,
        "comparisons": results,
        "requirement_class_counts": dict(
            Counter(
                label["requirement_class"] for r in selected for label in r["labels"]
            )
        ),
        "release_review": "blocked" if reasons else "human_review_required",
        "blocking_reasons": reasons,
        "automatic_model_activation": False,
        "limitations": [
            "Synthetic scores test tooling; they are not real-data accuracy evidence.",
            "Thirty holdout postings is a minimum review floor, not proof of adequate statistical power.",
            "The expanded dictionary changes skill coverage; compare requirement metrics separately from presence metrics.",
            "Timing is a local measurement, not a production latency guarantee. No external model cost is incurred.",
        ],
    }
