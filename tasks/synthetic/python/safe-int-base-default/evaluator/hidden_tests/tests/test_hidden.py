import unittest
from tg_safe_int_base_default.core import safe_int
class HiddenTests(unittest.TestCase):
    def test_base_and_default(self): self.assertEqual(safe_int("ff", base=16), 255); self.assertEqual(safe_int("bad", default=-1), -1)
