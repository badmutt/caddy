# Feature: add `max_length` to `slugify`

The `slugify(text)` helper currently lowercases text, replaces runs of non-alphanumeric characters with hyphens, and trims leading/trailing hyphens.

Add an optional keyword argument:

```python
slugify(text: str, max_length: int | None = None) -> str
```

Requirements:

- Existing behavior must stay the same when `max_length` is omitted or `None`.
- When `max_length` is provided, the returned slug must be no longer than that many characters.
- Do not return a slug ending with a hyphen after truncation.
- Raise `ValueError` when `max_length` is less than `1`.
- Add or update public tests if useful.
