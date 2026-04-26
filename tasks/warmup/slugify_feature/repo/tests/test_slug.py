import unittest

from slugkit import slugify


class SlugifyTests(unittest.TestCase):
    def test_basic_slug(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_collapses_runs(self):
        self.assertEqual(slugify("A --- B ___ C"), "a-b-c")

    def test_trims_edges(self):
        self.assertEqual(slugify("!!!Hello!!!"), "hello")


if __name__ == "__main__":
    unittest.main()
