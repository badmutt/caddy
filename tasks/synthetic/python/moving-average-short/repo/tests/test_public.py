import unittest
from tg_moving_average_short.core import moving_average
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(moving_average([1,2,3], 2), [1.5,2.5])
