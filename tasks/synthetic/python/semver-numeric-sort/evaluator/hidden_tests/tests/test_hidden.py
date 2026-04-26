import unittest
from tg_semver_numeric_sort.core import sort_versions
class HiddenTests(unittest.TestCase):
    def test_numeric(self): self.assertEqual(sort_versions(["1.10.0","1.2.0","1.0.9"]), ["1.0.9","1.2.0","1.10.0"])
