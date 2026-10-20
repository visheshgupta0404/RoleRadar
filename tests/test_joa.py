"""Synthetic source contracts and atomic recovery, not real job/ML labels."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from src.jsi.joa import collect_joa, normalize
from src.jsi.pipeline import report
from src.jsi.product import dashboard
from src.jsi.storage import connect
from src.jsi.connectors import _NoCredentialRedirect, collect

NOW = "2026-10-20T08:00:00.000000+00:00"


def job(identity="synthetic-1", **changes):
    return {
        "id": identity,
        "source": "synthetic-provider",
        "title": "Data Engineer",
        "company": "Fictional fixture employer",
        "status": "live",
        "country": "IN",
        "location": "Bengaluru",
        "description": "Synthetic example. Python and SQL required.",
        "apply_url": "https://example.com/jobs/" + identity,
        "remote": "on_site",
        "remote_inferred": False,
        "posted_at": "2026-10-19T12:00:00Z",
        "field_sources": {
            "country": "published",
            "description": "published",
            "remote": "published",
            "posted_at": "published",
        },
        **changes,
    }


def page(*jobs, more=False, cursor=None):
    return {"data": list(jobs), "has_more": more, "next_cursor": cursor}


class JoaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "india.sqlite"
        self.addCleanup(self.temp.cleanup)

    def collect(self, fetcher, budget=100):
        return collect_joa(
            self.database,
            budget,
            key="synthetic-secret",
            fetcher=fetcher,
            pause=lambda _: None,
        )

    def test_only_published_india_and_role_enter_product(self):
        original = job()
        row, reason = normalize(original, NOW)
        self.assertEqual(reason, "accepted")
        self.assertEqual(original, job())
        self.assertEqual(row["work_mode"], "onsite")
        self.assertEqual(row["countries"], ["India"])
        self.assertEqual(row["source_id"], "synthetic-provider:synthetic-1")
        self.collect(lambda *a, **kw: page(original))
        served = dashboard(self.database, market="india")
        self.assertEqual(served["coverage"]["posting_count"], 1)
        self.assertEqual(
            served["source_attribution"][0]["credit"], "Data: Job Opportunities API"
        )

    def test_foreign_unknown_inferred_closed_and_unrelated_excluded(self):
        for changes in (
            {"country": "US"},
            {"country": ""},
            {"status": "closed"},
            {"title": "Sales Manager"},
            {"field_sources": {"country": "inferred"}},
            {"field_sources": {"country": "llm_inferred"}},
        ):
            with self.subTest(changes=changes):
                self.assertIsNone(normalize(job(**changes), NOW)[0])

    def test_unknown_work_mode_and_date_only_are_not_fabricated(self):
        row, _ = normalize(job(remote_inferred=True, posted_at_precision="date"), NOW)
        self.assertEqual(row["work_mode"], "unknown")
        self.assertIsNone(row["posted_at"])
        future = job(expires_at="2026-10-19T00:00:00Z")
        future["field_sources"]["expires_at"] = "published"
        self.assertEqual(normalize(future, NOW)[1], "source_expired")

    def test_cursor_and_returned_record_budget_including_filtered_rows(self):
        calls = []

        def fetch(url, *, headers):
            calls.append((parse_qs(urlsplit(url).query), headers))
            return (
                page(job(title="Sales Manager"), more=True, cursor="opaque+/=")
                if len(calls) == 1
                else page(job("two"), more=True, cursor="next")
            )

        result = self.collect(fetch, 2)
        self.assertEqual(calls[1][0]["cursor"], ["opaque+/="])
        self.assertEqual(calls[1][0]["limit"], ["1"])
        self.assertEqual(calls[0][0]["require_fields"], ["description"])
        self.assertEqual(calls[0][0]["country_confidence"], ["high"])
        self.assertEqual(result["coverage"]["returned_records"], 2)
        self.assertEqual(result["records_received"], 1)
        self.assertTrue(result["coverage"]["more_available"])
        self.assertNotIn("synthetic-secret", json.dumps(result))
        with connect(self.database) as db:
            self.assertNotIn(
                "synthetic-secret",
                str([dict(r) for r in db.execute("SELECT * FROM fetch_runs")]),
            )

    def test_page_cap_bounds_requests_even_with_tiny_upstream_pages(self):
        count = 0
        pauses = []

        def fetch(*args, **kwargs):
            nonlocal count
            count += 1
            return page(job(str(count)), more=True, cursor=str(count))

        result = collect_joa(
            self.database, 500, key="fixture", fetcher=fetch, pause=pauses.append
        )
        self.assertEqual(count, 20)
        self.assertEqual(len(pauses), 19)
        self.assertTrue(all(delay >= 2 for delay in pauses))
        self.assertTrue(result["coverage"]["more_available"])

    def test_repeated_cursor_and_failed_pages_do_not_commit_partial_jobs(self):
        for failure in ("cursor", "network"):
            with self.subTest(failure=failure):
                count = 0

                def fetch(*args, **kwargs):
                    nonlocal count
                    count += 1
                    if count == 2 and failure == "network":
                        raise TimeoutError("synthetic failure")
                    return page(job(str(count)), more=True, cursor="same")

                with self.assertRaises((ValueError, TimeoutError)):
                    self.collect(fetch)
                self.assertEqual(report(self.database)["postings"], [])
                with connect(self.database) as db:
                    self.assertEqual(
                        db.execute(
                            "SELECT status FROM fetch_runs ORDER BY id DESC LIMIT 1"
                        ).fetchone()[0],
                        "failed",
                    )

    def test_reimport_idempotency_and_precollection_backup(self):
        def fetch(*args, **kwargs):
            return page(job())

        self.collect(fetch)
        second = self.collect(fetch)
        self.assertEqual(len(report(self.database)["postings"]), 1)
        self.assertEqual(second["backup"]["status"], "backed_up")
        self.assertEqual(
            len(list((self.database.parent / "backups").glob("*.sqlite"))), 1
        )

    def test_missing_key_and_invalid_budget_do_not_touch_database(self):
        with self.assertRaises(ValueError):
            collect(self.database, "joa")
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ValueError):
                collect_joa(self.database)
        for budget in (0, 501, True):
            with self.assertRaises(ValueError):
                collect_joa(self.database, budget, key="fixture")
        self.assertFalse(self.database.exists())

    def test_schema_and_missing_description_fail_without_rows(self):
        for payload in (
            {"data": [], "has_more": "true"},
            page(job(description="")),
            page(job(apply_url="javascript:bad")),
        ):
            with self.subTest(payload_type=type(payload).__name__):
                with self.assertRaises(ValueError):
                    self.collect(lambda *a, **kw: deepcopy(payload))
                self.assertEqual(report(self.database)["postings"], [])

    def test_authenticated_redirect_never_forwards_credential(self):
        from urllib.request import Request

        request = Request(
            "https://api.jobopportunitiesapi.org/v1/jobs",
            headers={"Authorization": "Bearer fixture"},
        )
        with self.assertRaises(HTTPError) as rejected:
            _NoCredentialRedirect().redirect_request(
                request, None, 302, "redirect", {}, "https://example.com/steal"
            )
        rejected.exception.close()
