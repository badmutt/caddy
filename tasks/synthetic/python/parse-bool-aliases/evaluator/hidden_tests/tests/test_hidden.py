import unittest
from tg_parse_bool_aliases.core import parse_bool
class HiddenTests(unittest.TestCase):
    def test_aliases(self):
        self.assertTrue(parse_bool(" YES ")); self.assertTrue(parse_bool("1")); self.assertTrue(parse_bool("on"))
        self.assertFalse(parse_bool("No")); self.assertFalse(parse_bool("0")); self.assertFalse(parse_bool("OFF"))
    def test_unknown(self):
        with self.assertRaises(ValueError): parse_bool("maybe")
