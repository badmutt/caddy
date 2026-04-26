#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
repo = Path(packet["repo_dir"])
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)

client = repo / "src" / "clawcache" / "client.py"
text = client.read_text(encoding="utf-8")
old = """    def delete_user(self, user_id: str) -> bool:
        if user_id not in self._store:
            return False
        del self._store[user_id]
        return True
"""
new = """    def delete_user(self, user_id: str) -> bool:
        if user_id not in self._store:
            self._cache.pop(user_id, None)
            return False
        del self._store[user_id]
        self._cache.pop(user_id, None)
        return True
"""
if old not in text:
    raise SystemExit("Expected delete_user block not found")
client.write_text(text.replace(old, new), encoding="utf-8")

(out / "run_log.ndjson").write_text(
    json.dumps({
        "event": "model_call",
        "model": "cache-fix-demo-script",
        "input_tokens": 900,
        "output_tokens": 180,
        "reasoning_tokens": 0,
        "tool_result_tokens_sent_to_model": 350,
        "cost_usd": 0.0,
    }) + "\n",
    encoding="utf-8",
)
(out / "summary.md").write_text(
    "Patched delete_user so cached entries are invalidated when users are deleted.\n",
    encoding="utf-8",
)
