import unittest
from tg_merge_adjacent_ranges.core import merge_ranges
class PublicTests(unittest.TestCase):
    def test_overlap(self): self.assertEqual(merge_ranges([(5,7),(1,3),(2,4)]), [(1,4),(5,7)])
