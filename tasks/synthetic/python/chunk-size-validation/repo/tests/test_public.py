import unittest
from tg_chunk_size_validation.core import chunk_list
class PublicTests(unittest.TestCase):
    def test_basic_chunks(self):
        self.assertEqual(chunk_list([1,2,3,4,5], 2), [[1,2],[3,4],[5]])
