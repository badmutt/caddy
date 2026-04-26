import unittest
from tg_moving_average_short.core import moving_average
class HiddenTests(unittest.TestCase):
    def test_short_and_invalid(self):
        self.assertEqual(moving_average([1], 3), [])
        with self.assertRaises(ValueError): moving_average([1,2], 0)
