import unittest
from tg_median_even.core import median
class PublicTests(unittest.TestCase):
    def test_odd(self): self.assertEqual(median([3,1,2]), 2)
