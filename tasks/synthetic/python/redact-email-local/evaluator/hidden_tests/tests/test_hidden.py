import unittest
from tg_redact_email_local.core import redact_email
class HiddenTests(unittest.TestCase):
    def test_domain(self): self.assertEqual(redact_email("alice@example.com"), "***@example.com"); self.assertEqual(redact_email("a@b@example.com"), "***@example.com")
