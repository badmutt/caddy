import unittest
from tg_title_case_minor_words.core import smart_title
class HiddenTests(unittest.TestCase):
    def test_minor(self): self.assertEqual(smart_title("lord of the rings"), "Lord of the Rings"); self.assertEqual(smart_title("the rise and fall"), "The Rise and Fall")
