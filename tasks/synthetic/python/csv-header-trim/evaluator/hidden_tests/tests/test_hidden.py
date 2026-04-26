import unittest
from tg_csv_header_trim.core import read_records
class HiddenTests(unittest.TestCase):
    def test_trims(self): self.assertEqual(read_records(" name , age \nAda,37\n"), [{"name":"Ada","age":"37"}])
