from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import json
import os


@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    title: str
    language: str
    task_dir: Path
    repo_dir: Path
    instructions_file: Path
    token_budget: int
    timeout_seconds: int
    public_commands: list[str] = field(default_factory=list)
    hidden_commands: list[str] = field(default_factory=list)
    static_commands: list[str] = field(default_factory=list)
    forbidden_modified_paths: list[str] = field(default_factory=list)
    forbidden_patterns: list[str] = field(default_factory=list)
    max_patch_lines: int = 400
    max_changed_files: int = 12
    task_type: str = "unknown"
    difficulty: str = "unknown"
    tags: list[str] = field(default_factory=list)
    allow_network: bool = False
    allow_test_changes: bool = False
    expected_duration_seconds: int | None = None
    raw: dict[str, Any] = field(default_factory=dict)


    @property
    def effective_forbidden_modified_paths(self) -> list[str]:
        """Forbidden paths after applying global task flags.

        Task authors should not have to remember to duplicate
        allow_test_changes=False into forbidden_modified_paths=["tests/"].
        The harness enforces the flag directly.
        """
        paths = list(self.forbidden_modified_paths)
        if not self.allow_test_changes and not any(p.strip("/") == "tests" for p in paths):
            paths.append("tests/")
        return paths

    @property
    def hidden_dir(self) -> Path:
        root = os.environ.get("CADDY_PRIVATE_HIDDEN_ROOT")
        if root:
            cand = Path(root) / self.task_id
            if cand.exists():
                return cand
        return self.task_dir / "evaluator" / "hidden_tests"

    @property
    def instructions(self) -> str:
        return self.instructions_file.read_text(encoding="utf-8")

    def public_metadata(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "language": self.language,
            "task_type": self.task_type,
            "difficulty": self.difficulty,
            "tags": self.tags,
            "token_budget": self.token_budget,
            "timeout_seconds": self.timeout_seconds,
            "allow_network": self.allow_network,
            "allow_test_changes": self.allow_test_changes,
        }


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    raise TypeError(f"Expected list, got {type(value).__name__}: {value!r}")


def load_task(task_dir: str | Path) -> TaskSpec:
    task_dir = Path(task_dir).resolve()
    config_path = task_dir / "task.json"
    if not config_path.exists():
        raise FileNotFoundError(f"Missing task.json in {task_dir}")

    raw = json.loads(config_path.read_text(encoding="utf-8"))
    repo_dir = (task_dir / raw.get("repo_dir", "repo")).resolve()
    instructions_file = (task_dir / raw.get("instructions_file", "ISSUE.md")).resolve()

    if not repo_dir.exists():
        raise FileNotFoundError(f"Task repo does not exist: {repo_dir}")
    if not instructions_file.exists():
        raise FileNotFoundError(f"Instructions file does not exist: {instructions_file}")

    return TaskSpec(
        task_id=str(raw["task_id"]),
        title=str(raw.get("title", raw["task_id"])),
        language=str(raw.get("language", "unknown")),
        task_dir=task_dir,
        repo_dir=repo_dir,
        instructions_file=instructions_file,
        token_budget=int(raw.get("token_budget", 100000)),
        timeout_seconds=int(raw.get("timeout_seconds", 1800)),
        public_commands=_as_list(raw.get("public_commands", [])),
        hidden_commands=_as_list(raw.get("hidden_commands", [])),
        static_commands=_as_list(raw.get("static_commands", [])),
        forbidden_modified_paths=_as_list(raw.get("forbidden_modified_paths", [])),
        forbidden_patterns=_as_list(raw.get("forbidden_patterns", [])),
        max_patch_lines=int(raw.get("max_patch_lines", 400)),
        max_changed_files=int(raw.get("max_changed_files", 12)),
        task_type=str(raw.get("task_type", "unknown")),
        difficulty=str(raw.get("difficulty", "unknown")),
        tags=_as_list(raw.get("tags", [])),
        allow_network=bool(raw.get("allow_network", False)),
        allow_test_changes=bool(raw.get("allow_test_changes", False)),
        expected_duration_seconds=(
            int(raw["expected_duration_seconds"])
            if raw.get("expected_duration_seconds") is not None
            else None
        ),
        raw=raw,
    )


def discover_tasks(tasks_dir: str | Path) -> list[TaskSpec]:
    tasks_dir = Path(tasks_dir).resolve()
    specs: list[TaskSpec] = []
    for config in sorted(tasks_dir.rglob("task.json")):
        specs.append(load_task(config.parent))
    return specs
