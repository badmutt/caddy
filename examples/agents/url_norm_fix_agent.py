#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
repo = Path(packet["repo_dir"])
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)
path = repo / "src" / "urlnorm" / "normalize.py"
path.write_text('''from __future__ import annotations

from urllib.parse import SplitResult, urlsplit, urlunsplit


def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    netloc = parts.netloc.lower()
    path = parts.path
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    return urlunsplit(SplitResult(scheme, netloc, path, parts.query, parts.fragment))
''', encoding="utf-8")
(out / "run_log.ndjson").write_text(json.dumps({
    "event": "model_call",
    "model": "url-norm-demo-script",
    "input_tokens": 1400,
    "output_tokens": 280,
    "tool_result_tokens_sent_to_model": 520,
    "cost_usd": 0.0,
}) + "\n", encoding="utf-8")
(out / "summary.md").write_text("Normalized scheme/netloc while preserving path and query case.\n", encoding="utf-8")
