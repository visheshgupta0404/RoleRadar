"""Conservative market scope: require an explicit country in location metadata."""

import re


def is_india_location(location: str) -> bool:
    # Never infer country from employer, description, timezone, or the word remote.
    return bool(re.search(r"(?:^|[,;|])\s*India\s*$", location, re.I))
