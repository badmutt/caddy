import unittest
from tg_dict_diff_nested.core import dict_diff
class PublicTests(unittest.TestCase):
    def test_top(self): self.assertEqual(dict_diff({"a":1}, {"a":2}), {"a":(1,2)})
