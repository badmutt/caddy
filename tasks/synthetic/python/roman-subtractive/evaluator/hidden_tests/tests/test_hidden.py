import unittest
from tg_roman_subtractive.core import roman_to_int
class HiddenTests(unittest.TestCase):
    def test_subtractive(self): self.assertEqual(roman_to_int("IV"), 4); self.assertEqual(roman_to_int("IX"), 9); self.assertEqual(roman_to_int("XLII"), 42)
