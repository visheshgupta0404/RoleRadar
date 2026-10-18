"""Conservative market scope: require an explicit country in location metadata."""

import re


def is_india_location(location: str) -> bool:
    # Never infer country from employer, description, timezone, or the word remote.
    return bool(re.search(r"(?:^|[,;|])\s*India\s*$", location, re.I))


def india_evidence(posting: dict) -> str | None:
    """Explicit country metadata overrides legacy display labels when supplied."""
    countries = posting.get("countries", [])
    if countries:
        return (
            "source_country_metadata"
            if any(c.casefold() in ("india", "in") for c in countries)
            else None
        )
    return (
        "legacy_explicit_country_label"
        if is_india_location(posting["location"])
        else None
    )
