"""Atomic import and evidence-backed snapshot reporting."""

from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .baseline import extract
from .contracts import Posting
from .normalization import CLEANING_VERSION, clean_description
from .storage import connect


def ingest(input_path: Path, database: Path) -> dict:
    """Import an explicitly supplied, permitted JSON list; all-or-nothing."""
    if input_path.stat().st_size > 10_000_000:
        raise ValueError("input exceeds 10 MB limit")
    rows = json.loads(input_path.read_text(encoding="utf-8-sig"))
    return ingest_rows(rows, database)


def ingest_rows(rows: list, database: Path, *, connection=None) -> dict:
    """Validate a batch; an optional caller-owned transaction includes checkpoints."""
    if connection is not None and not connection.in_transaction:
        raise ValueError("caller-owned ingestion needs an active transaction")
    if not isinstance(rows, list) or not rows:
        raise ValueError("input must be a nonempty JSON list")
    prepared = []
    for index, row in enumerate(rows):
        try:
            posting = Posting.from_dict(row)
            text = clean_description(posting.description)
            if not text:
                raise ValueError("description has no visible text")
            content = {
                **asdict(posting),
                "description": text,
                "cleaning_version": CLEANING_VERSION,
            }
            content.pop("observed_at")
            if not content.get("url"):
                content.pop("url", None)  # Preserve hashes of pre-URL imports.
            for key, default in (
                ("expires_at", None),
                ("countries", ()),
                ("work_mode", "unknown"),
            ):
                if content.get(key) == default:
                    content.pop(
                        key, None
                    )  # Legacy reimports retain their content hashes.
            digest = hashlib.sha256(
                json.dumps(content, sort_keys=True).encode()
            ).hexdigest()
            prepared.append((posting, text, digest))
        except ValueError as exc:
            raise ValueError(f"record {index}: {exc}") from exc
    inserted = 0
    with (
        connect(database) if connection is None else nullcontext(connection) as db,
        db if connection is None else nullcontext(),
    ):
        for posting, text, digest in prepared:
            # One observation time cannot claim two different versions.
            existing = db.execute(
                "SELECT content_hash FROM posting_versions WHERE source=? AND source_id=? AND observed_at=?",
                (posting.source, posting.source_id, posting.observed_at),
            ).fetchone()
            if existing and existing["content_hash"] != digest:
                raise ValueError("conflicting content for the same posting observation")
            db.execute(
                """INSERT INTO postings VALUES (?, ?, ?, ?)
                ON CONFLICT(source,source_id) DO UPDATE SET
                first_seen=MIN(first_seen,excluded.first_seen),
                last_seen=MAX(last_seen,excluded.last_seen)""",
                (
                    posting.source,
                    posting.source_id,
                    posting.observed_at,
                    posting.observed_at,
                ),
            )
            cursor = db.execute(
                """INSERT OR IGNORE INTO posting_versions
                (source,source_id,content_hash,observed_at,title,company,location,posted_at,clean_text,cleaning_version,url,expires_at,countries_json,work_mode)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    posting.source,
                    posting.source_id,
                    digest,
                    posting.observed_at,
                    posting.title,
                    posting.company,
                    posting.location,
                    posting.posted_at,
                    text,
                    CLEANING_VERSION,
                    posting.url,
                    posting.expires_at,
                    json.dumps(posting.countries),
                    posting.work_mode,
                ),
            )
            inserted += cursor.rowcount
    return {"records_received": len(prepared), "observations_inserted": inserted}


def report(
    database: Path,
    *,
    include_expired: bool = True,
    as_of: str | None = None,
    include_mentions: bool = True,
) -> dict:
    """Latest source snapshot; callers doing cohort extraction can omit baseline work."""
    if not database.is_file():
        raise ValueError("database does not exist; import postings first")
    with connect(database) as db:
        rows = db.execute("""SELECT v.* FROM posting_versions v JOIN postings p
            ON v.source=p.source AND v.source_id=p.source_id AND v.observed_at=p.last_seen
            ORDER BY v.source,v.source_id""").fetchall()
    now = (
        datetime.fromisoformat(as_of.replace("Z", "+00:00"))
        if as_of
        else datetime.now(timezone.utc)
    )
    if now.tzinfo is None:
        raise ValueError("as_of requires a timezone")
    counts: Counter = Counter()
    evidence = []
    for row in rows:
        expired = bool(
            row["expires_at"] and datetime.fromisoformat(row["expires_at"]) <= now
        )
        if expired and not include_expired:
            continue
        mentions = extract(row["clean_text"]) if include_mentions else []
        counts.update({mention["skill"] for mention in mentions})
        evidence.append(
            {
                "source": row["source"],
                "source_id": row["source_id"],
                "title": row["title"],
                "company": row["company"],
                "location": row["location"],
                "observed_at": row["observed_at"],
                "url": row["url"],
                "posted_at": row["posted_at"],
                "expires_at": row["expires_at"],
                "expiry_status": "expired_by_source_date"
                if expired
                else "within_source_expiry"
                if row["expires_at"]
                else "unknown",
                "countries": json.loads(row["countries_json"]),
                "work_mode": row["work_mode"],
                "content_hash": row["content_hash"],
                "cleaning_version": row["cleaning_version"],
                "clean_text": row["clean_text"],
                "mentions": mentions,
            }
        )
    return {
        "scope": "latest observation per source posting; no cross-source deduplication or role filtering",
        "posting_count": len(evidence),
        "source_counts": dict(Counter(p["source"] for p in evidence)),
        "skills": [
            {
                "skill": skill,
                "posting_count": count,
                "percentage": round(100 * count / len(evidence), 2),
            }
            for skill, count in sorted(
                counts.items(), key=lambda item: (-item[1], item[0])
            )
        ],
        "limitations": [
            "Mentions are not verified requirements; classification remains unclear.",
            "No human evaluation, market representativeness, or verified duplicate clusters.",
            "Offsets refer to cleaned text; synthetic inputs do not demonstrate market demand.",
        ],
        "postings": evidence,
    }
