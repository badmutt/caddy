from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import json
import os
import re
import tempfile

from .evaluate import _copy_repo, _format_command, run_command
from .schemas import discover_tasks, load_task, TaskSpec
from .scoring import group_score


@dataclass
class ValidationIssue:
    level: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"level": self.level, "message": self.message}


def _baseline_hidden_score(task: TaskSpec, *, timeout_seconds: int = 10) -> tuple[float, list[str]]:
    """Run hidden commands against the starter repo.

    A benchmark bug-fix task should not award hidden-test credit to the
    unmodified starter code. This check catches malformed tasks where the
    hidden assertion is too weak, Python-version drift makes the starter pass,
    or the wrong hidden path/command is configured.
    """
    if not task.hidden_commands:
        return 1.0, []

    with tempfile.TemporaryDirectory(prefix="caddy-validate-") as tmp:
        tmp_path = Path(tmp)
        repo = tmp_path / "repo"
        out = tmp_path / "out"
        out.mkdir(parents=True, exist_ok=True)
        _copy_repo(task.repo_dir, repo)
        env_extra = {
            "PYTHONPATH": os.pathsep.join([
                str(repo / "src"),
                str(repo),
                os.environ.get("PYTHONPATH", ""),
            ])
        }
        results = []
        for i, cmd in enumerate(task.hidden_commands, 1):
            formatted = _format_command(cmd, repo=repo, task=task, out=out)
            results.append(run_command(
                f"baseline_hidden_{i}",
                formatted,
                repo,
                timeout=max(1, min(task.timeout_seconds, timeout_seconds)),
                env_extra=env_extra,
            ))
        failures = [
            f"{r.name}: rc={r.returncode}; stderr={r.stderr[-300:].strip()}"
            for r in results
            if not r.passed
        ]
        return group_score(results), failures


def validate_task(
    task_dir: str | Path,
    *,
    check_baseline_hidden: bool = True,
    baseline_timeout_seconds: int = 10,
) -> tuple[TaskSpec | None, list[ValidationIssue]]:
    issues: list[ValidationIssue] = []
    task_dir = Path(task_dir)
    config = task_dir / "task.json"
    if not config.exists():
        return None, [ValidationIssue("error", f"Missing task.json: {task_dir}")]

    try:
        raw = json.loads(config.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return None, [ValidationIssue("error", f"Invalid task.json: {exc}")]

    required = ["task_id", "repo_dir", "instructions_file", "token_budget", "timeout_seconds"]
    for key in required:
        if key not in raw:
            issues.append(ValidationIssue("error", f"task.json missing required key: {key}"))

    task: TaskSpec | None = None
    if not any(i.level == "error" for i in issues):
        try:
            task = load_task(task_dir)
        except Exception as exc:  # noqa: BLE001
            issues.append(ValidationIssue("error", str(exc)))

    if task is None:
        return None, issues

    if not task.public_commands:
        issues.append(ValidationIssue("warning", "No public_commands configured."))
    if not task.hidden_commands:
        issues.append(ValidationIssue("warning", "No hidden_commands configured; hidden score will default to 1.0."))
    if not task.static_commands:
        issues.append(ValidationIssue("warning", "No static_commands configured; static score will default to 1.0."))
    if task.token_budget <= 0:
        issues.append(ValidationIssue("error", "token_budget must be positive."))
    if task.timeout_seconds <= 0:
        issues.append(ValidationIssue("error", "timeout_seconds must be positive."))
    if not (task.repo_dir / ".git").exists():
        # This is informational: benchmark task repos are usually clean folders,
        # not nested git repositories.
        issues.append(ValidationIssue("info", "Task repo is not a git repo; Caddy will initialize a baseline at run time."))

    for pattern in task.forbidden_patterns:
        try:
            re.compile(pattern)
        except re.error as exc:
            issues.append(ValidationIssue("error", f"Invalid forbidden_patterns regex {pattern!r}: {exc}"))

    if task.hidden_commands and not task.hidden_dir.exists():
        issues.append(ValidationIssue("error", f"hidden_commands configured but hidden test directory is missing: {task.hidden_dir}"))

    if not task.allow_test_changes:
        explicit = any(p.rstrip("/") == "tests" for p in task.forbidden_modified_paths)
        if not explicit:
            issues.append(ValidationIssue("info", "allow_test_changes=false; harness will automatically forbid modifications under tests/."))

    if check_baseline_hidden and task.hidden_commands and not any(i.level == "error" for i in issues):
        try:
            hidden_score, failures = _baseline_hidden_score(task, timeout_seconds=baseline_timeout_seconds)
        except Exception as exc:  # noqa: BLE001
            issues.append(ValidationIssue("error", f"Could not run baseline hidden-test validation: {exc}"))
        else:
            if hidden_score > 0.0:
                detail = ""
                if failures:
                    detail = f" Failing commands included: {' | '.join(failures[:2])}"
                issues.append(ValidationIssue(
                    "error",
                    f"Starter repo receives hidden-test credit before any patch: hidden_score={hidden_score:.4f}."
                    " Hidden tests must fully fail on the unmodified buggy repo."
                    f"{detail}",
                ))

    return task, issues


def validate_suite(tasks_dir: str | Path, *, check_baseline_hidden: bool = True, baseline_timeout_seconds: int = 10) -> dict[str, Any]:
    tasks = discover_tasks(tasks_dir)
    rows = []
    error_count = 0
    warning_count = 0
    for task in tasks:
        _, issues = validate_task(task.task_dir, check_baseline_hidden=check_baseline_hidden, baseline_timeout_seconds=baseline_timeout_seconds)
        error_count += sum(1 for i in issues if i.level == "error")
        warning_count += sum(1 for i in issues if i.level == "warning")
        rows.append({
            "task_id": task.task_id,
            "path": str(task.task_dir),
            "language": task.language,
            "task_type": task.task_type,
            "difficulty": task.difficulty,
            "issues": [i.as_dict() for i in issues],
        })
    return {
        "task_count": len(rows),
        "error_count": error_count,
        "warning_count": warning_count,
        "baseline_hidden_checked": check_baseline_hidden,
        "baseline_timeout_seconds": baseline_timeout_seconds,
        "tasks": rows,
    }
