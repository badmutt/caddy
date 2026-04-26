import unittest
from tg_safe_int_base_default.core import safe_int
class PublicTests(unittest.TestCase):
    def test_decimal(self): self.assertEqual(safe_int("42"), 42); self.assertIsNone(safe_int("x"))
