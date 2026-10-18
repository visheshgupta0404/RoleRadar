"""Inspectable multinomial Naive Bayes requirement classifier; JSON artifacts only.

Training is explicit, development-only, with declared annotation provenance.
It classifies contexts around dictionary mentions, not arbitrary new entities.
"""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re

from .evaluation import _validated
from .extraction import VERSION, context


def features(text: str) -> list[str]:
    words = re.findall(r"[a-z]+|<skill>", text.casefold())
    return words + [left + "_" + right for left, right in zip(words, words[1:])]


def train(dataset: dict, allow_synthetic: bool = False) -> dict:
    records = _validated(dataset)
    records = [record for record in records if record["split"] == "development"]
    if not records:
        raise ValueError("training requires development records")
    if not allow_synthetic and any(
        record["annotation_type"] != "human" for record in records
    ):
        raise ValueError("synthetic training requires explicit tooling-only override")
    examples, counts = Counter(), {}
    for record in records:
        for label in record["labels"]:
            category = label["requirement_class"]
            # Replace the selected skill span, preserving context but preventing skill ID shortcuts.
            replaced = (
                record["text"][: label["start"]]
                + " <skill> "
                + record["text"][label["end"] :]
            )
            snippet = context(replaced, label["start"], label["start"] + 9)
            examples[category] += 1
            counts.setdefault(category, Counter()).update(features(snippet))
    if len(examples) < 2 or min(examples.values()) < 2:
        raise ValueError(
            "need at least two labels per class across at least two classes"
        )
    vocabulary = sorted({token for value in counts.values() for token in value})
    if len(vocabulary) > 100_000:
        raise ValueError("vocabulary limit exceeded")
    payload = {
        "schema_version": 1,
        "algorithm": "multinomial_nb_context_v1",
        "extractor_version": VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "vocabulary": vocabulary,
        "class_examples": dict(examples),
        "token_counts": {key: dict(value) for key, value in counts.items()},
        "training_records": len(records),
        "label_provenance": dict(Counter(r["annotation_type"] for r in records)),
        "training_text_hashes": sorted({r["text_sha256"] for r in records}),
        "training_cluster_ids": sorted({r["cluster_id"] for r in records}),
        "training_sha256": hashlib.sha256(
            json.dumps(records, sort_keys=True).encode()
        ).hexdigest(),
        "status": "unvalidated; held-out evaluation required",
    }
    return payload


def load(path: Path) -> dict:
    if path.stat().st_size > 20_000_000:
        raise ValueError("model exceeds 20 MB")
    model = json.loads(path.read_text(encoding="utf-8-sig"))
    if (
        model.get("schema_version") != 1
        or model.get("algorithm") != "multinomial_nb_context_v1"
    ):
        raise ValueError("unsupported model artifact")
    if not model.get("vocabulary") or not model.get("class_examples"):
        raise ValueError("empty model")
    if (
        not isinstance(model.get("token_counts"), dict)
        or not isinstance(model["class_examples"], dict)
        or not isinstance(model["vocabulary"], list)
        or not all(isinstance(t, str) for t in model["vocabulary"])
    ):
        raise ValueError("invalid model structure")
    for category, count in model["class_examples"].items():
        if (
            category not in ("required", "preferred", "mentioned", "unclear")
            or type(count) is not int
            or count <= 0
        ):
            raise ValueError("invalid model classes")
        if not isinstance(model["token_counts"].get(category), dict) or any(
            type(n) is not int or n < 0
            for n in model["token_counts"][category].values()
        ):
            raise ValueError("invalid token counts")
    return model


def predict(
    model: dict, text: str, start: int, end: int, threshold: float = 0.6
) -> dict:
    replaced = text[:start] + " <skill> " + text[end:]
    tokens = features(context(replaced, start, start + 9))
    vocabulary = set(model["vocabulary"])
    tokens = [token for token in tokens if token in vocabulary]
    if not tokens:
        return {
            "requirement_class": "unclear",
            "confidence": None,
            "method": "ml_abstain_no_features",
        }
    n = sum(model["class_examples"].values())
    scores = {}
    for category, count in model["class_examples"].items():
        token_counts = model["token_counts"][category]
        denominator = sum(token_counts.values()) + len(vocabulary)
        scores[category] = math.log(count / n) + sum(
            math.log((token_counts.get(t, 0) + 1) / denominator) for t in tokens
        )
    maximum = max(scores.values())
    probabilities = {key: math.exp(score - maximum) for key, score in scores.items()}
    total = sum(probabilities.values())
    winner = max(probabilities, key=probabilities.get)
    confidence = probabilities[winner] / total
    return {
        "requirement_class": winner if confidence >= threshold else "unclear",
        "confidence": round(confidence, 4),
        "method": "naive_bayes_uncalibrated",
    }


def apply(model: dict, text: str, mentions: list[dict]) -> list[dict]:
    result = []
    for mention in mentions:
        updated = dict(mention)
        if (
            mention.get("negated")
            or mention.get("classification_method") == "abstain_language"
        ):
            result.append(updated)
            continue
        prediction = predict(model, text, mention["start"], mention["end"])
        updated.update(prediction)
        updated["classification_method"] = prediction["method"]
        result.append(updated)
    return result
