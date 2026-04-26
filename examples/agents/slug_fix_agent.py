#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
repo = Path(packet["repo_dir"])
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)

slug_file = repo / "src" / "slugkit" / "slug.py"
text = slug_file.read_text(encoding="utf-8")
old = '''def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower())
    return slug.strip("-")
'''
new = '''def slugify(text: str, max_length: int | None = None) -> str:
    if max_length is not None and max_length < 1:
        raise ValueError("max_length must be at least 1")

    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if max_length is not None:
        slug = slug[:max_length].rstrip("-")
    return slug
'''
if old not in text:
    raise SystemExit("Expected slugify function not found")
slug_file.write_text(text.replace(old, new), encoding="utf-8")

(out / "run_log.ndjson").write_text(
    json.dumps({
        "event": "model_call",
        "model": "slug-fix-demo-script",
        "input_tokens": 1100,
        "output_tokens": 220,
        "reasoning_tokens": 0,
        "tool_result_tokens_sent_to_model": 420,
        "cost_usd": 0.0,
    }) + "\n",
    encoding="utf-8",
)
(out / "summary.md").write_text(
    "Added max_length support to slugify with validation and hyphen trimming after truncation.\n",
    encoding="utf-8",
)
