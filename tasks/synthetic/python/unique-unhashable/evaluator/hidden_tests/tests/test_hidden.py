import unittest
from tg_unique_unhashable.core import unique_preserve_order
class HiddenTests(unittest.TestCase):
    def test_unhashable(self):
        self.assertEqual(unique_preserve_order([{"a":1},{"a":1},{"a":2}]), [{"a":1},{"a":2}])
        self.assertEqual(unique_preserve_order([[1],[1],[2]]), [[1],[2]])
