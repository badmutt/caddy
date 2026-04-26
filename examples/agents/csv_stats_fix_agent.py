#!/usr/bin/env python3
from pathlib import Path
import json
import sys

packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
repo = Path(packet["repo_dir"])
out = Path(packet["output_dir"])
out.mkdir(parents=True, exist_ok=True)
path = repo / "src" / "csvstats" / "stats.py"
path.write_text('''from __future__ import annotations


def summarize_numeric(rows: list[dict[str, str]], column: str) -> dict[str, float | int | None]:
    values: list[float] = []
    for row in rows:
        raw = row.get(column)
        if raw is None or raw == "":
            continue
        try:
            values.append(float(raw))
        except ValueError as exc:
            raise ValueError(f"non-numeric value for {column}: {raw!r}") from exc

    if not values:
        return {"count": 0, "min": None, "max": None, "mean": None}
    return {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": sum(values) / len(values),
    }
''', encoding="utf-8")
(out / "run_log.ndjson").write_text(json.dumps({
    "event": "model_call",
    "model": "csv-stats-demo-script",
    "input_tokens": 1500,
    "output_tokens": 340,
    "tool_result_tokens_sent_to_model": 600,
    "cost_usd": 0.0,
}) + "\n", encoding="utf-8")
(out / "summary.md").write_text("Added mean calculation and robust numeric parsing.\n", encoding="utf-8")
