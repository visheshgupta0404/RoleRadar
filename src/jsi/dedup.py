"""Conservative exact consolidation and review-only lexical similarity.

No probabilistic match is silently merged. A repeated full-text signature under
the same company/title/location is a duplicate candidate, not proof of one opening.
"""

from collections import Counter
import hashlib
import json
import math
import re


def canonical(value: str) -> str:
    return " ".join(re.findall(r"\w+", value.casefold()))


def cluster(postings: list[dict]) -> list[dict]:
    groups = {}
    for posting in postings:
        signature = [
            canonical(posting[key]) for key in ("company", "title", "location")
        ]
        # Preserve technical punctuation: C and C++ must not become identical text.
        signature.append(" ".join(posting["clean_text"].casefold().split()))
        # Do not merge unrelated unknown-company records.
        if signature[0] in ("unknown", "unknown employer", ""):
            signature.extend([posting["source"], posting["source_id"]])
        digest = hashlib.sha256(json.dumps(signature).encode()).hexdigest()
        groups.setdefault(digest, []).append(posting)
    result = []
    for identity, members in groups.items():
        representative = dict(
            max(members, key=lambda p: (p["observed_at"], p["source"], p["source_id"]))
        )
        representative.update(
            cluster_id=identity,
            duplicate_count=len(members) - 1,
            cluster_members=[
                {
                    "source": m["source"],
                    "source_id": m["source_id"],
                    "url": m.get("url", ""),
                }
                for m in members
            ],
        )
        result.append(representative)
    return result


def candidates(
    postings: list[dict], threshold: float = 0.7, limit: int = 100
) -> list[dict]:
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    # Block on canonical employer to avoid unbounded global comparisons.
    blocks = {}
    for p in postings:
        blocks.setdefault(canonical(p["company"]), []).append(p)
    results = []
    for company, rows in blocks.items():
        if company in ("", "unknown", "unknown employer"):
            continue
        rows = sorted(rows, key=lambda p: (p["source"], p["source_id"]))[:200]
        documents = [
            Counter(re.findall(r"\b\w{2,}\b", p["clean_text"].casefold())) for p in rows
        ]
        frequency = Counter(term for document in documents for term in document)
        vectors = [
            {
                term: (1 + math.log(count))
                * (1 + math.log((1 + len(rows)) / (1 + frequency[term])))
                for term, count in document.items()
            }
            for document in documents
        ]
        norms = [math.sqrt(sum(v * v for v in vector.values())) for vector in vectors]
        for i, left in enumerate(rows):
            for j in range(i + 1, len(rows)):
                right = rows[j]
                if canonical(left["title"]) != canonical(right["title"]) or canonical(
                    left["location"]
                ) != canonical(right["location"]):
                    continue
                denominator = norms[i] * norms[j]
                score = (
                    sum(v * vectors[j].get(k, 0) for k, v in vectors[i].items())
                    / denominator
                    if denominator
                    else 0
                )
                if score >= threshold:
                    results.append(
                        {
                            "left": [left["source"], left["source_id"]],
                            "right": [right["source"], right["source_id"]],
                            "similarity": round(min(score, 1), 4),
                            "method": "employer-blocked TF-IDF cosine",
                            "decision": "human_review_required",
                        }
                    )
    return sorted(results, key=lambda item: -item["similarity"])[:limit]
