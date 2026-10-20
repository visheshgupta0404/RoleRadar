import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest

from src.jsi.pipeline import ingest
from src.jsi.product import dashboard
from src.jsi.web import create_server
from src.jsi.extraction import SKILL_CATEGORY, SKILL_GROUPS, TAXONOMY, extract_candidate


class ProductTests(unittest.TestCase):
    def test_catalog_categories_are_complete_and_distinct(self):
        grouped = [
            skill for skills in SKILL_GROUPS.values() for skill in skills.split()
        ]
        self.assertEqual(len(grouped), len(set(grouped)))
        self.assertEqual(set(grouped), set(TAXONOMY))
        self.assertEqual(SKILL_CATEGORY["sql"], "Query languages")
        self.assertEqual(SKILL_CATEGORY["postgresql"], "Databases & storage")
        self.assertEqual(SKILL_CATEGORY["pytorch"], "Libraries & frameworks")

    def test_c_family_mentions_do_not_overlap(self):
        text = r"Required: C, C++, C# and Python. Not abc, c, C:\data or Objective-C++."
        mentions = extract_candidate(text)
        self.assertEqual(
            [(m["skill"], m["evidence"]) for m in mentions],
            [
                ("c", "C"),
                ("cpp", "C++"),
                ("csharp", "C#"),
                ("python", "Python"),
                ("cpp", "C++"),
            ],
        )
        self.assertFalse(extract_candidate("C++17 C#12 csharp cpp"))
        self.assertFalse(extract_candidate(r"C:\data C:/data"))
        self.assertEqual([m["skill"] for m in extract_candidate("C/C++")], ["c", "cpp"])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "product.sqlite"
        ingest(Path(__file__).parents[1] / "src/jsi/fixtures/demo.json", self.db)

    def test_role_and_location_keep_cohorts_separate(self):
        result = dashboard(self.db, "data", "Bengaluru, India")
        self.assertEqual(result["coverage"]["posting_count"], 2)
        self.assertEqual(result["mode"], "synthetic")
        self.assertEqual(dashboard(self.db, "ml")["coverage"]["posting_count"], 2)
        self.assertEqual(dashboard(self.db, "data")["coverage"]["posting_count"], 6)

    def test_served_catalog_supports_category_and_alias_search(self):
        for extractor in ("rules", "baseline"):
            catalog = dashboard(self.db, extractor=extractor)["taxonomy"]
            for skill in catalog:
                self.assertIn(skill["category"], SKILL_GROUPS)
                self.assertIn(skill["label"], skill["aliases"])

    def test_empty_cohort_and_invalid_role(self):
        result = dashboard(self.db, "data", "nonexistent")
        self.assertEqual(result["skills"], [])
        self.assertEqual(result["coverage"]["posting_count"], 0)
        with self.assertRaises(ValueError):
            dashboard(self.db, "not-a-role")

    def test_evidence_offsets_match_served_text(self):
        for posting in dashboard(self.db)["postings"]:
            for mention in posting["mentions"]:
                self.assertEqual(
                    posting["clean_text"][mention["start"] : mention["end"]],
                    mention["evidence"],
                )
                self.assertEqual(mention["requirement_class"], "unclear")

    def test_http_routes_and_host_protection(self):
        server = create_server(self.db, 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            conn = http.client.HTTPConnection(
                "127.0.0.1", server.server_port, timeout=5
            )
            for path in (
                "/",
                "/profile",
                "/report?role=ml&level=entry",
                "/skills",
                "/jobs?role=data&skill=python",
                "/about",
                "/app.js",
                "/navigation.js",
                "/exports.js",
                "/flow.js",
                "/flow.css",
                "/insights.js",
                "/style.css",
                "/roleradar-logo.svg",
                "/api/report?role=data",
            ):
                conn.request("GET", path)
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(response.getheader("Cache-Control"), "no-store")
                body = response.read()
                if path.startswith("/api"):
                    self.assertEqual(json.loads(body)["coverage"]["posting_count"], 6)
            for path, expected in (
                ("/../AGENTS.md", 404),
                ("/not-a-page", 404),
                ("/report/not-a-page", 404),
                ("/api/report?role=bad", 400),
            ):
                conn.request("GET", path)
                response = conn.getresponse()
                self.assertEqual(response.status, expected)
                response.read()
            conn.request("GET", "/api/report", headers={"Host": "untrusted.example"})
            response = conn.getresponse()
            self.assertEqual(response.status, 403)
            response.read()
            conn.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
