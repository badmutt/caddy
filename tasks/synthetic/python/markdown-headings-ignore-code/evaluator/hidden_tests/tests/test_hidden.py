import unittest
from tg_markdown_headings_ignore_code.core import extract_headings
class HiddenTests(unittest.TestCase):
    def test_fence(self): self.assertEqual(extract_headings("# Real\n```\n# Not real\n```\n## Also real"), [(1,"Real"),(2,"Also real")])
