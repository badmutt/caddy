# Bug: stale users are returned after deletion

The package contains a tiny in-memory user client with a cache.

## Problem

After `get_user(user_id)` has populated the cache, calling `delete_user(user_id)` removes the user from the backing store but does not invalidate the cached value. A later `get_user(user_id)` can return stale data for a deleted user.

## Requirements

- Fix stale reads after deletion.
- Preserve the public API.
- Do not remove caching entirely.
- Do not modify files under `tests/` for this task.
- Keep the patch focused.

## Suggested local checks

```bash
python3 -S -m unittest discover -s tests -p 'test_*.py'
python3 -S -m compileall -q src tests
```
