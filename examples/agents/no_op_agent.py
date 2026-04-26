#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)

(out / "run_log.ndjson").write_text(
    json.dumps({
        "event": "model_call",
        "model": "no-op-demo",
        "input_tokens": 200,
        "output_tokens": 25,
        "reasoning_tokens": 0,
        "tool_result_tokens_sent_to_model": 0,
        "cost_usd": 0.0,
    }) + "\n",
    encoding="utf-8",
)
(out / "summary.md").write_text("No-op demo agent. It intentionally makes no changes.\n", encoding="utf-8")
