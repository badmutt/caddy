import unittest
from tg_flatten_keeps_strings.core import flatten_once
class HiddenTests(unittest.TestCase):
    def test_strings_and_bytes_atomic(self):
        self.assertEqual(flatten_once([[1], "ab", b"xy", [2]]), [1, "ab", b"xy", 2])
