import unittest
from datetime import datetime
from tg_iso_date_z.core import parse_timestamp
class PublicTests(unittest.TestCase):
    def test_plain(self): self.assertEqual(parse_timestamp("2026-01-02T03:04:05"), datetime(2026,1,2,3,4,5))
