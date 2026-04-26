import unittest

from urlnorm import normalize_url


class HiddenUrlNormalizeTests(unittest.TestCase):
    def test_preserves_path_and_query_case(self):
        self.assertEqual(
            normalize_url("HTTPS://EXAMPLE.COM/CaseSensitive/File?Token=ABC"),
            "https://example.com/CaseSensitive/File?Token=ABC",
        )

    def test_root_slash_is_preserved(self):
        self.assertEqual(normalize_url("HTTPS://EXAMPLE.COM/"), "https://example.com/")

    def test_keeps_port_and_fragment(self):
        self.assertEqual(
            normalize_url("HTTP://EXAMPLE.COM:8080/Docs/#Top"),
            "http://example.com:8080/Docs#Top",
        )


if __name__ == "__main__":
    unittest.main()
