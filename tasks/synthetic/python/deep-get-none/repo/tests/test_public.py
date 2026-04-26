import unittest
from tg_deep_get_none.core import deep_get
class PublicTests(unittest.TestCase):
    def test_value(self):
        self.assertEqual(deep_get({"a":{"b":3}}, "a.b"), 3)
