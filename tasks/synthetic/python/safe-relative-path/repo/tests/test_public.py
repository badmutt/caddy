import unittest
from tg_safe_relative_path.core import normalize_relative_path
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(normalize_relative_path("a/./b"), "a/b")
