"""Run a non-destructive local restore/warehouse drill; never fetch or label data."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3

from jsi.operations import backup, health, warehouse
from jsi.pipeline import report
from jsi.storage import connect
from jsi.web import dispatch


def fingerprint(database):
    with closing(sqlite3.connect(database)) as db:
        tables = [
            (name, db.execute(f"SELECT * FROM {name} ORDER BY 1,2").fetchall())
            for name in ("postings", "posting_versions", "fetch_runs")
        ]
    return hashlib.sha256(json.dumps(tables, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error("database must exist")
    args.output.mkdir(parents=True, exist_ok=False)
    before = fingerprint(args.database)
    # Preserve an unmigrated backup before opening the application's connection.
    backup(args.database, args.output / "before.sqlite")
    with connect(args.database) as db:
        schema = db.execute("PRAGMA user_version").fetchone()[0]
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("database integrity check failed")
    if fingerprint(args.database) != before:
        raise ValueError("migration changed posting/version/fetch history")
    backup(args.database, args.output / "backup.sqlite")
    restored = args.output / "restored.sqlite"
    shutil.copyfile(args.output / "backup.sqlite", restored)
    if fingerprint(restored) != before:
        raise ValueError("restore history mismatch")
    source = report(args.database)
    if source != report(restored):
        raise ValueError("restored report mismatch")
    manifest = warehouse(restored, args.output / "warehouse")
    import duckdb

    by_key = {(p["source"], p["source_id"]): p for p in source["postings"]}
    with duckdb.connect(str(args.output / "warehouse/analytics.duckdb")) as db:
        for name, expected in (
            ("postings", manifest["postings"]),
            ("skill_mentions", manifest["skill_mentions"]),
        ):
            path = str(args.output / "warehouse" / f"{name}.parquet")
            if (
                db.execute("SELECT COUNT(*) FROM read_parquet(?)", [path]).fetchone()[0]
                != expected
            ):
                raise ValueError("Parquet row count mismatch")
        for source_id, posting_id, start, end, evidence in db.execute(
            "SELECT source,source_id,start_offset,end_offset,evidence FROM skill_mentions"
        ).fetchall():
            if by_key[(source_id, posting_id)]["clean_text"][start:end] != evidence:
                raise ValueError("warehouse evidence offset mismatch")
    sizes = {}
    for view in ("full", "product"):
        status, body, _ = dispatch(
            restored, "/api/report", "role=all&extractor=rules&view=" + view
        )
        if status != 200:
            raise ValueError("restored public report failed")
        sizes[view] = len(body)
    evidence = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "schema_version": schema,
        "history_preserved": True,
        "restore_report_equal": True,
        "health": health(restored),
        "latest_source_records": len(by_key),
        "sources": dict(Counter(p["source"] for p in by_key.values())),
        "warehouse": manifest,
        "all_warehouse_evidence_spans_verified": True,
        "report_bytes": sizes,
        "scope": "local software/data recovery evidence; no human labels or ML accuracy",
    }
    (args.output / "verification.json").write_text(
        json.dumps(evidence, indent=2), encoding="utf-8"
    )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
