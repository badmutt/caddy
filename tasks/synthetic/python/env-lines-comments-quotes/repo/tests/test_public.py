import unittest
from tg_env_lines_comments_quotes.core import parse_env
class PublicTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(parse_env("A=1\nB=two"), {"A":"1","B":"two"})
