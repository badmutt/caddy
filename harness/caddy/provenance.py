from __future__ import annotations

from pathlib import Path
from typing import Any
import hashlib
import json
import platform
import subprocess
import sys
import time


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def directory_manifest(root: str | Path) -> dict[str, str]:
    root = Path(root)
    manifest: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and ".git" not in path.parts:
            manifest[path.relative_to(root).as_posix()] = sha256_file(path)
    return manifest


def git_commit(repo_root: str | Path) -> str | None:
    try:
        result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_root, text=True, capture_output=True, timeout=5)
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:  # noqa: BLE001
        return None
    return None


def write_provenance(path: str | Path, *, repo_root: str | Path) -> dict[str, Any]:
    data = {
        "schema_version": "1.0",
        "created_at_unix": time.time(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "git_commit": git_commit(repo_root),
        "files": directory_manifest(repo_root),
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    return data
