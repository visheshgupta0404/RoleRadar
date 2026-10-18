"""Review-labeled duplicate-pair evaluation; no synthetic result is human truth."""

from collections import Counter
from .dedup import canonical, cluster, candidates
from .evaluation import _metrics


def evaluate_pairs(dataset: dict, threshold: float = 0.7) -> dict:
    if (
        not isinstance(dataset, dict)
        or dataset.get("schema_version") != 1
        or not dataset.get("pairs")
    ):
        raise ValueError("nonempty versioned pairs dataset required")
    if not 0 <= threshold <= 1:
        raise ValueError("invalid similarity threshold")
    results, totals, provenance = (
        [],
        {key: Counter() for key in ("title_company_baseline", "exact_text", "lexical")},
        Counter(),
    )
    seen = set()
    for pair in dataset["pairs"]:
        if (
            pair.get("annotation_type") not in ("human", "synthetic")
            or not pair.get("annotator")
            or type(pair.get("duplicate")) is not bool
        ):
            raise ValueError(
                "explicit duplicate label and annotation provenance required"
            )
        if pair.get("split") != "test":
            raise ValueError(
                "pair scorer accepts declared held-out pairs only; tune on separate development data"
            )
        left, right = pair["left"], pair["right"]
        for posting in (left, right):
            for key in (
                "source",
                "source_id",
                "title",
                "company",
                "location",
                "clean_text",
                "observed_at",
            ):
                if not isinstance(posting.get(key), str) or not posting[key].strip():
                    raise ValueError("invalid pair posting")
        identity = tuple(
            sorted(
                (
                    (left["source"], left["source_id"]),
                    (right["source"], right["source_id"]),
                )
            )
        )
        if identity[0] == identity[1] or identity in seen:
            raise ValueError("self-pair or duplicate evaluation pair")
        seen.add(identity)
        matches = candidates([left, right], threshold=threshold)
        predictions = {
            "title_company_baseline": all(
                canonical(left[key]) == canonical(right[key])
                for key in ("title", "company")
            ),
            "exact_text": len(cluster([left, right])) == 1,
            "lexical": bool(matches),
        }
        truth = pair["duplicate"]
        for method, predicted in predictions.items():
            totals[method][
                "tp"
                if predicted and truth
                else "fp"
                if predicted
                else "fn"
                if truth
                else "tn"
            ] += 1
        provenance[pair["annotation_type"]] += 1
        results.append({"pair": identity, "gold": truth, "predicted": predictions})
    return {
        "threshold": threshold,
        "pairs": len(results),
        "label_provenance": dict(provenance),
        "methods": {
            method: {**_metrics(c["tp"], c["fp"], c["fn"]), "tn": c["tn"]}
            for method, c in totals.items()
        },
        "errors": [
            row
            for row in results
            if any(predicted != row["gold"] for predicted in row["predicted"].values())
        ],
        "limitations": [
            "Synthetic/mixed pair results are not human-evaluated accuracy.",
            "Pair metrics do not establish cluster-level merge accuracy; review real clusters separately.",
            "The supplied test designation cannot establish unseen data or prevent threshold tuning by itself.",
        ],
    }
