#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
repo = Path(packet["repo_dir"])
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)
path = repo / "src" / "queryParams.js"
path.write_text('''function parseQueryParams(query) {
  const clean = query.startsWith('?') ? query.slice(1) : query;
  if (!clean) return {};
  const result = {};
  for (const part of clean.split('&')) {
    const [rawKey, rawValue = ''] = part.split('=');
    const key = decodeURIComponent(rawKey);
    const value = decodeURIComponent(rawValue);
    if (Object.prototype.hasOwnProperty.call(result, key)) {
      if (Array.isArray(result[key])) {
        result[key].push(value);
      } else {
        result[key] = [result[key], value];
      }
    } else {
      result[key] = value;
    }
  }
  return result;
}

module.exports = { parseQueryParams };
''', encoding="utf-8")
(out / "run_log.ndjson").write_text(json.dumps({
    "event": "model_call",
    "model": "js-query-demo-script",
    "input_tokens": 1300,
    "output_tokens": 320,
    "tool_result_tokens_sent_to_model": 500,
    "cost_usd": 0.0,
}) + "\n", encoding="utf-8")
(out / "summary.md").write_text("Added repeated-key array behavior for query parsing.\n", encoding="utf-8")
