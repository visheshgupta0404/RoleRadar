from copy import deepcopy
from io import BytesIO
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from src.jsi.annotation import AnnotationStore, ConflictError
from src.jsi.evaluation import prepare, evaluate
from src.jsi.model import train
from src.jsi.operations import warehouse
from src.jsi.pair_evaluation import evaluate_pairs
from src.jsi.pipeline import ingest, report
from src.jsi.web import create_app
from test_extended import training_data


class AnnotationOperationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / "db.sqlite"
        ingest(Path(__file__).parents[1] / "examples/postings.synthetic.json", self.db)
        self.path = self.root / "annotations.json"
        self.path.write_text(json.dumps(prepare(self.db)), encoding="utf-8")

    def test_draft_save_preserves_text_and_history_and_rejects_stale_revision(self):
        store = AnnotationStore(self.path)
        first = store.read()
        record = first["dataset"]["records"][0]
        payload = {
            "revision": first["revision"],
            "record_id": record["id"],
            "changes": {"notes": "test draft"},
        }
        saved = store.save(payload)
        self.assertEqual(
            saved["dataset"]["records"][0]["annotation_type"], "unreviewed"
        )
        self.assertEqual(saved["dataset"]["records"][0]["text"], record["text"])
        self.assertTrue(
            (
                self.path.parent / ".annotation-history" / (first["revision"] + ".json")
            ).is_file()
        )
        with self.assertRaises(ConflictError):
            store.save(payload)
        payload["revision"] = saved["revision"]
        payload["changes"] = {"text": "tamper"}
        with self.assertRaises(ValueError):
            store.save(payload)

    def test_annotation_api_requires_token_and_same_origin(self):
        app = create_app(self.db, annotation_path=self.path)

        def request(method, payload=None, token="", origin=None):
            data = json.dumps(payload or {}).encode()
            statuses = []
            env = {
                "REQUEST_METHOD": method,
                "PATH_INFO": "/api/annotations",
                "QUERY_STRING": "",
                "HTTP_HOST": "localhost:8765",
                "CONTENT_LENGTH": str(len(data)),
                "CONTENT_TYPE": "application/json",
                "HTTP_X_ROLERADAR_TOKEN": token,
                "wsgi.input": BytesIO(data),
            }
            if origin:
                env["HTTP_ORIGIN"] = origin
            body = b"".join(app(env, lambda s, h: statuses.append(s)))
            return statuses[0], json.loads(body)

        status, draft = request("GET")
        self.assertTrue(status.startswith("200"))
        payload = {
            "revision": draft["revision"],
            "record_id": draft["dataset"]["records"][0]["id"],
            "changes": {"notes": "draft only"},
        }
        self.assertTrue(request("POST", payload)[0].startswith("403"))
        self.assertTrue(
            request("POST", payload, draft["csrf_token"], "https://evil.example")[
                0
            ].startswith("403")
        )
        self.assertTrue(
            request("POST", payload, draft["csrf_token"], "http://localhost:8765")[
                0
            ].startswith("200")
        )

    def test_model_cannot_evaluate_training_text_as_held_out(self):
        data = training_data()
        model = train(data, True)
        heldout = deepcopy(data)
        heldout["records"][0]["split"] = "test"
        with self.assertRaisesRegex(ValueError, "overlap"):
            evaluate(heldout, "test", "ml", model)

    def test_duplicate_methods_expose_title_company_false_positive(self):
        left = report(self.db)["postings"][0]
        right = dict(
            left,
            source_id="different",
            clean_text="Entirely unrelated hiring text",
            location="different city",
        )
        result = evaluate_pairs(
            {
                "schema_version": 1,
                "pairs": [
                    {
                        "left": left,
                        "right": right,
                        "duplicate": False,
                        "annotation_type": "synthetic",
                        "annotator": "test",
                        "split": "test",
                    }
                ],
            }
        )
        self.assertEqual(result["methods"]["title_company_baseline"]["fp"], 1)
        self.assertEqual(result["methods"]["exact_text"]["tn"], 1)
        self.assertEqual(result["methods"]["lexical"]["tn"], 1)

    @unittest.skipUnless(
        importlib.util.find_spec("duckdb"), "optional analytics extra not installed"
    )
    def test_parquet_round_trip_preserves_row_counts_and_types(self):
        import duckdb

        destination = self.root / "warehouse"
        manifest = warehouse(self.db, destination)
        self.assertEqual(manifest["postings"], 2)
        with duckdb.connect() as db:
            rows = db.execute(
                "SELECT count(*) FROM read_parquet(?)",
                [str(destination / "postings.parquet")],
            ).fetchone()[0]
            self.assertEqual(rows, 2)
            bad = db.execute(
                "SELECT count(*) FROM read_parquet(?) WHERE start_offset>=end_offset",
                [str(destination / "skill_mentions.parquet")],
            ).fetchone()[0]
            self.assertEqual(bad, 0)
        with self.assertRaises(ValueError):
            warehouse(self.db, destination)
