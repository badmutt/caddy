import unittest
from tg_unique_unhashable.core import unique_preserve_order
class PublicTests(unittest.TestCase):
    def test_hashable(self): self.assertEqual(unique_preserve_order([1,2,1,3,2]), [1,2,3])
