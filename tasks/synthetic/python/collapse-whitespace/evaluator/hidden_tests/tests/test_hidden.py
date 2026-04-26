import unittest
from tg_collapse_whitespace.core import normalize_space
class HiddenTests(unittest.TestCase):
    def test_collapses_runs(self):
        self.assertEqual(normalize_space(" a\t b\n c  "), "a b c")
        self.assertEqual(normalize_space(" \n\t "), "")
