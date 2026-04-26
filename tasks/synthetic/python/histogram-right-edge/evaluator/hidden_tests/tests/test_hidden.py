import unittest
from tg_histogram_right_edge.core import histogram
class HiddenTests(unittest.TestCase):
    def test_final_edge(self): self.assertEqual(histogram([0,2,4], [0,2,4]), [1,2])
