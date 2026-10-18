"""Annotation preparation and deterministic baseline scoring.

Drafts contain no model suggestions. Scores require explicitly reviewed labels.
Synthetic labels are supported for tooling checks, never human-quality claims.
"""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from statistics import mean

from .baseline import ALIASES, TAXONOMY_VERSION, extract
from .pipeline import report

LABEL_CLASSES = {"required", "preferred", "mentioned", "unclear"}


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def prepare(
    database: Path, limit: int = 30, role: str = "all", language: str = "all"
) -> dict:
    if not 1 <= limit <= 1000:
        raise ValueError("annotation limit must be between 1 and 1000")
    from .product import dashboard

    snapshot = dashboard(database, role, language=language)
    records = []
    for posting in snapshot["postings"][:limit]:
        records.append(
            {
                "id": json.dumps([posting["source"], posting["source_id"]]),
                "source": posting["source"],
                "source_id": posting["source_id"],
                "title": posting["title"],
                "company": posting["company"],
                "observed_at": posting["observed_at"],
                "cleaning_version": posting["cleaning_version"],
                "text": posting["clean_text"],
                "text_sha256": text_hash(posting["clean_text"]),
                "annotation_type": "unreviewed",
                "annotator": "",
                "reviewed": False,
                "split": "development",
                "cluster_id": "",
                "minutes_spent": None,
                "suggested_cluster_id": posting.get("cluster_id", ""),
                "labels": [],
                "notes": "",
            }
        )
    return {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "taxonomy_version": TAXONOMY_VERSION,
        "records": records,
        "selection": f"first source/ID-ordered exact-text groups; role={role}; language={language}; not a representative sample",
        "warning": "Draft only. Human must review every record, including records with no skills. No gold labels generated.",
    }


def _metrics(tp: int, fp: int, fn: int) -> dict:
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
    }


def _validated(dataset: dict) -> list[dict]:
    if not isinstance(dataset, dict) or dataset.get("schema_version") != 1:
        raise ValueError("unsupported annotation schema")
    records = dataset.get("records")
    if not isinstance(records, list) or not records:
        raise ValueError("annotation records must be a nonempty list")
    identifiers, clusters, texts = set(), {}, {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("invalid annotation record")
        identifier = record.get("id")
        if (
            not isinstance(identifier, str)
            or not identifier
            or identifier in identifiers
        ):
            raise ValueError("annotation IDs must be nonempty and unique")
        identifiers.add(identifier)
        text = record.get("text")
        if not isinstance(text, str) or record.get("text_sha256") != text_hash(text):
            raise ValueError("annotation text hash mismatch")
        if record.get("reviewed") is not True or record.get("annotation_type") not in (
            "human",
            "synthetic",
        ):
            raise ValueError(
                "every record needs explicit review and human/synthetic label provenance"
            )
        if (
            not isinstance(record.get("annotator"), str)
            or not record["annotator"].strip()
        ):
            raise ValueError("annotator is required")
        split, cluster = record.get("split"), record.get("cluster_id")
        if (
            split not in ("development", "test")
            or not isinstance(cluster, str)
            or not cluster.strip()
        ):
            raise ValueError("split and reviewed cluster identity are required")
        if cluster in clusters and clusters[cluster] != split:
            raise ValueError("duplicate cluster crosses development/test splits")
        clusters[cluster] = split
        if record["text_sha256"] in texts and texts[record["text_sha256"]] != split:
            raise ValueError("identical text crosses development/test splits")
        texts[record["text_sha256"]] = split
        labels = record.get("labels")
        if not isinstance(labels, list):
            raise ValueError("labels must be a list")
        keys = set()
        for label in labels:
            if not isinstance(label, dict):
                raise ValueError("invalid skill label")
            skill, start, end = label.get("skill"), label.get("start"), label.get("end")
            if not isinstance(skill, str) or not skill.strip():
                raise ValueError("canonical skill ID is required")
            if (
                type(start) is not int
                or type(end) is not int
                or not 0 <= start < end <= len(text)
            ):
                raise ValueError("invalid evidence span")
            if (
                label.get("evidence") != text[start:end]
                or label.get("requirement_class") not in LABEL_CLASSES
            ):
                raise ValueError("evidence or requirement class is invalid")
            if type(label.get("negated")) is not bool:
                raise ValueError("explicit negated flag is required")
            if label["negated"] and label["requirement_class"] == "required":
                raise ValueError("negated skill cannot be labeled required")
            key = (skill, start, end)
            if key in keys:
                raise ValueError("duplicate skill span")
            keys.add(key)
    return records


def evaluate(
    dataset: dict,
    split: str = "test",
    extractor: str = "baseline",
    model: dict | None = None,
) -> dict:
    if split not in ("development", "test"):
        raise ValueError("unsupported evaluation split")
    records = _validated(dataset)
    selected = [record for record in records if record["split"] == split]
    if extractor not in ("baseline", "rules", "ml") or (
        extractor == "ml" and model is None
    ):
        raise ValueError("invalid extractor or missing model")
    if not selected:
        raise ValueError("selected split has no reviewed records")
    if extractor == "ml" and split == "test":
        if any(
            r["text_sha256"] in set(model.get("training_text_hashes", []))
            or r["cluster_id"] in set(model.get("training_cluster_ids", []))
            for r in selected
        ):
            raise ValueError("held-out examples overlap the model training set")
    per_skill: dict[str, Counter] = {}
    span_counts: Counter = Counter()
    confusion: Counter = Counter()
    requirement_counts: Counter = Counter()
    errors = []
    for record in selected:
        if extractor == "baseline":
            predictions = extract(record["text"])
        else:
            from .extraction import extract_candidate

            predictions = extract_candidate(record["text"])
            if extractor == "ml":
                from .model import apply

                predictions = apply(model, record["text"], predictions)
        predicted_skills = {p["skill"] for p in predictions}
        gold_skills = {g["skill"] for g in record["labels"]}
        predicted_requirements = {
            (p["skill"], p["requirement_class"])
            for p in predictions
            if not p.get("negated")
        }
        gold_requirements = {
            (g["skill"], g["requirement_class"])
            for g in record["labels"]
            if not g.get("negated")
        }
        requirement_counts.update(
            tp=len(predicted_requirements & gold_requirements),
            fp=len(predicted_requirements - gold_requirements),
            fn=len(gold_requirements - predicted_requirements),
        )
        for skill in predicted_skills | gold_skills:
            counts = per_skill.setdefault(skill, Counter())
            counts[
                "tp"
                if skill in predicted_skills & gold_skills
                else "fp"
                if skill in predicted_skills
                else "fn"
            ] += 1
        predicted_spans = {(p["skill"], p["start"], p["end"]): p for p in predictions}
        gold_spans = {(g["skill"], g["start"], g["end"]): g for g in record["labels"]}
        span_counts.update(
            {
                "tp": len(predicted_spans.keys() & gold_spans.keys()),
                "fp": len(predicted_spans.keys() - gold_spans.keys()),
                "fn": len(gold_spans.keys() - predicted_spans.keys()),
            }
        )
        for key in predicted_spans.keys() & gold_spans.keys():
            confusion[
                (
                    gold_spans[key]["requirement_class"],
                    predicted_spans[key]["requirement_class"],
                )
            ] += 1
        errors.append(
            {
                "record_id": record["id"],
                "missed_skills": sorted(gold_skills - predicted_skills),
                "extra_skills": sorted(predicted_skills - gold_skills),
            }
        )
    scores = {
        skill: _metrics(count["tp"], count["fp"], count["fn"])
        for skill, count in sorted(per_skill.items())
    }
    totals = {
        key: sum(value[key] for value in scores.values()) for key in ("tp", "fp", "fn")
    }
    defined_f1 = [score["f1"] for score in scores.values() if score["f1"] is not None]
    from .extraction import TAXONOMY, VERSION

    taxonomy = ALIASES if extractor == "baseline" else TAXONOMY
    return {
        "schema_version": 1,
        "extractor": extractor,
        "taxonomy_version": TAXONOMY_VERSION if extractor == "baseline" else VERSION,
        "split": split,
        "record_count": len(selected),
        "evaluation_kind": "held_out_declared"
        if split == "test"
        else "development_only_not_generalization",
        "label_provenance": dict(Counter(r["annotation_type"] for r in selected)),
        "posting_skill_micro": _metrics(**totals),
        "posting_skill_macro_f1": mean(defined_f1) if defined_f1 else None,
        "per_skill": scores,
        "exact_span_micro": _metrics(
            span_counts["tp"], span_counts["fp"], span_counts["fn"]
        ),
        "posting_skill_requirement_micro": _metrics(
            requirement_counts["tp"], requirement_counts["fp"], requirement_counts["fn"]
        ),
        "requirement_confusion_matched_spans": [
            {"gold": key[0], "predicted": key[1], "count": count}
            for key, count in sorted(confusion.items())
        ],
        "gold_skills_outside_dictionary": sorted(set(scores) - set(taxonomy)),
        "errors": errors,
        "limitations": [
            "Synthetic or mixed labels do not establish human-evaluated accuracy.",
            "Posting-skill metrics measure presence, including negated mentions, not required skills.",
            "Requirement confusion uses matched spans only; missed spans remain extraction errors.",
            "Cluster IDs are supplied by reviewers; leakage checking cannot discover unmarked duplicates.",
            "Undefined metrics are null; macro F1 averages defined active-skill F1 values only.",
        ],
    }


def read_dataset(path: Path) -> dict:
    if path.stat().st_size > 10_000_000:
        raise ValueError("annotation input exceeds 10 MB")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_draft(path: Path, draft: dict) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as output:
        json.dump(draft, output, indent=2)
        output.write("\n")
    return {
        "records_prepared": len(draft["records"]),
        "status": "unreviewed_draft",
        "overwrites_allowed": False,
    }
