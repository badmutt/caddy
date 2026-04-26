import unittest
from tg_median_even.core import median
class HiddenTests(unittest.TestCase):
    def test_even(self): self.assertEqual(median([10,2,4,8]), 6)
    def test_empty(self):
        with self.assertRaises(ValueError): median([])
