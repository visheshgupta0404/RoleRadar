"""Release invariants: migrations, expiry, country evidence and process safety."""

from src.jsi.roles import TERMS

from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from src.jsi.connectors import collect
from src.jsi.contracts import Posting
from src.jsi.locking import BusyError, exclusive
from src.jsi.pipeline import ingest_rows, report
from src.jsi.product import dashboard
from src.jsi.quality import quality
from src.jsi.storage import connect
from src.jsi.web import dispatch


def posting(**changes):
    return {
        "source": "synthetic",
        "source_id": "1",
        "title": "Data Engineer",
        "company": "Example",
        "description": "Python and SQL are required for the data team.",
        "observed_at": "2026-10-18T12:00:00Z",
        "location": "Remote, India",
        **changes,
    }


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "test.sqlite"

    def test_v2_migration_preserves_history_and_reimport_hashes(self):
        ingest_rows([posting()], self.db)
        before = report(self.db)["postings"][0]["content_hash"]
        with closing(sqlite3.connect(self.db)) as db, db:
            for column in ("expires_at", "countries_json", "work_mode"):
                db.execute("ALTER TABLE posting_versions DROP COLUMN " + column)
            db.execute("ALTER TABLE fetch_runs DROP COLUMN metrics_json")
            db.execute("PRAGMA user_version=2")
        self.assertEqual(report(self.db)["postings"][0]["content_hash"], before)
        self.assertEqual(ingest_rows([posting()], self.db)["observations_inserted"], 0)
        with connect(self.db) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM posting_versions").fetchone()[0], 1
            )

    def test_newer_schema_is_rejected_without_modification(self):
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("PRAGMA user_version=99")
        with self.assertRaises(ValueError):
            with connect(self.db):
                pass
        with closing(sqlite3.connect(self.db)) as db, db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 99)

    def test_expired_source_ads_are_retained_but_excluded_from_product(self):
        ingest_rows(
            [
                posting(expires_at="2000-01-01T00:00:00Z"),
                posting(source_id="2", expires_at="2100-01-01T00:00:00Z"),
            ],
            self.db,
        )
        self.assertEqual(report(self.db)["posting_count"], 2)
        result = dashboard(self.db, market="india")
        self.assertEqual(result["coverage"]["posting_count"], 1)
        self.assertEqual(result["postings"][0]["source_id"], "2")
        self.assertEqual(quality(self.db)["expired_records_excluded"], 1)

    def test_expiry_is_recomputed_after_the_observation(self):
        ingest_rows([posting(expires_at="2026-10-20T00:00:00Z")], self.db)
        self.assertEqual(
            report(self.db, include_expired=False, as_of="2026-10-19T00:00:00Z")[
                "posting_count"
            ],
            1,
        )
        self.assertEqual(
            report(self.db, include_expired=False, as_of="2026-10-21T00:00:00Z")[
                "posting_count"
            ],
            0,
        )

    def test_structured_country_cannot_be_overridden_by_display_label(self):
        ingest_rows(
            [
                posting(countries=["United States"]),
                posting(source_id="2", countries=["India"], work_mode="remote"),
            ],
            self.db,
        )
        result = dashboard(self.db, market="india")
        self.assertEqual(result["coverage"]["posting_count"], 1)
        self.assertEqual(
            result["postings"][0]["geography_evidence"], "source_country_metadata"
        )

    def test_metadata_is_versioned_and_late_arrival_stays_historical(self):
        ingest_rows(
            [posting(countries=["India"], expires_at="2100-01-01T00:00:00Z")], self.db
        )
        ingest_rows(
            [posting(observed_at="2026-10-17T12:00:00Z", countries=["United States"])],
            self.db,
        )
        self.assertEqual(
            dashboard(self.db, market="india")["coverage"]["posting_count"], 1
        )
        self.assertEqual(report(self.db)["postings"][0]["countries"], ["India"])

    def test_contract_rejects_invalid_metadata_and_unsafe_urls(self):
        for changes in (
            {"countries": "India"},
            {"work_mode": "anywhere"},
            {"expires_at": "2026-10-20"},
            {"url": "https://example.com/a b"},
            {"url": "https://user:pass@example.com"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                Posting.from_dict(posting(**changes))

    def test_quality_exposes_uncertainty_instead_of_a_quality_score(self):
        ingest_rows([posting()], self.db)
        result = quality(self.db)
        self.assertEqual(result["records_with_expiry"], 0)
        self.assertIn("single_source_coverage", result["warnings"])
        self.assertIn("some_source_expiry_dates_unknown", result["warnings"])
        self.assertEqual(result["ml_validation"], "human_evaluation_pending")
        self.assertEqual(dispatch(self.db, "/api/quality", "")[0], 200)

    def test_lock_blocks_collection_before_any_fetch(self):
        fetcher = Mock()
        with exclusive(self.db.with_suffix(".collect.lock")):
            with self.assertRaises(BusyError):
                collect(self.db, fetcher=fetcher)
        fetcher.assert_not_called()

    def test_unknown_employers_do_not_look_like_one_dominant_company(self):
        ingest_rows(
            [
                posting(company="Unknown employer"),
                posting(source_id="2", company="Unknown employer"),
                posting(source_id="3", company="Example"),
            ],
            self.db,
        )
        result = quality(self.db)
        self.assertEqual(result["employer_count"], 1)
        self.assertEqual(result["unknown_employer_groups"], 2)
        self.assertEqual(result["largest_employer_share"], round(1 / 3, 4))

    def test_killed_process_releases_os_lock(self):
        lock = Path(self.tmp.name) / "process.lock"
        script = "from pathlib import Path; from src.jsi.locking import exclusive; import sys;\nwith exclusive(Path(sys.argv[1])):\n print('locked',flush=True)\n sys.stdin.read()"
        process = subprocess.Popen(
            [sys.executable, "-c", script, str(lock)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=Path(__file__).parents[1],
        )
        try:
            self.assertEqual(process.stdout.readline().strip(), "locked")
            with self.assertRaises(BusyError):
                with exclusive(lock):
                    pass
        finally:
            process.terminate()
            process.communicate(timeout=5)
        with exclusive(lock):
            pass

    def test_daily_cache_prevents_duplicate_network_collection(self):
        payload = {"jobs": [], "limit": 20}
        fetcher = Mock(return_value=payload)
        with patch("src.jsi.connectors.time.sleep"):
            first = collect(self.db, fetcher=fetcher)
            second = collect(self.db, fetcher=fetcher)
        self.assertEqual(first["status"], "success")
        self.assertEqual(second["status"], "cached")
        self.assertEqual(fetcher.call_count, len(TERMS))
        self.assertEqual(first["coverage"]["pages_read"], len(TERMS))
        with connect(self.db) as db:
            db.execute(
                "UPDATE fetch_runs SET finished_at=?",
                ((datetime.now(timezone.utc) - timedelta(hours=25)).isoformat(),),
            )
            db.commit()
        with patch("src.jsi.connectors.time.sleep"):
            self.assertEqual(collect(self.db, fetcher=fetcher)["status"], "success")

    def test_live_endpoint_is_independent_of_missing_or_corrupt_database(self):
        self.assertEqual(dispatch(self.db, "/api/live", "")[0], 200)
        self.db.write_bytes(b"not a sqlite database")
        self.assertEqual(dispatch(self.db, "/api/health", "")[0], 503)
