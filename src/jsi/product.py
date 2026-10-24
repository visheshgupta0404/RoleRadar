"""Product services: cohort selection, consolidation, coverage and evidence."""

from collections import Counter
from datetime import datetime, timezone
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from .roles import PROFILES, matches, public_catalog, VERSION as ROLE_VERSION
from .baseline import ALIASES, extract
from .connectors import SOURCES
from .dedup import cluster, canonical
from .extraction import (
    SKILL_CATEGORY,
    SKILL_GROUPS,
    TAXONOMY,
    VERSION,
    extract_candidate,
    language_hint,
    seniority,
)
from .pipeline import report
from .storage import connect
from .geography import india_evidence

ROLES = {key: profile["pattern"] for key, profile in PROFILES.items()}


def skill_catalog(extractor="rules"):
    taxonomy = TAXONOMY if extractor == "rules" else ALIASES
    return [
        {
            "id": skill,
            "label": aliases[0],
            "aliases": aliases,
            "category": SKILL_CATEGORY[skill],
        }
        for category in SKILL_GROUPS
        for skill, aliases in taxonomy.items()
        if SKILL_CATEGORY[skill] == category
    ]


def catalog_metadata(database: Path) -> dict:
    """Lightweight India-scoped setup data; no descriptions or extraction needed."""
    snapshot = report(database, include_expired=False, include_mentions=False)
    postings = [p for p in snapshot["postings"] if india_evidence(p)]
    roles = public_catalog()
    for role in roles:
        role["source_record_count"] = sum(
            matches(p["title"], role["id"]) for p in postings
        )
    return {
        "market": "india",
        "role_catalog_version": ROLE_VERSION,
        "roles": roles,
        "taxonomy": skill_catalog(),
        "source_record_count": len(postings),
        "mode": "synthetic"
        if postings and all(p["source"] == "synthetic" for p in postings)
        else "supplied",
        "count_scope": "Unexpired/unknown-expiry source ads; title-based overlapping cohorts, before exact-text grouping; not national demand",
    }


@lru_cache(maxsize=256)
def _serving_rules(text: str, language: str, version: str) -> tuple:
    """Bounded immutable, process-local evidence cache, keyed by content/version.

    Reports still read current source state and enforce expiry on every request.
    Evaluation calls the extractor directly, outside this serving-only cache.
    """
    return tuple(
        tuple(mention.items()) for mention in extract_candidate(text, language)
    )


def dashboard(
    database: Path,
    role: str = "all",
    location: str = "all",
    *,
    source: str = "all",
    work_mode: str = "all",
    level: str = "all",
    language: str = "all",
    requirement: str = "all",
    extractor: str = "baseline",
    deduplicate: bool = True,
    market: str = "all",
) -> dict:
    if role not in ("all", *ROLES) or level not in (
        "all",
        "entry",
        "senior",
        "unspecified",
    ):
        raise ValueError("unsupported role or seniority")
    if language not in ("all", "en-likely", "other-or-unknown") or requirement not in (
        "all",
        "required",
        "preferred",
        "mentioned",
        "unclear",
        "negated",
    ):
        raise ValueError("unsupported language or requirement")
    if extractor not in ("baseline", "rules"):
        raise ValueError("unsupported extractor")
    if work_mode not in ("all", "remote", "hybrid", "onsite", "unknown"):
        raise ValueError("unsupported work mode")
    snapshot = report(database, include_expired=False, include_mentions=False)
    if market not in ("all", "india"):
        raise ValueError("unsupported market")
    all_postings = [
        p for p in snapshot["postings"] if market == "all" or india_evidence(p)
    ]
    for posting in all_postings:
        posting["geography_evidence"] = india_evidence(posting)
        posting["language"] = language_hint(posting["clean_text"])
        posting["seniority"] = seniority(posting["title"])
    selected_records = [
        p
        for p in all_postings
        if (role == "all" or matches(p["title"], role))
        and (location == "all" or p["location"] == location)
        and (source == "all" or p["source"] == source)
        and (work_mode == "all" or p["work_mode"] == work_mode)
        and (level == "all" or p["seniority"] == level)
        and (language == "all" or p["language"] == language)
    ]
    # Extract only the requested cohort. A two-ad filter must not reprocess
    # hundreds of unrelated descriptions before it can return its result.
    for posting in selected_records:
        if extractor == "rules":
            posting["mentions"] = [
                dict(mention)
                for mention in _serving_rules(
                    posting["clean_text"], posting["language"], VERSION
                )
            ]
        else:
            posting["mentions"] = extract(posting["clean_text"])
            for mention in posting["mentions"]:
                mention["negated"] = False
    selected = (
        cluster(selected_records)
        if deduplicate
        else [
            dict(
                p,
                duplicate_count=0,
                cluster_members=[
                    {
                        "source": p["source"],
                        "source_id": p["source_id"],
                        "url": p["url"],
                    }
                ],
            )
            for p in selected_records
        ]
    )
    counts, pair_counts, classes = Counter(), Counter(), {}
    for posting in selected:

        def include(mention):
            if requirement == "all":
                return True
            if requirement == "negated":
                return mention.get("negated", False)
            return mention["requirement_class"] == requirement and not mention.get(
                "negated", False
            )

        posting["visible_mentions"] = [m for m in posting["mentions"] if include(m)]
        present = {m["skill"] for m in posting["visible_mentions"]}
        counts.update(present)
        pair_counts.update(combinations(sorted(present), 2))
        for skill, category in {
            (m["skill"], "negated" if m.get("negated") else m["requirement_class"])
            for m in posting["mentions"]
        }:
            classes.setdefault(skill, Counter())[category] += 1
    dates = [p["observed_at"] for p in selected]
    expiry_known = sum(p["expires_at"] is not None for p in selected_records)
    company_counts = Counter(
        canonical(p["company"])
        for p in selected
        if canonical(p["company"]) not in ("unknown", "unknown employer", "")
    )
    with connect(database) as db:
        runs = [
            dict(row)
            for row in db.execute("SELECT * FROM fetch_runs ORDER BY id DESC LIMIT 10")
        ]
        days = db.execute(
            "SELECT COUNT(DISTINCT substr(observed_at,1,10)) FROM posting_versions"
        ).fetchone()[0]
    remote_only = bool(selected_records) and all(
        p["work_mode"] == "remote" for p in selected_records
    )
    scope_note = (
        "Remote roles explicitly listing India."
        if remote_only
        else "Explicit India postings; work arrangements vary or are unspecified."
    )
    return {
        "product": "RoleRadar",
        "role_catalog_version": ROLE_VERSION,
        "role_catalog": public_catalog(),
        "role_profile": next(
            (p for p in public_catalog() if p["id"] == role),
            {"id": "all", "label": "All supported roles", "foundations": []},
        ),
        "market": market,
        "market_scope": "India: explicit country metadata required"
        if market == "india"
        else "Unrestricted internal analysis",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "synthetic"
        if all_postings and all(p["source"] == "synthetic" for p in all_postings)
        else "supplied",
        "extractor": extractor,
        "extractor_version": VERSION
        if extractor == "rules"
        else "dictionary-pilot-0.1",
        "extractor_status": "unevaluated candidate rules"
        if extractor == "rules"
        else "dictionary baseline",
        "coverage": {
            "scope_note": scope_note,
            "work_mode_counts": dict(Counter(p["work_mode"] for p in selected_records)),
            "posting_count": len(selected),
            "source_record_count": len(selected_records),
            "source_expiry_known": expiry_known,
            "source_expiry_unknown": len(selected_records) - expiry_known,
            "employer_count": len(company_counts),
            "largest_employer_share": round(
                max(company_counts.values(), default=0) / len(selected), 4
            )
            if selected and company_counts
            else None,
            "duplicates_consolidated": len(selected_records) - len(selected),
            "deduplication": "exact normalized company/title/location/text"
            if deduplicate
            else "disabled",
            "total_postings": len(all_postings),
            "source_counts": dict(Counter(p["source"] for p in selected_records)),
            "observed_from": min(dates) if dates else None,
            "observed_to": max(dates) if dates else None,
            "unknown_locations": sum(p["location"] == "unknown" for p in selected),
            "observation_days": days,
            "trend_status": "Not enabled: comparable historical cohort coverage has not been established.",
        },
        "filters": {
            "role": role,
            "location": location,
            "source": source,
            "work_mode": work_mode,
            "level": level,
            "language": language,
            "requirement": requirement,
            "extractor": extractor,
            "available_locations": sorted({p["location"] for p in all_postings}),
            "available_sources": sorted({p["source"] for p in all_postings}),
        },
        "taxonomy": skill_catalog(extractor),
        "skills": [
            {
                "skill": skill,
                "posting_count": count,
                "percentage": round(count / len(selected) * 100, 1),
                "requirement_counts": dict(classes.get(skill, {})),
            }
            for skill, count in sorted(counts.items(), key=lambda p: (-p[1], p[0]))
        ],
        "cooccurrence": [
            {"skills": list(pair), "posting_count": count}
            for pair, count in pair_counts.most_common(12)
        ],
        "postings": selected,
        "fetch_runs": runs,
        "source_attribution": [
            {"id": key, **value}
            for key, value in SOURCES.items()
            if key in {p["source"] for p in selected_records}
        ],
        "limitations": [
            "India launch: "
            + scope_note
            + " Limited source sample, not representative of Indian hiring or fresher demand. Country listing does not guarantee individual eligibility.",
            "Exact text consolidation is an estimate, not proof of unique vacancies; fuzzy candidates are never auto-merged.",
            "Role and seniority matching use titles; location labels do not establish eligibility.",
            "Role cohorts can overlap. Do not sum role counts as unique vacancies; the expanded role and skill dictionaries are not human-validated.",
            "English-likely is a heuristic, not a verified language label. English rules abstain on other languages.",
            "Rule-derived requirement labels are not human-verified. Inspect context before choosing a learning priority.",
            "The dictionary is limited; missing skills and extraction errors remain possible.",
            "Snapshot frequencies describe collected sources, not the entire market. Trend analysis is disabled.",
            "Source disappearance is not expiry. Exported reports include source text; respect applicable source terms.",
            "Known source expiry dates are enforced. Unknown expiry dates do not establish that an ad is still open.",
        ],
    }
