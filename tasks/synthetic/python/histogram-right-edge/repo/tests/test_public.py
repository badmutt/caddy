import unittest
from tg_histogram_right_edge.core import histogram
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(histogram([0,1,2], [0,2,4]), [2,1])
