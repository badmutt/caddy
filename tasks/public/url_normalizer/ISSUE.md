# Bug: URL normalization lowercases too much

`urlnorm.normalize_url(url)` should canonicalize URLs for cache keys.

Current behavior calls `.lower()` on the whole URL, which corrupts case-sensitive paths and query strings.

Requirements:

- Strip leading/trailing whitespace.
- Lowercase only the scheme and host.
- Remove a trailing slash from the path when the path is not just `/`.
- Preserve path case and query-string case/order.
- Keep ports, usernames, passwords, fragments, and queries intact.
- Preserve the public function signature.
