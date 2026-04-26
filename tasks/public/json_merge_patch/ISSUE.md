# Bug: JSON Merge Patch does not delete keys

`jsonpatchlite.merge_patch(target, patch)` is intended to implement the core behavior of JSON Merge Patch.

Current behavior is wrong when a patch member is `None`: it sets the target key to `None` instead of deleting that key.

Requirements:

- If a patch value is `None`, remove that key from the result when it exists.
- Deleting a missing key should be a no-op.
- Nested object patches should still recurse.
- Non-object patch values should replace the entire target.
- Do not mutate the input `target` or `patch` objects.
- Keep the public API unchanged.
