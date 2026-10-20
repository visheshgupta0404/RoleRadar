"""Synthetic declarations exercise review gates, never real human accuracy."""

from copy import deepcopy
import unittest

from src.jsi.evaluation import text_hash
from src.jsi.review import readiness


def record(index=1, **changes):
    text = f"Synthetic review fixture {index}. Python is required."
    return {
        "id": str(index),
        "text": text,
        "text_sha256": text_hash(text),
        "source": "synthetic-test",
        "source_id": str(index),
        "reviewed": False,
        "annotation_type": "unreviewed",
        "annotator": "",
        "split": "development",
        "cluster_id": "",
        "labels": [],
        "minutes_spent": None,
        **changes,
    }


def dataset(*records):
    return {"schema_version": 1, "records": list(records)}


class ReviewReadinessTests(unittest.TestCase):
    def test_preflight_does_not_mutate_drafts_or_invent_scores(self):
        draft = dataset(*(record(i) for i in range(6)))
        original = deepcopy(draft)
        result = readiness(draft)
        self.assertEqual(draft, original)
        self.assertEqual(result["unreviewed"], 6)
        self.assertEqual(result["human_reviewed"], 0)
        self.assertEqual(result["synthetic_reviewed"], 0)
        self.assertEqual(result["first_five"], {"reviewed": 0, "total": 5})
        self.assertIsNone(result["accuracy"])
        self.assertIsNone(result["median_recorded_human_minutes"])

    def test_reviewed_fixture_updates_pilot_and_explicit_timing(self):
        rows = [
            record(
                i,
                reviewed=True,
                annotation_type="human",
                annotator="synthetic-fixture",
                cluster_id=str(i),
                minutes_spent=i + 1,
            )
            for i in range(5)
        ]
        result = readiness(dataset(*rows, record(6)))
        self.assertEqual(result["human_reviewed"], 5)
        self.assertEqual(result["first_five"]["reviewed"], 5)
        self.assertEqual(result["median_recorded_human_minutes"], 3)
        self.assertEqual(result["next_unreviewed_record"], 6)
        self.assertEqual(
            result["next_step"], "refine_guidelines_then_finish_development"
        )
        self.assertFalse(result["automatic_model_activation"])

    def test_synthetic_review_is_not_human_progress(self):
        result = readiness(
            dataset(
                record(
                    reviewed=True,
                    annotation_type="synthetic",
                    annotator="test",
                    cluster_id="x",
                )
            )
        )
        self.assertEqual(result["human_reviewed"], 0)
        self.assertEqual(result["synthetic_reviewed"], 1)
        self.assertIn(
            "synthetic_records_are_not_human_accuracy_evidence",
            result["blocking_reasons"],
        )

    def test_unreviewed_holdout_is_not_reported_as_development_work(self):
        rows = [
            record(
                i,
                reviewed=True,
                annotation_type="human",
                annotator="fixture",
                cluster_id=str(i),
            )
            for i in range(5)
        ]
        result = readiness(dataset(*rows, record(6, split="test")))
        self.assertEqual(result["next_step"], "finish_independent_holdout_review")

    def test_cross_split_hash_family_and_version_leakage(self):
        first = record(cluster_id="family")
        second = {**first, "id": "second", "split": "test"}
        result = readiness(dataset(first, second))
        reasons = {issue["reason"] for issue in result["issues"]}
        self.assertIn("identical text crosses splits", reasons)
        self.assertIn("job family crosses splits", reasons)
        self.assertIn("source posting versions cross splits", reasons)
        self.assertEqual(result["next_step"], "fix_dataset_issues")

    def test_malformed_drafts_are_reported_without_crashing(self):
        for changes in ({"id": []}, {"source": {}}, {"text_sha256": "bad"}):
            with self.subTest(changes=changes):
                result = readiness(dataset(record(**changes)))
                self.assertTrue(result["issues"])
                self.assertEqual(result["human_reviewed"], 0)

    def test_duplicate_identity_is_blocked(self):
        self.assertTrue(readiness(dataset(record(), record()))["issues"])

    def test_empty_dataset_needs_preparation(self):
        result = readiness(dataset())
        self.assertEqual(result["next_step"], "prepare_development_pilot")
        self.assertIn("human_development_labels_missing", result["blocking_reasons"])

    def test_invalid_reviewed_spans_are_not_counted(self):
        row = record(
            reviewed=True,
            annotation_type="human",
            annotator="test",
            cluster_id="x",
            labels=[{"skill": "python", "start": 0, "end": 9999}],
        )
        result = readiness(dataset(row))
        self.assertEqual(result["human_reviewed"], 0)
        self.assertTrue(result["issues"])


if __name__ == "__main__":
    unittest.main()
