from __future__ import annotations

from pathlib import Path
from typing import Any
import ast
import csv
import html
import json
import re
import statistics

try:
    from . import __version__ as KIT_VERSION
except Exception:  # pragma: no cover - import fallback for unusual embedding
    KIT_VERSION = "unknown"


COMPOSITE_DEFINITION = {
    "name": "Caddy composite score",
    "status": "provisional",
    "formula": "0.5 * average_code_score + 0.5 * (average_efficiency_score / 2)",
    "range": "0..100 under the default capped efficiency formula",
    "reason": "Keeps one public Caddy reference metric while preserving code and efficiency as separate primary axes.",
    "interpretation_warning": "Use pass rate, average code score, median tokens, and average efficiency for serious comparisons; treat small composite deltas as directional on corpus v0.1.x.",
}


def _load_result(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data


def _count_assertions_in_file(path: Path) -> int:
    """Best-effort hidden-test assertion counter used for corpus metadata.

    This intentionally stays lightweight. It is not part of scoring and should
    not be used as a formal test-quality proof. It exists so leaderboard JSON
    can carry the same caveat that humans should cite alongside early results.
    """
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix == ".py":
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return len(re.findall(r"\bassert\b|\.assert\w+\s*\(", text))
        count = 0
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert):
                count += 1
            elif isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Attribute) and func.attr.startswith("assert"):
                    count += 1
        return count
    return len(re.findall(r"\bassert\b|expect\s*\(|\.to(?:Be|Equal|StrictEqual)\s*\(", text))


def _computed_corpus_quality(tasks_dir: str | Path | None) -> dict[str, Any]:
    if not tasks_dir:
        return {
            "corpus_version": KIT_VERSION,
            "kit_version": KIT_VERSION,
            "task_count": None,
            "provisional": True,
            "caveat": "Task corpus metadata was not available; treat fine-grained ranking deltas with caution.",
        }

    root = Path(tasks_dir)
    if not root.exists():
        return {
            "corpus_version": KIT_VERSION,
            "kit_version": KIT_VERSION,
            "task_count": None,
            "provisional": True,
            "caveat": f"Task corpus directory not found: {root}. Treat fine-grained ranking deltas with caution.",
        }

    task_dirs = sorted(p.parent for p in root.rglob("task.json"))
    hidden_counts: list[dict[str, Any]] = []
    synthetic_task_count = 0
    synthetic_single_assertion_hidden_tasks = 0
    total_single_assertion_hidden_tasks = 0

    for task_dir in task_dirs:
        hidden_root = task_dir / "evaluator" / "hidden_tests"
        assertion_count = 0
        if hidden_root.exists():
            for test_file in hidden_root.rglob("*"):
                if test_file.is_file() and test_file.suffix in {".py", ".js", ".ts"}:
                    assertion_count += _count_assertions_in_file(test_file)
        is_synthetic = "synthetic" in task_dir.parts
        if is_synthetic:
            synthetic_task_count += 1
        if assertion_count == 1:
            total_single_assertion_hidden_tasks += 1
            if is_synthetic:
                synthetic_single_assertion_hidden_tasks += 1
        hidden_counts.append({
            "task_id": task_dir.name,
            "assertion_count": assertion_count,
            "synthetic": is_synthetic,
        })

    return {
        "corpus_version": KIT_VERSION,
        "kit_version": KIT_VERSION,
        "task_count": len(task_dirs),
        "handcrafted_task_count": len(task_dirs) - synthetic_task_count,
        "synthetic_task_count": synthetic_task_count,
        "single_assertion_hidden_tasks": total_single_assertion_hidden_tasks,
        "single_assertion_hidden_tasks_scope": "all_tasks",
        "synthetic_single_assertion_hidden_tasks": synthetic_single_assertion_hidden_tasks,
        "provisional": True,
        "caveat": "Fine-grained ranking deltas may be noise-dominated on this corpus; report pass rate and component metrics alongside the composite score.",
        "assertion_count_method": "best_effort_static_count",
        "hidden_assertion_distribution": _distribution([r["assertion_count"] for r in hidden_counts]),
    }


def _distribution(values: list[int]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[str(value)] = counts.get(str(value), 0) + 1
    return dict(sorted(counts.items(), key=lambda item: int(item[0])))


def load_corpus_quality(tasks_dir: str | Path | None = "tasks") -> dict[str, Any]:
    """Load explicit corpus metadata when present, otherwise compute a cautious fallback.

    The explicit file is preferred because early corpora may have human-reviewed
    caveats that are more important than a mechanical assertion counter.
    """
    candidates: list[Path] = []
    if tasks_dir:
        tasks_path = Path(tasks_dir)
        candidates.extend([
            tasks_path.parent / "corpus_quality.json",
            tasks_path / "corpus_quality.json",
        ])
    candidates.append(Path("corpus_quality.json"))

    for candidate in candidates:
        if candidate.exists():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            data.setdefault("kit_version", KIT_VERSION)
            data.setdefault("provisional", True)
            data.setdefault("caveat", "Fine-grained ranking deltas may be noise-dominated on this corpus.")
            data.setdefault("source", str(candidate))
            return data
    return _computed_corpus_quality(tasks_dir)


def result_row(path: str | Path) -> dict[str, Any]:
    path = Path(path)
    data = _load_result(path)
    ev = data.get("evaluation", data)
    token_summary = data.get("token_summary", {})
    return {
        "path": str(path),
        "agent": data.get("agent", "unknown"),
        "task_id": ev.get("task_id", data.get("task_id", "unknown")),
        "language": ev.get("language", "unknown"),
        "task_type": ev.get("task_type", "unknown"),
        "difficulty": ev.get("difficulty", "unknown"),
        "code_score": float(ev.get("code_score", 0.0)),
        "efficiency_score": float(ev.get("efficiency_score", 0.0)),
        "actual_tokens": int(ev.get("actual_tokens", token_summary.get("actual_tokens", 0)) or 0),
        "cost_usd": float(token_summary.get("cost_usd", 0.0) or 0.0),
        "wall_time_seconds": float(data.get("wall_time_seconds", 0.0) or 0.0),
        "disqualified": bool(ev.get("disqualified", False)),
        "hidden_score": float(ev.get("component_scores", {}).get("hidden", 0.0)),
        "public_score": float(ev.get("component_scores", {}).get("public", 0.0)),
        "static_score": float(ev.get("component_scores", {}).get("static", 0.0)),
        "quality_score": float(ev.get("component_scores", {}).get("quality", 0.0)),
        "models_used": ",".join(token_summary.get("models_used", [])),
    }


def _caddy_composite_score(average_code_score: float, average_efficiency_score: float) -> float:
    # Efficiency score is capped at 200 under the default formula, so /2 maps it
    # to the same 0..100 scale as CodeScore before averaging.
    return round((average_code_score + (average_efficiency_score / 2.0)) / 2.0, 4)


def build_leaderboard(
    result_paths: list[str | Path],
    *,
    solved_threshold: float = 80.0,
    tasks_dir: str | Path | None = "tasks",
    corpus_quality: dict[str, Any] | None = None,
) -> dict[str, Any]:
    rows = [result_row(p) for p in result_paths]
    by_agent: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_agent.setdefault(row["agent"], []).append(row)

    corpus_quality = corpus_quality if corpus_quality is not None else load_corpus_quality(tasks_dir)

    agents = []
    for agent, agent_rows in by_agent.items():
        code_scores = [r["code_score"] for r in agent_rows]
        eff_scores = [r["efficiency_score"] for r in agent_rows]
        solved = [r for r in agent_rows if r["code_score"] >= solved_threshold]
        average_code = round(statistics.mean(code_scores), 4) if code_scores else 0.0
        average_efficiency = round(statistics.mean(eff_scores), 4) if eff_scores else 0.0
        composite = _caddy_composite_score(average_code, average_efficiency)
        agents.append({
            "agent": agent,
            "task_count": len(agent_rows),
            "average_code_score": average_code,
            "average_efficiency_score": average_efficiency,
            "caddy_composite_score": composite,
            "caddy_composite_status": "provisional" if corpus_quality.get("provisional", True) else "stable",
            "caddy_composite_components": {
                "average_code_score": average_code,
                "average_efficiency_score": average_efficiency,
                "efficiency_score_normalized_0_100": round(average_efficiency / 2.0, 4),
            },
            "pass_rate": round(len(solved) / len(agent_rows), 4) if agent_rows else 0.0,
            "median_tokens_per_solved_task": statistics.median([r["actual_tokens"] for r in solved]) if solved else 0,
            "total_tokens": sum(r["actual_tokens"] for r in agent_rows),
            "total_cost_usd": round(sum(r["cost_usd"] for r in agent_rows), 8),
            "total_wall_time_seconds": round(sum(r["wall_time_seconds"] for r in agent_rows), 3),
            "disqualifications": sum(1 for r in agent_rows if r["disqualified"]),
        })

    agents_by_code = sorted(agents, key=lambda r: (-r["average_code_score"], -r["pass_rate"], r["total_tokens"]))
    agents_by_efficiency = sorted(agents, key=lambda r: (-r["average_efficiency_score"], -r["average_code_score"]))
    agents_by_composite = sorted(agents, key=lambda r: (-r["caddy_composite_score"], -r["average_code_score"], r["total_tokens"]))
    task_rows = sorted(rows, key=lambda r: (r["task_id"], -r["code_score"], -r["efficiency_score"]))
    return {
        "schema_version": "1.1",
        "solved_threshold": solved_threshold,
        "corpus_quality": corpus_quality,
        "caddy_composite_definition": COMPOSITE_DEFINITION,
        "agent_leaderboard_by_caddy_composite": agents_by_composite,
        "agent_leaderboard_by_code": agents_by_code,
        "agent_leaderboard_by_efficiency": agents_by_efficiency,
        "runs": task_rows,
    }


def write_csv(leaderboard: dict[str, Any], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = leaderboard["runs"]
    fields = list(rows[0].keys()) if rows else ["agent", "task_id", "code_score", "efficiency_score"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_html(leaderboard: dict[str, Any], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    def table(rows: list[dict[str, Any]], fields: list[str]) -> str:
        head = "".join(f"<th>{html.escape(f)}</th>" for f in fields)
        body = []
        for row in rows:
            body.append("<tr>" + "".join(f"<td>{html.escape(str(row.get(f, '')))}</td>" for f in fields) + "</tr>")
        return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"

    cq = leaderboard.get("corpus_quality", {})
    caveat = cq.get("caveat", "Fine-grained ranking deltas may be noise-dominated on this corpus.")
    composite_note = leaderboard.get("caddy_composite_definition", {}).get("formula", "see scoring.md")
    agent_fields = ["agent", "task_count", "caddy_composite_score", "average_code_score", "average_efficiency_score", "pass_rate", "median_tokens_per_solved_task", "total_tokens", "total_cost_usd", "disqualifications"]
    run_fields = ["agent", "task_id", "code_score", "efficiency_score", "actual_tokens", "wall_time_seconds", "disqualified", "models_used"]
    doc = f"""<!doctype html>
<html lang=\"en\">
<head>
<meta charset=\"utf-8\">
<title>Caddy Leaderboard</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem; line-height: 1.4; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0 2rem; font-size: 0.9rem; }}
th, td {{ border: 1px solid #ddd; padding: 0.45rem 0.6rem; text-align: left; }}
th {{ background: #f3f3f3; }}
code {{ background: #f5f5f5; padding: 0.1rem 0.25rem; }}
.notice {{ border-left: 4px solid #999; padding: 0.75rem 1rem; background: #f7f7f7; }}
</style>
</head>
<body>
<h1>Caddy Leaderboard</h1>
<p>Generated from Caddy result JSON files. Efficiency leaderboard requires teams to maintain useful Code Scores; see <code>scoring.md</code>.</p>
<div class=\"notice\">
<strong>Composite status:</strong> provisional. Formula: <code>{html.escape(composite_note)}</code><br>
<strong>Corpus quality:</strong> {html.escape(caveat)}
</div>
<h2>Agents by Provisional Caddy Composite</h2>
{table(leaderboard['agent_leaderboard_by_caddy_composite'], agent_fields)}
<h2>Agents by Code Score</h2>
{table(leaderboard['agent_leaderboard_by_code'], agent_fields)}
<h2>Agents by Efficiency Score</h2>
{table(leaderboard['agent_leaderboard_by_efficiency'], agent_fields)}
<h2>Runs</h2>
{table(leaderboard['runs'], run_fields)}
</body>
</html>
"""
    path.write_text(doc, encoding="utf-8")
