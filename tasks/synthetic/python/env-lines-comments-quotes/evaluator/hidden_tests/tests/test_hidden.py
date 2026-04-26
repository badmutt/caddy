import unittest
from tg_env_lines_comments_quotes.core import parse_env
class HiddenTests(unittest.TestCase):
    def test_comments_spaces_quotes(self):
        text = """# comment
 A = "one two" 
B='three'

"""
        self.assertEqual(parse_env(text), {"A":"one two","B":"three"})
