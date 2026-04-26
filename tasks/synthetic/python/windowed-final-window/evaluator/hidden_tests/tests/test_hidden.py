import unittest
from tg_windowed_final_window.core import windowed
class HiddenTests(unittest.TestCase):
    def test_final_and_invalid(self):
        self.assertEqual(windowed([1,2,3,4], 2), [[1,2],[2,3],[3,4]])
        with self.assertRaises(ValueError): windowed([1,2], 0)
