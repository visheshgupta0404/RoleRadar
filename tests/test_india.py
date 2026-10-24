"""India scope must hold at ingestion and at the public API boundary."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.jsi.connectors import collect, normalize
from src.jsi.geography import is_india_location
from src.jsi.pipeline import ingest_rows, report
from src.jsi.product import dashboard
from src.jsi.web import dispatch
from src.jsi.roles import TERMS

OBSERVED = "2026-10-18T12:00:00+00:00"


def job(**changes):
    return {
        "guid": "https://himalayas.app/companies/example/jobs/data-engineer",
        "title": "Data Engineer",
        "companyName": "Example",
        "description": "<p>We require Python and SQL for our data team.</p>",
        "locationRestrictions": ["India"],
        "timezoneRestrictions": [5.5],
        "pubDate": 1792314232,
        "expiryDate": 1800000000,
        **changes,
    }


class IndiaTests(unittest.TestCase):
    def test_country_is_explicit_not_inferred_from_mentions(self):
        for location in ("India", "Remote, India", "Bengaluru, India"):
            self.assertTrue(is_india_location(location))
        for location in (
            "Indiana, USA",
            "Remote",
            "Worldwide",
            "Asia",
            "India, USA",
            "Bengaluru",
            "Sweden",
        ):
            self.assertFalse(is_india_location(location))

    def test_source_restrictions_expiry_and_timezone(self):
        for changes in (
            {"locationRestrictions": []},
            {"locationRestrictions": ["United States"]},
            {"locationRestrictions": ["APAC"]},
            {"timezoneRestrictions": [-5]},
            {"expiryDate": 1},
            {"title": "Accountant"},
        ):
            self.assertEqual(
                normalize("himalayas", {"jobs": [job(**changes)]}, OBSERVED), []
            )
        row = normalize(
            "himalayas",
            {"jobs": [job(locationRestrictions=["India", "Germany"])]},
            OBSERVED,
        )[0]
        self.assertEqual(row["location"], "Remote, India")
        self.assertIn("<p>", row["description"])
        self.assertTrue(row["posted_at"].endswith("+00:00"))

    def test_missing_description_never_uses_excerpt(self):
        with self.assertRaises(ValueError):
            normalize(
                "himalayas", {"jobs": [job(description="", excerpt="Python")]}, OBSERVED
            )

    def test_india_scope_cannot_be_disabled_through_http_query(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "test.sqlite"
            india = normalize("himalayas", {"jobs": [job()]}, OBSERVED)[0]
            overseas = dict(
                india,
                source="legacy",
                source_id="overseas",
                location="Stockholm, Sweden",
                countries=["Sweden"],
            )
            unknown = dict(
                india,
                source="legacy",
                source_id="unknown",
                location="Remote",
                countries=[],
            )
            ingest_rows([india, overseas, unknown], db)
            result = dashboard(db, market="india")
            self.assertEqual(result["coverage"]["posting_count"], 1)
            self.assertEqual(
                result["filters"]["available_locations"], ["Remote, India"]
            )
            status, body, _ = dispatch(db, "/api/report", "")
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body)["market"], "india")
            self.assertEqual(json.loads(body)["coverage"]["posting_count"], 1)
            self.assertEqual(dispatch(db, "/api/report", "market=all")[0], 400)

    def test_collection_uses_country_filter_and_deduplicates_query_overlap(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "test.sqlite"
            urls = []

            def fetch(url):
                urls.append(url)
                return {"jobs": [job()], "limit": 20}

            with patch("src.jsi.connectors.time.sleep"):
                result = collect(db, "himalayas", 2, fetch)
            self.assertEqual(result["records_received"], 1)
            self.assertEqual(len(urls), len(TERMS))
            self.assertTrue(
                all("country=IN" in u and "exclude_worldwide=true" in u for u in urls)
            )
            self.assertEqual(report(db)["posting_count"], 1)


if __name__ == "__main__":
    unittest.main()
