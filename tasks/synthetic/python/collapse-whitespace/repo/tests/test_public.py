import unittest
from tg_collapse_whitespace.core import normalize_space
class PublicTests(unittest.TestCase):
    def test_strip(self):
        self.assertEqual(normalize_space("  hello  "), "hello")
