"""Role expansion contracts; synthetic fixtures are never market/accuracy evidence."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.jsi.connectors import normalize
from src.jsi.extraction import TAXONOMY, extract_candidate
from src.jsi.pipeline import ingest_rows
from src.jsi.product import catalog_metadata, dashboard
from src.jsi.roles import CATALOG, TERMS, matches
from src.jsi.web import dispatch
from tests.test_india import job, OBSERVED


EXAMPLES = {
    "data": "Senior Data Engineer",
    "ml": "Machine Learning Engineer",
    "analyst": "BI Analyst",
    "scientist": "Data Scientist",
    "analytics": "Analytics Engineer",
    "backend": "Senior Back-end Developer",
    "frontend": "Software Engineer - Frontend",
    "fullstack": "Full-Stack Developer",
    "software": "Software Engineer",
    "devops": "Site Reliability Engineer",
    "qa": "QA Automation Engineer",
    "mobile": "iOS Developer",
    "security": "Application Security Engineer",
}


class RoleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "roles.sqlite"

    def seed(self):
        jobs = [
            job(guid=f"https://example.test/{key}", title=title)
            for key, title in EXAMPLES.items()
        ]
        ingest_rows(normalize("himalayas", {"jobs": jobs}, OBSERVED), self.db)

    def test_every_role_has_retrieval_and_valid_skill_foundations(self):
        self.assertEqual({r["id"] for r in CATALOG}, set(EXAMPLES))
        self.assertEqual(len(TERMS), len(set(TERMS)))
        for role in CATALOG:
            self.assertTrue(role["terms"])
            self.assertTrue(set(role["foundations"]) <= set(TAXONOMY))
            self.assertTrue(matches(EXAMPLES[role["id"]], role["id"]))

    def test_unrelated_titles_do_not_become_software_roles(self):
        for title in (
            "Sales Executive",
            "Security Guard",
            "Front Office Assistant",
            "ML Sales Manager",
            "Mobile Phone Sales",
            "Hardware Test Engineer",
        ):
            self.assertFalse(matches(title), title)
        self.assertFalse(matches("Backend Engineer", "frontend"))
        self.assertFalse(matches("Data Analyst", "scientist"))

    def test_expanded_sources_still_require_explicit_india(self):
        rows = normalize(
            "himalayas",
            {
                "jobs": [
                    job(title="Frontend Developer"),
                    job(
                        title="Backend Developer",
                        locationRestrictions=["United States"],
                    ),
                    job(title="Security Engineer", locationRestrictions=[]),
                ]
            },
            OBSERVED,
        )
        self.assertEqual([r["title"] for r in rows], ["Frontend Developer"])

    def test_catalog_is_lightweight_scoped_and_never_returns_descriptions(self):
        self.seed()
        with patch(
            "src.jsi.pipeline.extract", side_effect=AssertionError("no extraction")
        ):
            data = catalog_metadata(self.db)
        self.assertEqual(data["market"], "india")
        self.assertEqual(data["source_record_count"], len(EXAMPLES))
        self.assertNotIn("postings", data)
        self.assertEqual(
            next(r for r in data["roles"] if r["id"] == "backend")[
                "source_record_count"
            ],
            1,
        )

    def test_full_reports_keep_expanded_role_and_original_text(self):
        self.seed()
        for role in EXAMPLES:
            data = dashboard(self.db, role, market="india", extractor="rules")
            self.assertGreaterEqual(data["coverage"]["posting_count"], 1)
            self.assertEqual(data["role_profile"]["id"], role)
            self.assertTrue(all(matches(p["title"], role) for p in data["postings"]))
            self.assertTrue(all(p["clean_text"] for p in data["postings"]))

    def test_catalog_and_script_endpoint_agree_and_unknown_role_rejected(self):
        self.seed()
        status, body, _ = dispatch(self.db, "/api/catalog", "")
        self.assertEqual(status, 200)
        roles = json.loads(body)["roles"]
        status, script, _ = dispatch(self.db, "/roles.js", "")
        self.assertEqual(status, 200)
        public = json.loads(script.decode().split("=", 1)[1].rstrip(";"))
        self.assertEqual([r["id"] for r in roles], [r["id"] for r in public])
        self.assertEqual(dispatch(self.db, "/api/report", "role=madeup")[0], 400)

    def test_new_taxonomy_has_exact_evidence_and_distinguishes_react_native(self):
        text = "Required: HTML5, CSS3, React, Node.js, Playwright and React Native. SQL is optional."
        mentions = extract_candidate(text)
        for m in mentions:
            self.assertEqual(text[m["start"] : m["end"]], m["evidence"])
        self.assertEqual(sum(m["skill"] == "react" for m in mentions), 1)
        self.assertEqual(sum(m["skill"] == "react_native" for m in mentions), 1)
        self.assertTrue(
            {"html", "css", "nodejs", "playwright"} <= {m["skill"] for m in mentions}
        )
