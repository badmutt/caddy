#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
repo = Path(packet["repo_dir"])
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)

path = repo / "src" / "jsonpatchlite" / "merge.py"
text = path.read_text(encoding="utf-8")
old = '''    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_patch(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result
'''
new = '''    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        elif isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_patch(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result
'''
if old not in text:
    raise SystemExit("Expected merge loop not found")
path.write_text(text.replace(old, new), encoding="utf-8")
(out / "run_log.ndjson").write_text(json.dumps({
    "event": "model_call",
    "model": "json-merge-demo-script",
    "input_tokens": 1200,
    "output_tokens": 240,
    "tool_result_tokens_sent_to_model": 450,
    "cost_usd": 0.0,
}) + "\n", encoding="utf-8")
(out / "summary.md").write_text("Implemented None-as-delete merge patch behavior.\n", encoding="utf-8")
