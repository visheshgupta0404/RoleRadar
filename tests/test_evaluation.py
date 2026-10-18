from pathlib import Path
import tempfile
import unittest

from src.jsi.evaluation import evaluate, prepare, text_hash, write_draft
from src.jsi.pipeline import ingest


def annotation(identifier, text, labels, **changes):
    return {
        "id": identifier,
        "text": text,
        "text_sha256": text_hash(text),
        "reviewed": True,
        "annotation_type": "synthetic",
        "annotator": "test-fixture",
        "split": "test",
        "cluster_id": identifier,
        "labels": labels,
        **changes,
    }


def label(skill, evidence, start=0, requirement="required", negated=False):
    return {
        "skill": skill,
        "start": start,
        "end": start + len(evidence),
        "evidence": evidence,
        "requirement_class": requirement,
        "negated": negated,
    }


class EvaluationTests(unittest.TestCase):
    def dataset(self):
        return {
            "schema_version": 1,
            "records": [
                annotation("a", "Python SQL", [label("python", "Python")]),
                annotation("b", "Kubernetes", [label("kubernetes", "Kubernetes")]),
            ],
        }

    def test_known_error_counts_and_outside_taxonomy(self):
        result = evaluate(self.dataset())
        self.assertEqual(
            result["posting_skill_micro"],
            {"tp": 1, "fp": 1, "fn": 1, "precision": 0.5, "recall": 0.5, "f1": 0.5},
        )
        self.assertEqual(result["exact_span_micro"]["f1"], 0.5)
        self.assertEqual(result["gold_skills_outside_dictionary"], ["kubernetes"])
        self.assertEqual(
            result["requirement_confusion_matched_spans"],
            [{"gold": "required", "predicted": "unclear", "count": 1}],
        )
        self.assertEqual(result["label_provenance"], {"synthetic": 2})

    def test_repeated_mentions_count_once_but_spans_separately(self):
        data = {
            "schema_version": 1,
            "records": [annotation("a", "Python Python", [label("python", "Python")])],
        }
        result = evaluate(data)
        self.assertEqual(result["posting_skill_micro"]["f1"], 1)
        self.assertEqual(result["exact_span_micro"]["fp"], 1)

    def test_no_evidence_has_undefined_metrics(self):
        result = evaluate(
            {"schema_version": 1, "records": [annotation("empty", "Hello", [])]}
        )
        self.assertIsNone(result["posting_skill_micro"]["f1"])
        self.assertIsNone(result["posting_skill_macro_f1"])

    def test_rejects_unreviewed_or_ambiguous_provenance(self):
        for changes in (
            {"reviewed": False},
            {"annotation_type": "assistant"},
            {"annotator": ""},
        ):
            data = self.dataset()
            data["records"][0].update(changes)
            with self.assertRaises(ValueError):
                evaluate(data)

    def test_rejects_hash_span_and_duplicate_ids(self):
        for change in ("hash", "span", "id"):
            data = self.dataset()
            if change == "hash":
                data["records"][0]["text"] = "changed"
            elif change == "span":
                data["records"][0]["labels"][0]["end"] = 2
            else:
                data["records"][1]["id"] = "a"
            with self.assertRaises(ValueError):
                evaluate(data)

    def test_cluster_leakage_and_negation_are_rejected(self):
        data = self.dataset()
        data["records"][1].update(cluster_id="a", split="development")
        with self.assertRaisesRegex(ValueError, "cluster"):
            evaluate(data)
        data = self.dataset()
        data["records"][0]["labels"][0]["negated"] = True
        with self.assertRaisesRegex(ValueError, "negated"):
            evaluate(data)

    def test_preparation_is_unreviewed_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "test.sqlite"
            fixture = Path(__file__).parents[1] / "examples/postings.synthetic.json"
            ingest(fixture, db)
            draft = prepare(db, limit=1)
            self.assertEqual(len(draft["records"]), 1)
            self.assertFalse(draft["records"][0]["reviewed"])
            self.assertEqual(draft["records"][0]["labels"], [])
            with self.assertRaises(ValueError):
                evaluate(draft)
            target = Path(directory) / "draft.json"
            write_draft(target, draft)
            with self.assertRaises(FileExistsError):
                write_draft(target, draft)
