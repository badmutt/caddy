from __future__ import annotations


def normalize_url(url: str) -> str:
    return url.strip().lower().rstrip("/")
