import unittest
from tg_human_bytes_binary.core import human_bytes


class HiddenTests(unittest.TestCase):
    def test_binary_thresholds_and_rounding(self):
        self.assertEqual(human_bytes(1000), "1000 B")
        self.assertEqual(human_bytes(1024), "1.0 KiB")
        self.assertEqual(human_bytes(1_000_000), "976.6 KiB")
        self.assertEqual(human_bytes(1_073_741_824), "1.0 GiB")
