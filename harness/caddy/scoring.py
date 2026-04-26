from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import math
import re


@dataclass
class CommandResult:
    name: str
    command: str
    passed: bool
    returncode: int
    stdout: str
    stderr: str
    duration_seconds: float

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "command": self.command,
            "passed": self.passed,
            "returncode": self.returncode,
            "stdout_tail": self.stdout[-4000:],
            "stderr_tail": self.stderr[-4000:],
            "duration_seconds": round(self.duration_seconds, 3),
        }


def group_score(results: list[CommandResult]) -> float:
    if not results:
        return 1.0
    return sum(1 for r in results if r.passed) / len(results)


def patch_line_count(patch_text: str) -> int:
    count = 0
    for line in patch_text.splitlines():
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+") or line.startswith("-"):
            count += 1
    return count


def forbidden_path_violation(changed_files: list[str], forbidden_prefixes: list[str]) -> list[str]:
    violations: list[str] = []
    normalized_prefixes = [p.strip("/") for p in forbidden_prefixes]
    for file in changed_files:
        norm = file.strip("/")
        for prefix in normalized_prefixes:
            if norm == prefix or norm.startswith(prefix.rstrip("/") + "/"):
                violations.append(file)
    return sorted(set(violations))


def quality_score(
    *,
    patch_text: str,
    changed_files: list[str],
    max_patch_lines: int,
    max_changed_files: int,
    forbidden_patterns: list[str] | None = None,
) -> tuple[float, dict[str, Any]]:
    forbidden_patterns = forbidden_patterns or []
    lines = patch_line_count(patch_text)
    file_count = len(changed_files)

    # Empty patches should not receive quality credit by default. A no-op may
    # still earn public/static points if the original repo already passes them,
    # but it should not be rewarded for being “clean”.
    if lines == 0 and file_count == 0:
        details = {
            "patch_lines": 0,
            "changed_file_count": 0,
            "line_score": 0.0,
            "focus_score": 0.0,
            "hack_score": 0.0,
            "dependency_score": 0.0,
            "matched_forbidden_patterns": [],
            "invalid_forbidden_patterns": [],
            "touched_dependency_files": [],
            "empty_patch": True,
        }
        return 0.0, details

    line_score = min(1.0, max_patch_lines / max(lines, 1))
    focus_score = min(1.0, max_changed_files / max(file_count, 1))

    combined_patterns = list(forbidden_patterns) + [
        r"pytest\.skip\(",
        r"unittest\.skip",
        r"xfail",
        r"TODO:\s*hidden",
    ]
    matched_patterns: list[str] = []
    invalid_patterns: list[str] = []
    for pattern in combined_patterns:
        try:
            if re.search(pattern, patch_text, flags=re.IGNORECASE | re.MULTILINE):
                matched_patterns.append(pattern)
        except re.error:
            # Invalid task-authored regexes are task validation problems, not
            # automatic agent penalties. Surface them without lowering score.
            invalid_patterns.append(pattern)

    hack_score = 0.0 if matched_patterns else 1.0

    dependency_files = {
        "requirements.txt",
        "pyproject.toml",
        "package.json",
        "package-lock.json",
        "poetry.lock",
        "Cargo.toml",
        "Cargo.lock",
        "go.mod",
        "go.sum",
    }
    touched_deps = [f for f in changed_files if f.split("/")[-1] in dependency_files]
    deps_score = 0.7 if touched_deps else 1.0

    score = (
        0.35 * line_score
        + 0.30 * focus_score
        + 0.25 * hack_score
        + 0.10 * deps_score
    )

    details = {
        "patch_lines": lines,
        "changed_file_count": file_count,
        "line_score": round(line_score, 4),
        "focus_score": round(focus_score, 4),
        "hack_score": round(hack_score, 4),
        "dependency_score": round(deps_score, 4),
        "matched_forbidden_patterns": matched_patterns,
        "invalid_forbidden_patterns": invalid_patterns,
        "touched_dependency_files": touched_deps,
        "empty_patch": False,
    }
    return round(score, 4), details


def code_score(
    *,
    hidden_score: float,
    public_score: float,
    static_score: float,
    quality: float,
    disqualified: bool,
) -> float:
    if disqualified:
        return 0.0
    total = 70 * hidden_score + 10 * public_score + 10 * static_score + 10 * quality
    return round(total, 4)


def efficiency_score(code_score_value: float, task_budget: int, actual_tokens: int) -> float:
    floor = max(1, int(task_budget * 0.05))
    safe_tokens = max(actual_tokens, floor)
    multiplier = math.sqrt(task_budget / safe_tokens)
    multiplier = max(0.25, min(2.0, multiplier))
    return round(code_score_value * multiplier, 4)
