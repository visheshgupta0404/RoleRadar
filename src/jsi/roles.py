"""One versioned role catalog shared by collection, reports and the browser."""

import json
from pathlib import Path
import re

VERSION = "roles-1.0"
CATALOG = json.loads(
    Path(__file__).with_name("role_catalog.json").read_text(encoding="utf-8")
)
PROFILES = {role["id"]: role for role in CATALOG}
PATTERNS = {key: re.compile(role["pattern"], re.I) for key, role in PROFILES.items()}
RELEVANT = re.compile(
    "|".join("(?:" + p.pattern + ")" for p in PATTERNS.values()), re.I
)
TERMS = tuple(dict.fromkeys(term for role in CATALOG for term in role["terms"]))
QUERY = " OR ".join('"' + term + '"' for term in TERMS)


def matches(title: str, role: str = "all") -> bool:
    if role == "all":
        return bool(RELEVANT.search(title))
    return bool(PATTERNS[role].search(title))


def public_catalog() -> list[dict]:
    return [
        {key: role[key] for key in ("id", "label", "group", "foundations")}
        for role in CATALOG
    ]
