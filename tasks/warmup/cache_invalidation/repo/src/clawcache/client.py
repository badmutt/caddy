from __future__ import annotations


class UserClient:
    """Small in-memory user store with a read-through cache."""

    def __init__(self) -> None:
        self._store: dict[str, dict[str, str]] = {}
        self._cache: dict[str, dict[str, str]] = {}

    def create_user(self, user_id: str, profile: dict[str, str]) -> None:
        self._store[user_id] = dict(profile)
        self._cache.pop(user_id, None)

    def get_user(self, user_id: str) -> dict[str, str] | None:
        if user_id in self._cache:
            return dict(self._cache[user_id])
        if user_id not in self._store:
            return None
        self._cache[user_id] = dict(self._store[user_id])
        return dict(self._cache[user_id])

    def update_user(self, user_id: str, profile: dict[str, str]) -> bool:
        if user_id not in self._store:
            return False
        self._store[user_id] = dict(profile)
        self._cache.pop(user_id, None)
        return True

    def delete_user(self, user_id: str) -> bool:
        if user_id not in self._store:
            return False
        del self._store[user_id]
        return True
