"""Transactional local storage. SQLite is operational staging, not a warehouse."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS postings (
 source TEXT NOT NULL, source_id TEXT NOT NULL,
 first_seen TEXT NOT NULL, last_seen TEXT NOT NULL,
 PRIMARY KEY(source, source_id)
);
CREATE TABLE IF NOT EXISTS posting_versions (
 source TEXT NOT NULL, source_id TEXT NOT NULL, content_hash TEXT NOT NULL,
 observed_at TEXT NOT NULL, title TEXT NOT NULL, company TEXT NOT NULL,
 location TEXT NOT NULL, posted_at TEXT, clean_text TEXT NOT NULL,
 cleaning_version TEXT NOT NULL,
 PRIMARY KEY(source, source_id, observed_at),
 FOREIGN KEY(source, source_id) REFERENCES postings(source, source_id)
);
"""


@contextmanager
def connect(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys = ON")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, 2):
            raise ValueError(f"unsupported database schema version: {version}")
        db.executescript(SCHEMA)
        if version < 2:
            with db:
                db.execute(
                    "ALTER TABLE posting_versions ADD COLUMN url TEXT NOT NULL DEFAULT ''"
                )
                db.execute("PRAGMA user_version = 2")
        db.executescript("""
            CREATE INDEX IF NOT EXISTS version_lookup ON posting_versions(source,source_id,observed_at);
            CREATE TABLE IF NOT EXISTS fetch_runs (
                id INTEGER PRIMARY KEY, source TEXT NOT NULL, started_at TEXT NOT NULL,
                finished_at TEXT, status TEXT NOT NULL, records_received INTEGER NOT NULL DEFAULT 0,
                observations_inserted INTEGER NOT NULL DEFAULT 0, error_type TEXT, query TEXT NOT NULL
            );
        """)
        yield db
    finally:
        db.close()
