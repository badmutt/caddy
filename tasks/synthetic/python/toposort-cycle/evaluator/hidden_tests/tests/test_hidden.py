import unittest
from tg_toposort_cycle.core import topo_sort
class HiddenTests(unittest.TestCase):
    def test_cycle(self):
        with self.assertRaises(ValueError): topo_sort([("a","b"),("b","a")])
