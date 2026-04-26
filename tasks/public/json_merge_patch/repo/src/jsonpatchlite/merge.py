from __future__ import annotations

from copy import deepcopy
from typing import Any


def merge_patch(target: Any, patch: Any) -> Any:
    """Apply a small JSON Merge Patch-style patch and return a new value."""
    if not isinstance(patch, dict):
        return deepcopy(patch)

    if not isinstance(target, dict):
        target = {}

    result = deepcopy(target)
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_patch(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result
