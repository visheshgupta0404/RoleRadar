from copy import deepcopy
import unittest

from src.jsi.benchmark import benchmark
from src.jsi.model import train
from test_evaluation import annotation, label
from test_extended import training_data


class BenchmarkTests(unittest.TestCase):
    def test_comparisons_share_dataset_and_keep_synthetic_release_blocked(self):
        data = {
            "schema_version": 1,
            "records": [
                annotation("one", "Python is required.", [label("python", "Python")])
            ],
        }
        first = benchmark(data)
        self.assertEqual(set(first["comparisons"]), {"baseline", "rules"})
        self.assertEqual(first["release_review"], "blocked")
        self.assertIn(
            "requires_independent_human_heldout_labels", first["blocking_reasons"]
        )
        self.assertFalse(first["automatic_model_activation"])
        self.assertEqual(first["dataset_sha256"], benchmark(data)["dataset_sha256"])
        data["records"][0]["notes"] = "revision"
        self.assertNotEqual(first["dataset_sha256"], benchmark(data)["dataset_sha256"])

    def test_unreviewed_examples_are_not_benchmarked(self):
        data = {
            "schema_version": 1,
            "records": [
                annotation("one", "Python", [label("python", "Python")], reviewed=False)
            ],
        }
        with self.assertRaises(ValueError):
            benchmark(data)

    def test_model_overlap_is_not_accepted_as_a_held_out_comparison(self):
        data = training_data()
        model = train(data, True)
        heldout = deepcopy(data)
        for record in heldout["records"]:
            record["split"] = "test"
        with self.assertRaisesRegex(ValueError, "overlap"):
            benchmark(heldout, model=model)
