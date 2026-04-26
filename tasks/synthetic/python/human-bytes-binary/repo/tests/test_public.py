import unittest
from tg_human_bytes_binary.core import human_bytes
class PublicTests(unittest.TestCase):
    def test_bytes(self): self.assertEqual(human_bytes(42), "42 B")
