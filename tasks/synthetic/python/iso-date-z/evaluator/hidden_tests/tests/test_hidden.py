import unittest
from datetime import timezone
from tg_iso_date_z.core import parse_timestamp
class HiddenTests(unittest.TestCase):
    def test_z(self): self.assertEqual(parse_timestamp("2026-01-02T03:04:05Z").tzinfo, timezone.utc)
