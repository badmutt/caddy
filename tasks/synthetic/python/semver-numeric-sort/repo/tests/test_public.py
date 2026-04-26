import unittest
from tg_semver_numeric_sort.core import sort_versions
class PublicTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(sort_versions(["1.0.1","1.0.0"]), ["1.0.0","1.0.1"])
