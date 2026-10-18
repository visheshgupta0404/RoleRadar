"""Data-quality evidence for the India product; no invented market-quality score."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .dedup import canonical, cluster
from .geography import india_evidence
from .pipeline import report


def quality(database: Path) -> dict:
    snapshot = report(database)
    india = [p for p in snapshot["postings"] if india_evidence(p)]
    active = [p for p in india if p["expiry_status"] != "expired_by_source_date"]
    groups = cluster(active)
    companies = Counter(
        canonical(p["company"])
        for p in groups
        if canonical(p["company"]) not in ("unknown", "unknown employer", "")
    )
    unknown_employers = sum(
        canonical(p["company"]) in ("unknown", "unknown employer", "") for p in groups
    )
    now = datetime.now(timezone.utc)
    stale = sum(
        (now - datetime.fromisoformat(p["observed_at"])).total_seconds() > 172800
        for p in active
    )
    known_expiry = sum(p["expires_at"] is not None for p in active)
    sources = dict(Counter(p["source"] for p in active))
    warnings = []
    if not active:
        warnings.append("no_unexpired_india_records")
    if len(sources) < 2:
        warnings.append("single_source_coverage")
    if known_expiry < len(active):
        warnings.append("some_source_expiry_dates_unknown")
    if stale:
        warnings.append("some_observations_older_than_48_hours")
    if len(groups) < 30:
        warnings.append("small_sample")
    return {
        "market": "india",
        "generated_at": now.isoformat(),
        "scope": "collected India source records; expiry is not verified hiring status",
        "source_records": len(india),
        "not_known_expired_records": len(active),
        "expired_records_excluded": len(india) - len(active),
        "exact_text_groups": len(groups),
        "source_counts": sources,
        "records_with_expiry": known_expiry,
        "records_with_structured_country": sum(
            india_evidence(p) == "source_country_metadata" for p in active
        ),
        "records_with_original_link": sum(bool(p["url"]) for p in active),
        "stale_records": stale,
        "employer_count": len(companies),
        "unknown_employer_groups": unknown_employers,
        "largest_employer_share": round(
            max(companies.values(), default=0) / len(groups), 4
        )
        if groups and companies
        else None,
        "warnings": warnings,
        "ml_validation": "human_evaluation_pending",
        "representativeness": "not_established",
    }
