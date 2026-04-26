import unittest
from tg_dict_diff_nested.core import dict_diff
class HiddenTests(unittest.TestCase):
    def test_nested(self):
        self.assertEqual(dict_diff({"a":{"b":1}}, {"a":{"b":2}}), {"a.b":(1,2)})
        self.assertEqual(dict_diff({"a":{"b":1}}, {"a":{}}), {"a.b":(1,None)})
