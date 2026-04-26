import unittest
from tg_parse_bool_aliases.core import parse_bool
class PublicTests(unittest.TestCase):
    def test_true_false(self):
        self.assertTrue(parse_bool("true")); self.assertFalse(parse_bool("false"))
