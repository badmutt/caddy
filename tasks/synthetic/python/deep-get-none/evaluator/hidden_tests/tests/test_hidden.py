import unittest
from tg_deep_get_none.core import deep_get
class HiddenTests(unittest.TestCase):
    def test_existing_none(self):
        self.assertIsNone(deep_get({"a":{"b":None}}, "a.b", default="missing"))
    def test_missing_default(self):
        self.assertEqual(deep_get({"a":{}}, "a.b", default="missing"), "missing")
