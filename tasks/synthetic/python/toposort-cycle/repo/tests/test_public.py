import unittest
from tg_toposort_cycle.core import topo_sort
class PublicTests(unittest.TestCase):
    def test_acyclic(self):
        r = topo_sort([("a","b"),("b","c")]); self.assertEqual(set(r), {"a","b","c"}); self.assertLess(r.index("a"), r.index("b"))
