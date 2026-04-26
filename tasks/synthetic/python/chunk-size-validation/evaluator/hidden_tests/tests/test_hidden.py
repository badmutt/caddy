import unittest
from tg_chunk_size_validation.core import chunk_list
class HiddenTests(unittest.TestCase):
    def test_invalid_size(self):
        with self.assertRaises(ValueError): chunk_list([1,2], 0)
        with self.assertRaises(ValueError): chunk_list([1,2], -1)
    def test_tuple_input(self):
        self.assertEqual(chunk_list((1,2,3), 2), [[1,2],[3]])
