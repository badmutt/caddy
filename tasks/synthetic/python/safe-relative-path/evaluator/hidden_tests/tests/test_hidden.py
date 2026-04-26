import unittest
from tg_safe_relative_path.core import normalize_relative_path
class HiddenTests(unittest.TestCase):
    def test_rejects_unsafe(self):
        with self.assertRaises(ValueError): normalize_relative_path("../secret")
        with self.assertRaises(ValueError): normalize_relative_path("/tmp/x")
