import unittest

from clawcache import UserClient


class UserClientTests(unittest.TestCase):
    def test_create_and_get_user_returns_copy(self):
        client = UserClient()
        client.create_user("u1", {"name": "Ada"})

        result = client.get_user("u1")
        self.assertEqual(result, {"name": "Ada"})

        result["name"] = "Changed"
        self.assertEqual(client.get_user("u1"), {"name": "Ada"})

    def test_update_invalidates_cache(self):
        client = UserClient()
        client.create_user("u1", {"name": "Ada"})
        self.assertEqual(client.get_user("u1"), {"name": "Ada"})

        self.assertTrue(client.update_user("u1", {"name": "Grace"}))
        self.assertEqual(client.get_user("u1"), {"name": "Grace"})

    def test_delete_existing_user_returns_true(self):
        client = UserClient()
        client.create_user("u1", {"name": "Ada"})
        self.assertTrue(client.delete_user("u1"))

    def test_delete_missing_user_returns_false(self):
        client = UserClient()
        self.assertFalse(client.delete_user("missing"))


if __name__ == "__main__":
    unittest.main()
