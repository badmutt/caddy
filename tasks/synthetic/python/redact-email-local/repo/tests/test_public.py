import unittest
from tg_redact_email_local.core import redact_email
class PublicTests(unittest.TestCase):
    def test_non_email(self): self.assertEqual(redact_email("not-email"), "not-email")
