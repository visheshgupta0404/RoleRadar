from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from src.jsi.connectors import collect, normalize, fetch_json
from src.jsi.dedup import cluster, candidates
from src.jsi.evaluation import evaluate, text_hash
from src.jsi.extraction import extract_candidate, language_hint, seniority
from src.jsi.model import train, predict
from src.jsi.operations import health, backup
from src.jsi.pipeline import ingest, report
from src.jsi.product import dashboard
from src.jsi.storage import connect
from src.jsi.web import create_app


def training_data():
    records = []
    for i, (text, requirement) in enumerate(
        [
            ("Python is required.", "required"),
            ("Python experience is mandatory.", "required"),
            ("Python is preferred.", "preferred"),
            ("Python would be a nice-to-have.", "preferred"),
        ]
    ):
        records.append(
            {
                "id": str(i),
                "text": text,
                "text_sha256": text_hash(text),
                "reviewed": True,
                "annotation_type": "synthetic",
                "annotator": "synthetic-test",
                "split": "development",
                "cluster_id": str(i),
                "labels": [
                    {
                        "skill": "python",
                        "start": 0,
                        "end": 6,
                        "evidence": "Python",
                        "requirement_class": requirement,
                        "negated": False,
                    }
                ],
            }
        )
    return {"schema_version": 1, "records": records}


class ExtendedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "db.sqlite"
        self.fixture = Path(__file__).parents[1] / "examples/postings.synthetic.json"

    def test_rule_labels_and_negation(self):
        text = "Python is required. SQL is preferred. Docker is not required."
        mentions = extract_candidate(text)
        self.assertEqual(
            [(m["requirement_class"], m["negated"]) for m in mentions],
            [("required", False), ("preferred", False), ("mentioned", True)],
        )
        self.assertTrue(
            all(
                m["requirement_class"] == "unclear"
                for m in extract_candidate(text, "other-or-unknown")
            )
        )

    def test_language_and_seniority_do_not_invent_entry_level(self):
        self.assertEqual(
            language_hint(
                "We are looking for you and your experience with our data team."
            ),
            "en-likely",
        )
        self.assertEqual(
            language_hint("Vi söker dig som har erfarenhet och vill arbeta med oss."),
            "other-or-unknown",
        )
        self.assertEqual(seniority("Data Engineer"), "unspecified")
        self.assertEqual(seniority("Senior Data Engineer"), "senior")

    def test_collection_pagination_is_atomic_on_failure(self):
        first = {
            "hits": [
                {
                    "id": str(i),
                    "headline": "Data Engineer",
                    "description": {"text": "Python"},
                    "employer": {"name": "Example"},
                }
                for i in range(100)
            ]
        }
        calls = []

        def fetch(url):
            calls.append(url)
            if len(calls) > 1:
                raise URLError("fixture failure")
            return first

        with self.assertRaises(URLError):
            collect(self.db, "jobtech", 2, fetch)
        self.assertEqual(report(self.db)["posting_count"], 0)
        self.assertEqual(health(self.db)["latest_fetch"]["status"], "failed")

    def test_collection_normalizes_and_records_provenance(self):
        payload = {
            "hits": [
                {
                    "id": "1",
                    "headline": "Data Engineer",
                    "description": {"text": "Python"},
                    "employer": {"name": "Example"},
                    "publication_date": "2026-10-18T00:00:00",
                    "webpage_url": "https://example.com/job",
                }
            ]
        }
        result = collect(self.db, "jobtech", 1, lambda url: payload)
        self.assertEqual(result["records_received"], 1)
        row = report(self.db)["postings"][0]
        self.assertEqual(row["url"], "https://example.com/job")
        self.assertIsNone(row["posted_at"])
        self.assertEqual(health(self.db)["status"], "ready")

    def test_network_retry_is_bounded(self):
        with (
            patch(
                "src.jsi.connectors.urlopen", side_effect=URLError("offline")
            ) as request,
            patch("src.jsi.connectors.time.sleep"),
        ):
            with self.assertRaises(URLError):
                fetch_json("https://example.com", attempts=2)
            self.assertEqual(request.call_count, 2)

    def test_exact_clusters_never_merge_different_locations(self):
        ingest(self.fixture, self.db)
        row = report(self.db)["postings"][0]
        duplicate = dict(row, source="another", source_id="2")
        other = dict(row, source_id="3", location="different")
        result = cluster([row, duplicate, other])
        self.assertEqual(len(result), 2)
        self.assertEqual(sum(p["duplicate_count"] for p in result), 1)
        self.assertEqual(
            candidates([row, duplicate])[0]["decision"], "human_review_required"
        )

    def test_dedup_preserves_technical_punctuation(self):
        ingest(self.fixture, self.db)
        left = dict(report(self.db)["postings"][0], clean_text="C++ is required")
        right = dict(left, source_id="other", clean_text="C is required")
        self.assertEqual(len(cluster([left, right])), 2)

    def test_model_training_requires_honest_provenance_and_only_development(self):
        with self.assertRaises(ValueError):
            train(training_data())
        model = train(training_data(), allow_synthetic=True)
        result = predict(model, "Python is required.", 0, 6)
        self.assertEqual(result["requirement_class"], "required")
        self.assertEqual(model["label_provenance"], {"synthetic": 4})
        data = training_data()
        data["records"][0]["split"] = "test"
        with self.assertRaises(ValueError):
            train(data, True)

    def test_backup_is_consistent_and_cannot_overwrite(self):
        ingest(self.fixture, self.db)
        target = Path(self.tmp.name) / "backup.sqlite"
        backup(self.db, target)
        self.assertEqual(report(target)["posting_count"], 2)
        with self.assertRaises(ValueError):
            backup(self.db, target)

    def test_wsgi_error_method_and_health(self):
        ingest(self.fixture, self.db)
        app = create_app(self.db)

        def request(method, path, host="localhost:8765"):
            statuses = []
            body = b"".join(
                app(
                    {
                        "REQUEST_METHOD": method,
                        "PATH_INFO": path,
                        "QUERY_STRING": "",
                        "HTTP_HOST": host,
                    },
                    lambda status, headers: statuses.append(status),
                )
            )
            return statuses[0], body

        self.assertTrue(request("GET", "/api/health")[0].startswith("200"))
        self.assertTrue(request("POST", "/")[0].startswith("405"))
        self.assertTrue(request("GET", "/", "evil.example")[0].startswith("403"))
        self.assertEqual(request("HEAD", "/")[1], b"")
