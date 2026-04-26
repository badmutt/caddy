import unittest
from tg_query_duplicates.core import parse_query
class PublicTests(unittest.TestCase):
    def test_single(self): self.assertEqual(parse_query("a=1&b="), {"a":"1","b":""})
