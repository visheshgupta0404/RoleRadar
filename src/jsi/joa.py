"""Budgeted, explicitly India-scoped collection from Job Opportunities API."""

from datetime import datetime, timezone
import hashlib
import json
import os
import time
from urllib.error import HTTPError
from pathlib import Path
from urllib.parse import urlencode

from .connectors import RELEVANT, SOURCES, fetch_json, _posted
from .locking import exclusive
from .operations import backup
from .pipeline import ingest_rows
from .storage import connect

QUERY = '"data engineer" OR "data engineering" OR "machine learning engineer" OR "ML engineer" OR "AI engineer"'
POLICY_HASH = hashlib.sha256(
    (QUERY + "|IN|description|high|published-country-description|v1").encode()
).hexdigest()


def normalize(row: dict, observed_at: str) -> tuple[dict | None, str]:
    if not isinstance(row, dict):
        raise ValueError("invalid JOA job object")
    if row.get("status") != "live":
        return None, "not_live"
    provenance = row.get("field_sources")
    if not isinstance(provenance, dict):
        return None, "missing_field_provenance"
    if row.get("country") != "IN" or provenance.get("country") != "published":
        return None, "country_not_explicit_india"
    title = row.get("title")
    if not isinstance(title, str) or not RELEVANT.search(title):
        return None, "outside_role_cohort"
    description = row.get("description")
    if provenance.get("description") != "published":
        return None, "description_not_source_published"
    if not isinstance(description, str) or not description.strip():
        raise ValueError("relevant JOA job missing description")
    if not all(
        isinstance(row.get(k), str) and row[k].strip()
        for k in ("id", "source", "company", "apply_url")
    ):
        raise ValueError("relevant JOA job missing identity or source link")
    expiry = (
        _posted(row.get("expires_at"))
        if provenance.get("expires_at") == "published"
        else None
    )
    if expiry and expiry <= observed_at:
        return None, "source_expired"
    work_mode = "unknown"
    if provenance.get("remote") == "published" and row.get("remote_inferred") is False:
        work_mode = {"remote": "remote", "hybrid": "hybrid", "on_site": "onsite"}.get(
            row.get("remote"), "unknown"
        )
    location = row.get("location") or row.get("city") or "India"
    if not isinstance(location, str):
        raise ValueError("invalid JOA location")
    if not location.rstrip().casefold().endswith("india"):
        location += ", India"
    return {
        "source": "joa",
        "source_id": row["source"] + ":" + row["id"],
        "title": title,
        "company": row["company"],
        "description": description,
        "location": location,
        "countries": ["India"],
        "work_mode": work_mode,
        "observed_at": observed_at,
        "posted_at": _posted(row.get("posted_at"))
        if provenance.get("posted_at") == "published"
        and row.get("posted_at_precision") != "date"
        else None,
        "expires_at": expiry,
        "url": row["apply_url"],
    }, "accepted"


def collect_joa(
    database: Path,
    max_records: int = 100,
    *,
    key: str | None = None,
    fetcher=fetch_json,
    pause=time.sleep,
    resume: bool = False,
) -> dict:
    if type(max_records) is not int or not 1 <= max_records <= 500:
        raise ValueError("JOA record budget must be 1–500")
    if type(resume) is not bool:
        raise ValueError("resume must be a boolean")
    token = key if key is not None else os.environ.get("JOA_API_KEY", "")
    if (
        not isinstance(token, str)
        or not token.strip()
        or any(c.isspace() for c in token)
    ):
        raise ValueError("set JOA_API_KEY locally before collecting")
    with exclusive(database.with_suffix(".collect.lock")):
        started = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        backup_result = (
            backup(
                database,
                database.parent
                / "backups"
                / (
                    "before-joa-"
                    + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
                    + ".sqlite"
                ),
            )
            if database.is_file()
            else None
        )
        if resume and not database.is_file():
            raise ValueError("no database checkpoint to resume")
        cursor = None
        if resume:
            with connect(database) as db:
                checkpoint = db.execute(
                    "SELECT * FROM collection_checkpoints WHERE source='joa'"
                ).fetchone()
            if not checkpoint or checkpoint["policy_hash"] != POLICY_HASH:
                raise ValueError(
                    "no matching checkpoint; start a new bounded collection"
                )
            if checkpoint["exhausted"]:
                return {
                    "source": "joa",
                    "status": "complete",
                    "fetched": False,
                    "reason": "checkpoint_exhausted",
                }
            cursor = checkpoint["cursor"]
            if not isinstance(cursor, str) or not cursor or len(cursor) > 8192:
                raise ValueError("invalid saved checkpoint")
        with connect(database) as db, db:
            run_id = db.execute(
                "INSERT INTO fetch_runs(source,started_at,status,query) VALUES('joa',?,'running',?)",
                (started, QUERY),
            ).lastrowid
        rows, seen, cursors = {}, set(), {cursor} if cursor else set()
        metrics = {
            "record_budget": max_records,
            "returned_records": 0,
            "pages_read": 0,
            "rejected": {},
            "bounded_sample": True,
            "resumed": resume,
        }
        try:
            while (
                metrics["returned_records"] < max_records and metrics["pages_read"] < 20
            ):
                if metrics["pages_read"]:
                    pause(2.1)  # Free Explore permits 30 requests per minute.
                params = {
                    "q": QUERY,
                    "country": "IN",
                    "require_fields": "description",
                    "country_confidence": "high",
                    "has_description": "true",
                    "include_description": "true",
                    "status": "live",
                    "limit": min(25, max_records - metrics["returned_records"]),
                }
                if cursor:
                    params["cursor"] = cursor
                payload = fetcher(
                    SOURCES["joa"]["url"] + "?" + urlencode(params),
                    headers={"Authorization": "Bearer " + token},
                )
                if (
                    not isinstance(payload, dict)
                    or not isinstance(payload.get("data"), list)
                    or type(payload.get("has_more")) is not bool
                ):
                    raise ValueError("JOA page schema changed")
                page = payload["data"]
                if len(page) > params["limit"]:
                    raise ValueError("JOA response exceeded requested record budget")
                metrics["returned_records"] += len(page)
                metrics["pages_read"] += 1
                for item in page:
                    row, reason = normalize(item, started)
                    if not row:
                        metrics["rejected"][reason] = (
                            metrics["rejected"].get(reason, 0) + 1
                        )
                        continue
                    identity = row["source_id"]
                    if identity in seen and rows[identity] != row:
                        raise ValueError(
                            "JOA posting changed within paginated snapshot"
                        )
                    seen.add(identity)
                    rows[identity] = row
                if not payload["has_more"]:
                    break
                cursor = payload.get("next_cursor")
                if (
                    not page
                    or not isinstance(cursor, str)
                    or not cursor
                    or cursor in cursors
                    or len(cursor) > 8192
                ):
                    raise ValueError("invalid or repeated JOA pagination cursor")
                cursors.add(cursor)
            metrics["unique_eligible_records"] = len(rows)
            metrics["more_available"] = payload["has_more"]
            with connect(database) as db, db:
                db.execute("BEGIN IMMEDIATE")
                result = (
                    ingest_rows(list(rows.values()), database, connection=db)
                    if rows
                    else {"records_received": 0, "observations_inserted": 0}
                )
                db.execute(
                    """INSERT INTO collection_checkpoints VALUES ('joa',?,?,?,?,?)
                    ON CONFLICT(source) DO UPDATE SET policy_hash=excluded.policy_hash,
                    cursor=excluded.cursor,exhausted=excluded.exhausted,
                    updated_at=excluded.updated_at,run_id=excluded.run_id""",
                    (
                        POLICY_HASH,
                        cursor if payload["has_more"] else None,
                        int(not payload["has_more"]),
                        started,
                        run_id,
                    ),
                )
                db.execute(
                    "UPDATE fetch_runs SET finished_at=?,status='success',records_received=?,observations_inserted=?,metrics_json=? WHERE id=?",
                    (
                        datetime.now(timezone.utc).isoformat(),
                        result["records_received"],
                        result["observations_inserted"],
                        json.dumps(metrics),
                        run_id,
                    ),
                )
            return {
                "source": "joa",
                "status": "success",
                "run_id": run_id,
                "coverage": metrics,
                "backup": backup_result,
                **result,
            }
        except Exception as exc:
            if isinstance(exc, HTTPError):
                metrics["http_status"] = exc.code
            with connect(database) as db, db:
                db.execute(
                    "UPDATE fetch_runs SET finished_at=?,status='failed',error_type=?,metrics_json=? WHERE id=?",
                    (
                        datetime.now(timezone.utc).isoformat(),
                        type(exc).__name__,
                        json.dumps(metrics),
                        run_id,
                    ),
                )
            raise
