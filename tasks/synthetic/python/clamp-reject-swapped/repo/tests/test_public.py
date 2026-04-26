import unittest
from tg_clamp_reject_swapped.core import clamp
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(clamp(5,1,3), 3)
