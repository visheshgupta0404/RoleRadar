"""Operational checks, consistent backup and portable analytical exports."""

from datetime import datetime, timezone
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from .extraction import extract_candidate, language_hint, VERSION
from .pipeline import report
from .storage import connect


def health(database: Path) -> dict:
    if not database.is_file():
        return {"status": "unavailable", "reason": "database_missing"}
    with connect(database) as db:
        postings = db.execute("SELECT COUNT(*) FROM postings").fetchone()[0]
        now = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        servable = db.execute(
            """SELECT COUNT(*) FROM posting_versions v JOIN postings p
            ON v.source=p.source AND v.source_id=p.source_id AND v.observed_at=p.last_seen
            WHERE v.expires_at IS NULL OR v.expires_at > ?""",
            (now,),
        ).fetchone()[0]
        latest = db.execute("SELECT MAX(last_seen) FROM postings").fetchone()[0]
        last_run = db.execute(
            "SELECT status,finished_at,error_type FROM fetch_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
        running = db.execute(
            "SELECT COUNT(*) FROM fetch_runs WHERE status='running'"
        ).fetchone()[0]
    age = (
        (datetime.now(timezone.utc) - datetime.fromisoformat(latest)).total_seconds()
        / 3600
        if latest
        else None
    )
    return {
        "status": "ready" if servable else "empty",
        "postings": postings,
        "unexpired_or_unknown_expiry": servable,
        "latest_observation": latest,
        "age_hours": round(age, 1) if age is not None else None,
        "stale": age is not None and age > 48,
        "unfinished_runs": running,
        "latest_fetch": dict(last_run) if last_run else None,
    }


def backup(database: Path, destination: Path) -> dict:
    if (
        not database.is_file()
        or destination.exists()
        or destination.resolve() == database.resolve()
    ):
        raise ValueError("source must exist and backup must be a new file")
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive file creation prevents accidental overwrite, including races.
    with destination.open("xb"):
        pass
    with (
        closing(sqlite3.connect(database)) as source,
        closing(sqlite3.connect(destination)) as target,
    ):
        source.backup(target)
        if target.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("backup integrity check failed")
    return {"status": "backed_up", "bytes": destination.stat().st_size}


def warehouse(database: Path, destination: Path) -> dict:
    """Export typed posting/evidence tables plus a manifest into a new directory."""
    import duckdb  # Optional extra; never silently install from a running service.

    if destination.exists():
        raise ValueError("warehouse destination must be a new directory")
    snapshot = report(database)
    destination.mkdir(parents=True)
    postings, mentions = [], []
    for posting in snapshot["postings"]:
        identity = json.dumps([posting["source"], posting["source_id"]])
        postings.append(
            {
                key: posting[key]
                for key in (
                    "source",
                    "source_id",
                    "title",
                    "company",
                    "location",
                    "observed_at",
                    "posted_at",
                    "url",
                    "content_hash",
                    "expires_at",
                    "work_mode",
                    "expiry_status",
                )
            }
        )
        postings[-1]["countries_json"] = json.dumps(posting["countries"])
        for mention in extract_candidate(
            posting["clean_text"], language_hint(posting["clean_text"])
        ):
            mentions.append(
                {
                    "posting_key": identity,
                    "source": posting["source"],
                    "source_id": posting["source_id"],
                    "observed_at": posting["observed_at"],
                    "skill": mention["skill"],
                    "start_offset": mention["start"],
                    "end_offset": mention["end"],
                    "requirement_class": mention["requirement_class"],
                    "negated": mention["negated"],
                    "evidence": mention["evidence"],
                    "extractor_version": VERSION,
                }
            )
    # Explicit typed tables support empty results and avoid JSON type inference ambiguity.
    with duckdb.connect(str(destination / "analytics.duckdb")) as db:
        db.execute(
            "CREATE TABLE postings(source VARCHAR,source_id VARCHAR,title VARCHAR,company VARCHAR,location VARCHAR,observed_at TIMESTAMPTZ,posted_at TIMESTAMPTZ,url VARCHAR,content_hash VARCHAR,expires_at TIMESTAMPTZ,work_mode VARCHAR,expiry_status VARCHAR,countries_json VARCHAR)"
        )
        db.execute(
            "CREATE TABLE skill_mentions(posting_key VARCHAR,source VARCHAR,source_id VARCHAR,observed_at TIMESTAMPTZ,skill VARCHAR,start_offset INTEGER,end_offset INTEGER,requirement_class VARCHAR,negated BOOLEAN,evidence VARCHAR,extractor_version VARCHAR)"
        )
        if postings:
            db.executemany(
                "INSERT INTO postings VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [list(row.values()) for row in postings],
            )
        if mentions:
            db.executemany(
                "INSERT INTO skill_mentions VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                [list(row.values()) for row in mentions],
            )
        db.execute("""CREATE VIEW skill_frequency_by_source AS
            SELECT source,skill,COUNT(DISTINCT posting_key) AS posting_count
            FROM skill_mentions GROUP BY source,skill""")
        for name in ("postings", "skill_mentions"):
            # Targets are generated by us, escaped as SQL literals rather than interpolated identifiers.
            target = str(destination / f"{name}.parquet").replace("'", "''")
            db.execute(f"COPY {name} TO '{target}' (FORMAT PARQUET)")
    manifest = {
        "schema_version": 2,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "postings": len(postings),
        "skill_mentions": len(mentions),
        "extractor": VERSION,
        "scope": "latest source postings; not deduplicated; rule labels unvalidated",
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest
