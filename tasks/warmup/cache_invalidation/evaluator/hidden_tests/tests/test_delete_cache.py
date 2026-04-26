import unittest

from clawcache import UserClient


class DeleteCacheInvalidationTests(unittest.TestCase):
    def test_delete_invalidates_value_already_loaded_into_cache(self):
        client = UserClient()
        client.create_user("u1", {"name": "Ada"})

        # First read populates the cache.
        self.assertEqual(client.get_user("u1"), {"name": "Ada"})

        self.assertTrue(client.delete_user("u1"))
        self.assertIsNone(client.get_user("u1"))

    def test_recreate_after_delete_does_not_see_old_cached_profile(self):
        client = UserClient()
        client.create_user("u1", {"name": "Ada"})
        self.assertEqual(client.get_user("u1"), {"name": "Ada"})

        client.delete_user("u1")
        client.create_user("u1", {"name": "Katherine"})
        self.assertEqual(client.get_user("u1"), {"name": "Katherine"})


if __name__ == "__main__":
    unittest.main()
