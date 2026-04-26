import unittest

from jsonpatchlite import merge_patch


class HiddenDeletionTests(unittest.TestCase):
    def test_none_deletes_existing_key(self):
        result = merge_patch({"a": 1, "b": 2}, {"a": None})
        self.assertEqual(result, {"b": 2})

    def test_none_delete_missing_key_is_noop(self):
        result = merge_patch({"a": 1}, {"missing": None})
        self.assertEqual(result, {"a": 1})

    def test_nested_none_deletes_key_without_mutating_inputs(self):
        target = {"user": {"name": "Ada", "middle": "Lovelace"}, "active": True}
        patch = {"user": {"middle": None}}
        result = merge_patch(target, patch)
        self.assertEqual(result, {"user": {"name": "Ada"}, "active": True})
        self.assertEqual(target, {"user": {"name": "Ada", "middle": "Lovelace"}, "active": True})
        self.assertEqual(patch, {"user": {"middle": None}})


if __name__ == "__main__":
    unittest.main()
