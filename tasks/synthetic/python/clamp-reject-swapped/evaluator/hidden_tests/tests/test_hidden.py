import unittest
from tg_clamp_reject_swapped.core import clamp
class HiddenTests(unittest.TestCase):
    def test_swapped(self):
        with self.assertRaises(ValueError): clamp(2,10,1)
    def test_edges(self): self.assertEqual(clamp(1,1,3), 1); self.assertEqual(clamp(3,1,3), 3)
