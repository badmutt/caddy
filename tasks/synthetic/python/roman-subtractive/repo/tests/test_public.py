import unittest
from tg_roman_subtractive.core import roman_to_int
class PublicTests(unittest.TestCase):
    def test_additive(self): self.assertEqual(roman_to_int("VIII"), 8)
