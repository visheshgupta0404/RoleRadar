import json
from pathlib import Path
import tempfile
import unittest

from src.jsi.pipeline import ingest, report
from src.jsi.storage import connect


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / "test.sqlite"
        self.input = self.root / "input.json"

    def write(self, rows):
        self.input.write_text(json.dumps(rows), encoding="utf-8")

    def row(self, **changes):
        return {
            "source": "synthetic",
            "source_id": "1",
            "title": "Data Engineer",
            "company": "Example",
            "description": "<p>Python Python SQL</p>",
            "observed_at": "2026-10-18T10:00:00Z",
            **changes,
        }

    def test_rerun_and_posting_level_count(self):
        self.write([self.row()])
        self.assertEqual(ingest(self.input, self.db)["observations_inserted"], 1)
        self.assertEqual(ingest(self.input, self.db)["observations_inserted"], 0)
        result = report(self.db)
        self.assertEqual(result["posting_count"], 1)
        self.assertEqual(
            {s["skill"]: s["posting_count"] for s in result["skills"]},
            {"python": 1, "sql": 1},
        )

    def test_late_arrival_does_not_replace_newer_version(self):
        self.write(
            [
                self.row(description="Docker", observed_at="2026-10-19T10:00:00Z"),
                self.row(),
            ]
        )
        ingest(self.input, self.db)
        self.assertEqual([s["skill"] for s in report(self.db)["skills"]], ["docker"])
        with connect(self.db) as db:
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM posting_versions").fetchone()[0], 2
            )

    def test_conflict_rolls_back_entire_batch(self):
        self.write([self.row()])
        ingest(self.input, self.db)
        self.write([self.row(source_id="2"), self.row(description="Docker")])
        with self.assertRaises(ValueError):
            ingest(self.input, self.db)
        self.assertEqual(report(self.db)["posting_count"], 1)

    def test_invalid_row_has_no_partial_import(self):
        self.write([self.row(), self.row(observed_at="2026-10-18T10:00:00")])
        with self.assertRaisesRegex(ValueError, "timezone"):
            ingest(self.input, self.db)
        self.assertFalse(self.db.exists())

    def test_cleaning_and_evidence(self):
        self.write(
            [self.row(description="<script>Docker</script><p>Python &amp; SQL</p>")]
        )
        ingest(self.input, self.db)
        result = report(self.db)
        with connect(self.db) as db:
            text = db.execute("SELECT clean_text FROM posting_versions").fetchone()[0]
        self.assertNotIn("Docker", text)
        for mention in result["postings"][0]["mentions"]:
            self.assertEqual(
                text[mention["start"] : mention["end"]], mention["evidence"]
            )

    def test_missing_database_is_not_silently_created(self):
        with self.assertRaises(ValueError):
            report(self.db)
        self.assertFalse(self.db.exists())

    def test_subsecond_order_and_timezone_normalization(self):
        self.write(
            [
                self.row(description="Docker", observed_at="2026-10-18T10:00:00.100Z"),
                self.row(observed_at="2026-10-18T15:30:00+05:30"),
            ]
        )
        ingest(self.input, self.db)
        self.assertEqual(report(self.db)["skills"][0]["skill"], "docker")
