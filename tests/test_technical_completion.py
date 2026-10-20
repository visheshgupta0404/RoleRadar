"""Recovery and public-serving invariants using synthetic source data only."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from src.jsi.joa import collect_joa
from src.jsi.pipeline import ingest_rows, report
from src.jsi.product import _serving_rules
from src.jsi.storage import connect
from src.jsi.web import dispatch
from tests.test_joa import job, page


class TechnicalCompletionTests(unittest.TestCase):
    def setUp(self):
        _serving_rules.cache_clear()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.database = Path(self.temp.name) / "fixture.sqlite"

    def collect(self, fetcher, **kwargs):
        return collect_joa(
            self.database,
            1,
            key="synthetic-key",
            pause=lambda _: None,
            fetcher=fetcher,
            **kwargs,
        )

    def checkpoint(self):
        with connect(self.database) as db:
            return dict(
                db.execute(
                    "SELECT * FROM collection_checkpoints WHERE source='joa'"
                ).fetchone()
            )

    def test_resume_uses_private_cursor_and_exhaustion_needs_no_network(self):
        self.collect(lambda *a, **kw: page(job(), more=True, cursor="private-cursor"))
        fetch = Mock(return_value=page(job("two")))
        result = self.collect(fetch, resume=True)
        self.assertIn("cursor=private-cursor", fetch.call_args.args[0])
        self.assertTrue(result["coverage"]["resumed"])
        self.assertEqual(len(report(self.database)["postings"]), 2)
        no_network = Mock(side_effect=AssertionError("must not fetch"))
        self.assertEqual(self.collect(no_network, resume=True)["status"], "complete")
        no_network.assert_not_called()
        self.assertEqual(self.checkpoint()["exhausted"], 1)

    def test_failed_ingestion_rolls_back_rows_and_checkpoint_together(self):
        self.collect(
            lambda *a, **kw: page(job(), more=True, cursor="keep-this-position")
        )
        before = self.checkpoint()

        def fail_after_write(rows, database, *, connection):
            ingest_rows(rows, database, connection=connection)
            raise ValueError("synthetic failure before checkpoint commit")

        with patch("src.jsi.joa.ingest_rows", side_effect=fail_after_write):
            with self.assertRaises(ValueError):
                self.collect(lambda *a, **kw: page(job("rollback")), resume=True)
        self.assertEqual(len(report(self.database)["postings"]), 1)
        self.assertEqual(self.checkpoint(), before)
        with connect(self.database) as db:
            self.assertEqual(
                db.execute(
                    "SELECT status FROM fetch_runs ORDER BY id DESC LIMIT 1"
                ).fetchone()[0],
                "failed",
            )

    def test_mismatched_policy_or_missing_checkpoint_never_fetches(self):
        no_network = Mock(side_effect=AssertionError("must not fetch"))
        with self.assertRaises(ValueError):
            self.collect(no_network, resume=True)
        self.assertFalse(self.database.exists())
        self.collect(lambda *a, **kw: page(job(), more=True, cursor="position"))
        with patch("src.jsi.joa.POLICY_HASH", "changed-contract"):
            with self.assertRaises(ValueError):
                self.collect(no_network, resume=True)
        no_network.assert_not_called()

    def test_private_checkpoint_is_not_in_full_or_product_report(self):
        self.collect(
            lambda *a, **kw: page(job(), more=True, cursor="never-public-cursor")
        )
        for view in ("full", "product"):
            status, body, _ = dispatch(
                self.database, "/api/report", "extractor=rules&view=" + view
            )
            self.assertEqual(status, 200)
            self.assertNotIn(b"never-public-cursor", body)
            self.assertNotIn(b"synthetic-key", body)

    def test_product_view_preserves_counts_evidence_and_text_in_smaller_response(self):
        self.collect(lambda *a, **kw: page(job()))
        responses = {}
        for view in ("full", "product"):
            status, body, _ = dispatch(
                self.database, "/api/report", "extractor=rules&view=" + view
            )
            self.assertEqual(status, 200)
            responses[view] = (json.loads(body), body)
        full, compact = responses["full"][0], responses["product"][0]
        for key in ("coverage", "skills", "cooccurrence", "source_attribution"):
            self.assertEqual(full[key], compact[key])
        left, right = full["postings"][0], compact["postings"][0]
        self.assertEqual(left["clean_text"], right["clean_text"])
        self.assertEqual(left["content_hash"], right["content_hash"])
        self.assertIn("mentions", left)
        self.assertNotIn("mentions", right)
        self.assertEqual(
            [
                {k: v for k, v in m.items() if k != "context"}
                for m in left["visible_mentions"]
            ],
            right["visible_mentions"],
        )
        self.assertLess(len(responses["product"][1]), len(responses["full"][1]))

    def test_source_and_work_mode_filter_before_counts_and_grouping(self):
        self.collect(lambda *a, **kw: page(job()))
        for query, expected in (
            ("source=joa&work_mode=onsite", 1),
            ("source=joa&work_mode=hybrid", 0),
            ("source=himalayas&work_mode=onsite", 0),
        ):
            status, body, _ = dispatch(self.database, "/api/report", query)
            self.assertEqual(status, 200)
            data = json.loads(body)
            self.assertEqual(data["coverage"]["posting_count"], expected)
            self.assertEqual(data["market"], "india")
        for query in (
            "work_mode=imaginary",
            "view=untrusted",
            "work_mode=remote&work_mode=onsite",
        ):
            self.assertEqual(dispatch(self.database, "/api/report", query)[0], 400)

    def test_caller_owned_ingestion_rejects_implicit_transaction(self):
        with connect(self.database) as db:
            with self.assertRaises(ValueError):
                ingest_rows([], self.database, connection=db)

    def test_excluded_cohort_does_not_run_rule_extraction(self):
        self.collect(lambda *a, **kw: page(job()))
        with (
            patch("src.jsi.product.extract_candidate") as extract,
            patch("src.jsi.pipeline.extract") as baseline,
        ):
            status, body, _ = dispatch(
                self.database, "/api/report", "extractor=rules&work_mode=hybrid"
            )
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body)["coverage"]["posting_count"], 0)
            extract.assert_not_called()
            baseline.assert_not_called()

    def test_serving_cache_is_content_version_keyed_and_projection_cannot_mutate_it(
        self,
    ):
        self.collect(lambda *a, **kw: page(job()))
        from src.jsi.extraction import extract_candidate

        with patch(
            "src.jsi.product.extract_candidate", wraps=extract_candidate
        ) as extract:
            dispatch(self.database, "/api/report", "extractor=rules&view=product")
            status, body, _ = dispatch(self.database, "/api/report", "extractor=rules")
            self.assertEqual(status, 200)
            self.assertEqual(extract.call_count, 1)
            self.assertTrue(
                json.loads(body)["postings"][0]["visible_mentions"][0]["context"]
            )
            _serving_rules("Python is required.", "en-likely", "new-version")
            _serving_rules("SQL is required.", "en-likely", "new-version")
            _serving_rules("SQL is required.", "en-likely", "another-version")
            self.assertEqual(extract.call_count, 4)
