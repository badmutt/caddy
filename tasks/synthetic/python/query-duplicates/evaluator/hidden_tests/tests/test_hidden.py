import unittest
from tg_query_duplicates.core import parse_query
class HiddenTests(unittest.TestCase):
    def test_duplicates(self): self.assertEqual(parse_query("tag=a&tag=b&x=1"), {"tag":["a","b"],"x":"1"})
