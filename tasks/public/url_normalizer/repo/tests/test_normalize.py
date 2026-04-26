import unittest

from urlnorm import normalize_url


class UrlNormalizeTests(unittest.TestCase):
    def test_lowercases_scheme_and_host(self):
        self.assertEqual(normalize_url(" HTTP://EXAMPLE.COM "), "http://example.com")

    def test_removes_trailing_slash(self):
        self.assertEqual(normalize_url("https://example.com/docs/"), "https://example.com/docs")


if __name__ == "__main__":
    unittest.main()
