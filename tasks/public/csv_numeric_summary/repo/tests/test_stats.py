import unittest

from csvstats import summarize_numeric


class CsvStatsTests(unittest.TestCase):
    def test_count_min_max(self):
        rows = [{"score": "10"}, {"score": "2.5"}, {"score": "7.5"}]
        result = summarize_numeric(rows, "score")
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["min"], 2.5)
        self.assertEqual(result["max"], 10.0)

    def test_empty_values(self):
        result = summarize_numeric([{"score": ""}], "score")
        self.assertEqual(result["count"], 0)
        self.assertIsNone(result["min"])
        self.assertIsNone(result["max"])


if __name__ == "__main__":
    unittest.main()
