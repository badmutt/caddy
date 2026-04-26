import unittest

from csvstats import summarize_numeric


class HiddenCsvStatsTests(unittest.TestCase):
    def test_mean_is_included(self):
        result = summarize_numeric([{"score": "1"}, {"score": "2"}, {"score": "6"}], "score")
        self.assertEqual(result, {"count": 3, "min": 1.0, "max": 6.0, "mean": 3.0})

    def test_missing_and_blank_are_ignored(self):
        result = summarize_numeric([{"score": "4"}, {}, {"score": ""}, {"score": "8"}], "score")
        self.assertEqual(result, {"count": 2, "min": 4.0, "max": 8.0, "mean": 6.0})

    def test_non_numeric_present_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_numeric([{"score": "1"}, {"score": "not-a-number"}], "score")

    def test_no_values_includes_mean_none(self):
        self.assertEqual(
            summarize_numeric([{}, {"score": ""}], "score"),
            {"count": 0, "min": None, "max": None, "mean": None},
        )


if __name__ == "__main__":
    unittest.main()
