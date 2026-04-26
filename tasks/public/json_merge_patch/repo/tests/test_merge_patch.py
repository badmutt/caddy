import unittest

from jsonpatchlite import merge_patch


class MergePatchTests(unittest.TestCase):
    def test_replaces_top_level_value(self):
        self.assertEqual(merge_patch({"a": 1}, {"a": 2}), {"a": 2})

    def test_recurses_into_nested_objects(self):
        result = merge_patch({"user": {"name": "Ada", "age": 36}}, {"user": {"age": 37}})
        self.assertEqual(result, {"user": {"name": "Ada", "age": 37}})

    def test_non_object_patch_replaces_target(self):
        self.assertEqual(merge_patch({"a": 1}, [1, 2, 3]), [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
