import unittest
from tg_windowed_final_window.core import windowed
class PublicTests(unittest.TestCase):
    def test_prefix(self): self.assertEqual(windowed([1,2,3,4], 2)[:2], [[1,2],[2,3]])
