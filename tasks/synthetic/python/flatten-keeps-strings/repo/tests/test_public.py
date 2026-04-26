import unittest
from tg_flatten_keeps_strings.core import flatten_once
class PublicTests(unittest.TestCase):
    def test_lists(self):
        self.assertEqual(flatten_once([[1,2],[3],4]), [1,2,3,4])
