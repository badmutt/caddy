# Feature: repeated query parameters should become arrays

`parseQueryParams(query)` currently parses `a=1&b=2` into an object.

Add support for repeated keys:

- `tag=ai&tag=code` should return `{ tag: ["ai", "code"] }`.
- Single keys should still return a string value.
- Leading `?` should be accepted.
- Empty query strings should return `{}`.
- Preserve decoded strings using `decodeURIComponent`.
