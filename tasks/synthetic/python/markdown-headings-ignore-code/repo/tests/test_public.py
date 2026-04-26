import unittest
from tg_markdown_headings_ignore_code.core import extract_headings
class PublicTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(extract_headings("# Title\nText"), [(1,"Title")])
