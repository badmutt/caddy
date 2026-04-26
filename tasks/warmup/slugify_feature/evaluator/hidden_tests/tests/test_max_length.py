import unittest

from slugkit import slugify


class MaxLengthTests(unittest.TestCase):
    def test_max_length_truncates_without_trailing_hyphen(self):
        self.assertEqual(slugify("alpha beta gamma", max_length=10), "alpha-beta")

    def test_none_keeps_existing_behavior(self):
        self.assertEqual(slugify("Alpha Beta", max_length=None), "alpha-beta")

    def test_tiny_positive_length(self):
        self.assertEqual(slugify("Alpha Beta", max_length=1), "a")

    def test_invalid_max_length(self):
        with self.assertRaises(ValueError):
            slugify("Alpha", max_length=0)


if __name__ == "__main__":
    unittest.main()
