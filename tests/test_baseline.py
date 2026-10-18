import unittest
from src.jsi.baseline import extract
from src.jsi.audit import summarize


class BaselineTests(unittest.TestCase):
    def test_boundaries_aliases_offsets(self):
        text = "NoSQL is different. PostgreSQL and PySpark; Pythonic isn't Python."
        mentions = extract(text)
        self.assertEqual(
            [m["skill"] for m in mentions], ["postgresql", "apache_spark", "python"]
        )
        for mention in mentions:
            self.assertEqual(
                text[mention["start"] : mention["end"]], mention["evidence"]
            )

    def test_negation_not_claimed_required(self):
        self.assertEqual(
            extract("Python is not required.")[0]["requirement_class"], "unclear"
        )

    def test_metadata_exclusion(self):
        result = summarize(
            "remoteok",
            [
                {"legal": "terms"},
                {"id": "1", "position": "Data Engineer", "description": "x"},
            ],
        )
        self.assertEqual(result["records"], 1)
        self.assertEqual(result["de_title_candidates"], 1)

    def test_empty_feed_fails(self):
        with self.assertRaises(ValueError):
            summarize("arbeitnow", {"data": []})
