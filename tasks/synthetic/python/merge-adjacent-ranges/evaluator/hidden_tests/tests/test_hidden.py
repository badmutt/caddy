import unittest
from tg_merge_adjacent_ranges.core import merge_ranges
class HiddenTests(unittest.TestCase):
    def test_adjacent(self): self.assertEqual(merge_ranges([(1,3),(4,5),(8,9)]), [(1,5),(8,9)])
