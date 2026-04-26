import unittest
from tg_title_case_minor_words.core import smart_title
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(smart_title("hello world"), "Hello World")
